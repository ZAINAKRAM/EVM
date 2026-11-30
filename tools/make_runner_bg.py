#!/usr/bin/env python3
"""Generate an original, copyright-free "endless runner" background clip.

A runner dodges barriers and grabs coins on a 3-lane track, rendered procedurally
with Pillow and piped into FFmpeg. Use the output as gameplay for make_video.py.

  python tools/make_runner_bg.py --seconds 180 --out gameplay/runner_01.mp4 --seed 1
"""
from __future__ import annotations

import argparse
import math
import random
import subprocess
from dataclasses import dataclass

from PIL import Image, ImageDraw

W, H, FPS = 1080, 1920, 30
HORIZON = 760
F = 640            # focal length (lateral)
CAM_H = 1350       # vertical projection constant
LANES = (-1.25, 0.0, 1.25)
ROAD = 2.0         # half width of the track (world units)
PLAYER_Z = 2.4
SPEED = 15.0       # world units per second
FAR = 45.0

PALETTES = [
    # sky top, sky bottom, ground, track, lane line, rail
    ((40, 90, 200), (255, 170, 120), (70, 160, 90), (120, 110, 120), (240, 230, 220), (90, 80, 90)),
    ((20, 20, 60), (200, 80, 160), (40, 40, 80), (60, 60, 90), (120, 240, 255), (30, 30, 60)),
    ((90, 180, 255), (210, 240, 255), (230, 200, 140), (170, 120, 90), (255, 255, 255), (120, 80, 60)),
]


def proj(x: float, y: float, z: float) -> tuple[float, float]:
    """World (x right, y up, z forward) -> screen."""
    z = max(z, 0.05)
    return W / 2 + x * F / z, HORIZON + (CAM_H - y * F * 1.15) / z


@dataclass
class Thing:
    kind: str      # "box", "bar", "coin", "post"
    lane: float
    z: float
    color: tuple
    alive: bool = True


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def make_sky(pal) -> Image.Image:
    sky = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(sky)
    for y in range(HORIZON + 1):
        d.line([(0, y), (W, y)], fill=lerp(pal[0], pal[1], y / HORIZON))
    d.rectangle((0, HORIZON, W, H), fill=pal[2])
    # distant skyline
    rnd = random.Random(7)
    x = -20
    while x < W:
        bw, bh = rnd.randint(50, 130), rnd.randint(60, 260)
        d.rectangle((x, HORIZON - bh, x + bw, HORIZON), fill=shade(pal[1], 0.62))
        for wy in range(HORIZON - bh + 14, HORIZON - 10, 26):
            for wx in range(x + 10, x + bw - 12, 22):
                if rnd.random() < 0.35:
                    d.rectangle((wx, wy, wx + 8, wy + 12), fill=shade(pal[1], 0.9))
        x += bw + rnd.randint(4, 20)
    return sky


def draw_box(d, lane, z, w, h, color, lift=0.0):
    x0, x1 = lane - w / 2, lane + w / 2
    depth = 0.6
    fl = [proj(x0, lift, z), proj(x1, lift, z), proj(x1, lift + h, z), proj(x0, lift + h, z)]
    top = [proj(x0, lift + h, z), proj(x1, lift + h, z), proj(x1, lift + h, z + depth), proj(x0, lift + h, z + depth)]
    side_x = x0 if lane > 0 else x1
    side = [proj(side_x, lift, z), proj(side_x, lift, z + depth), proj(side_x, lift + h, z + depth), proj(side_x, lift + h, z)]
    d.polygon(side, fill=shade(color, 0.65))
    d.polygon(top, fill=shade(color, 1.25))
    d.polygon(fl, fill=color)


def draw_runner(d, lane_x, jump, t, z=PLAYER_Z):
    """A simple stylised runner seen from behind."""
    s = F / z
    cx, base = proj(lane_x, jump, z)
    phase = math.sin(t * 14)
    # shadow
    sx, sy = proj(lane_x, 0, z)
    r = 0.32 * s * (1 - min(jump, 1.5) * 0.3)
    d.ellipse((sx - r, sy - r * 0.3, sx + r, sy + r * 0.3), fill=(0, 0, 0))
    leg = 0.42 * s
    for side, ph in ((-1, phase), (1, -phase)):
        hx = cx + side * 0.1 * s
        d.line([(hx, base - leg), (hx + ph * 0.08 * s, base - ph * 0.12 * s)], fill=(30, 40, 90), width=int(0.13 * s))
        d.ellipse((hx + ph * 0.08 * s - 0.09 * s, base - ph * 0.12 * s - 0.05 * s,
                   hx + ph * 0.08 * s + 0.09 * s, base - ph * 0.12 * s + 0.06 * s), fill=(250, 250, 250))
    body_top = base - leg - 0.5 * s
    d.rounded_rectangle((cx - 0.2 * s, body_top, cx + 0.2 * s, base - leg + 0.05 * s), radius=int(0.1 * s), fill=(235, 70, 60))
    for side, ph in ((-1, -phase), (1, phase)):
        ax = cx + side * 0.22 * s
        d.line([(ax, body_top + 0.06 * s), (ax + side * 0.05 * s, body_top + 0.32 * s + ph * 0.08 * s)],
               fill=(235, 70, 60), width=int(0.1 * s))
    head = 0.17 * s
    d.ellipse((cx - head, body_top - 2 * head + 4, cx + head, body_top + 4), fill=(60, 40, 30))
    d.chord((cx - head, body_top - 2 * head + 4, cx + head, body_top + 4), 180, 360, fill=(250, 200, 40))  # cap


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seconds", type=float, default=180)
    ap.add_argument("--out", default="gameplay/runner_01.mp4")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--palette", type=int, help="0-2, random by default")
    args = ap.parse_args()

    rnd = random.Random(args.seed)
    pal = PALETTES[args.palette if args.palette is not None else rnd.randrange(len(PALETTES))]
    sky = make_sky(pal)
    obstacle_colors = [(240, 80, 70), (60, 140, 240), (250, 190, 40), (150, 90, 220)]

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
         "-pix_fmt", "yuv420p", args.out], stdin=subprocess.PIPE)

    things: list[Thing] = []
    lane_i, lane_x, jump_v, jump = 1, 0.0, 0.0, 0.0
    next_spawn, next_post, travelled = 0.5, 0.0, 0.0
    frames = int(args.seconds * FPS)
    dt = 1 / FPS

    for f in range(frames):
        t = f * dt
        step = SPEED * dt
        travelled += step

        # spawn rows of obstacles / coins
        next_spawn -= dt
        if next_spawn <= 0:
            free = rnd.randrange(3)
            for i, lx in enumerate(LANES):
                if i != free and rnd.random() < 0.55:
                    things.append(Thing(rnd.choice(["box", "box", "bar"]), lx, FAR, rnd.choice(obstacle_colors)))
            for k in range(rnd.randint(3, 6)):
                things.append(Thing("coin", LANES[free], FAR + k * 1.2, (255, 215, 0)))
            next_spawn = rnd.uniform(0.7, 1.2)
        next_post -= step
        if next_post <= 0:
            for side in (-1, 1):
                things.append(Thing("post", side * (ROAD + 0.5), FAR, pal[5]))
            next_post = 4.0

        for th in things:
            th.z -= step
        things = [th for th in things if th.z > 0.4 and th.alive]

        # runner AI: steer toward a lane with no obstacle ahead
        def blocked(i):
            return any(th.kind in ("box", "bar") and th.lane == LANES[i] and PLAYER_Z < th.z < PLAYER_Z + 7
                       for th in things)
        if blocked(lane_i):
            options = [i for i in (lane_i - 1, lane_i + 1) if 0 <= i < 3 and not blocked(i)]
            if options:
                lane_i = rnd.choice(options)
            elif jump == 0:
                jump_v = 6.5
        lane_x += (LANES[lane_i] - lane_x) * min(1, dt * 12)
        if jump_v or jump > 0:
            jump = max(0.0, jump + jump_v * dt)
            jump_v -= 18 * dt
            if jump == 0:
                jump_v = 0.0
        for th in things:  # collect coins
            if th.kind == "coin" and abs(th.lane - lane_x) < 0.5 and abs(th.z - PLAYER_Z) < 0.5:
                th.alive = False

        img = sky.copy()
        d = ImageDraw.Draw(img)
        # track
        d.polygon([proj(-ROAD, 0, 0.3), proj(ROAD, 0, 0.3), proj(ROAD, 0, FAR), proj(-ROAD, 0, FAR)], fill=pal[3])
        off = travelled % 2.0
        z = 2.0 - off
        while z < FAR:  # sleepers
            d.polygon([proj(-ROAD, 0, max(z, 0.3)), proj(ROAD, 0, max(z, 0.3)),
                       proj(ROAD, 0, z + 0.35), proj(-ROAD, 0, z + 0.35)], fill=shade(pal[3], 0.8))
            z += 2.0
        for lx in (-0.625, 0.625):
            for z in [i * 3 - travelled % 3 for i in range(1, 16)]:
                if z > 0.3:
                    d.polygon([proj(lx - 0.04, 0, z), proj(lx + 0.04, 0, z),
                               proj(lx + 0.04, 0, z + 1.4), proj(lx - 0.04, 0, z + 1.4)], fill=pal[4])
        for side in (-1, 1):
            d.polygon([proj(side * ROAD, 0, 0.3), proj(side * (ROAD + 0.12), 0, 0.3),
                       proj(side * (ROAD + 0.12), 0, FAR), proj(side * ROAD, 0, FAR)], fill=pal[5])

        drawn_player = False
        for th in sorted(things, key=lambda x: -x.z):
            if not drawn_player and th.z < PLAYER_Z:
                draw_runner(d, lane_x, jump, t)
                drawn_player = True
            if th.kind == "box":
                draw_box(d, th.lane, th.z, 1.0, 0.95, th.color)
            elif th.kind == "bar":
                draw_box(d, th.lane, th.z, 1.1, 0.25, th.color, lift=0.0)
                draw_box(d, th.lane, th.z, 1.1, 0.12, (250, 250, 250), lift=0.25)
            elif th.kind == "post":
                draw_box(d, th.lane, th.z, 0.2, 2.2, th.color)
                draw_box(d, th.lane, th.z, 0.5, 0.15, (255, 240, 180), lift=2.2)
            elif th.kind == "coin":
                x, y = proj(th.lane, 0.55 + 0.08 * math.sin(t * 6 + th.z), th.z)
                r = 0.22 * F / th.z
                rx = r * abs(math.cos(t * 5 + th.z))
                d.ellipse((x - rx - 1, y - r, x + rx + 1, y + r), fill=(255, 205, 0), outline=(200, 140, 0),
                          width=max(1, int(r * 0.15)))
        if not drawn_player:
            draw_runner(d, lane_x, jump, t)

        ff.stdin.write(img.tobytes())
        if f % (FPS * 10) == 0:
            print(f"  {t:.0f}s / {args.seconds:.0f}s", flush=True)

    ff.stdin.close()
    ff.wait()
    print(f"done -> {args.out}")


if __name__ == "__main__":
    main()
