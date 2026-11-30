#!/usr/bin/env python3
"""Story + gameplay short-video generator.

Turns a text story into a 1080x1920 vertical video:
  title card  ->  AI voiceover  ->  word-by-word animated captions  ->  gameplay background

Usage:
  python make_video.py stories/example.txt
  python make_video.py stories/ --out output/            # every .txt in a folder
  python make_video.py stories/example.txt --voice-audio my_vocify.mp3

See README.md for details.
"""
from __future__ import annotations

import argparse
import asyncio
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
TITLE_GAP = 0.35  # seconds of silence between title and story


# --------------------------------------------------------------------------- story

@dataclass
class Story:
    title: str
    body: str
    username: str = "anonymous"
    label: str = "Story Time"
    voice: str | None = None


def load_story(path: Path) -> Story:
    """Story file: optional `key: value` header lines, a `---` line, then the body.

    Keys: title (required), username, label, voice. Without a `---` line the
    first line is the title and the rest is the body.
    """
    text = path.read_text(encoding="utf-8").strip()
    meta: dict[str, str] = {}
    if "\n---" in text:
        head, body = re.split(r"\n-{3,}\s*\n", text, maxsplit=1)
        for line in head.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
    else:
        first, _, body = text.partition("\n")
        meta["title"] = first.strip()
    if not meta.get("title"):
        sys.exit(f"{path}: story needs a title")
    return Story(
        title=meta["title"],
        body=" ".join(body.split()),
        username=meta.get("username", "anonymous"),
        label=meta.get("label", "Story Time"),
        voice=meta.get("voice"),
    )


# --------------------------------------------------------------------------- helpers

def run(cmd: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"command failed: {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p.stdout


def duration(path: Path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip())


def find_font(bold: bool = True) -> str:
    names = (["Montserrat-ExtraBold.ttf", "Montserrat-Bold.ttf", "DejaVuSans-Bold.ttf",
              "LiberationSans-Bold.ttf"] if bold else
             ["Montserrat-SemiBold.ttf", "Montserrat-Regular.ttf", "DejaVuSans.ttf",
              "LiberationSans-Regular.ttf"])
    dirs = [ROOT / "fonts", Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
            Path.home() / ".fonts", Path("/Library/Fonts"), Path("C:/Windows/Fonts")]
    for name in names:
        for d in dirs:
            if d.exists():
                hit = next(d.rglob(name), None)
                if hit:
                    return str(hit)
    sys.exit("No usable font found. Put Montserrat-ExtraBold.ttf in ./fonts/")


# --------------------------------------------------------------------------- voice

@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Voice:
    audio: Path
    title_end: float            # when the title narration (and card) ends
    words: list[Word] = field(default_factory=list)  # body words only


async def _edge_tts(text: str, voice: str, rate: str, out: Path) -> list[Word]:
    import os
    import ssl

    import edge_tts  # pip install edge-tts
    import edge_tts.communicate as ec
    if os.environ.get("SSL_CERT_FILE"):  # honour a custom CA (corporate / sandbox proxies)
        ec.SSL_CTX = ssl.create_default_context(cafile=os.environ["SSL_CERT_FILE"])
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary", proxy=proxy)
    words: list[Word] = []
    with out.open("wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append(Word(chunk["text"], s, s + chunk["duration"] / 1e7))
    return words


def edge_tts_retry(text: str, voice: str, rate: str, out: Path, tries: int = 4) -> list[Word]:
    for attempt in range(1, tries + 1):
        try:
            return asyncio.run(_edge_tts(text, voice, rate, out))
        except Exception as e:  # the free service drops connections now and then
            if attempt == tries:
                sys.exit(f"edge-tts failed after {tries} tries: {e}")
            print(f"  edge-tts error ({type(e).__name__}), retrying in {3 * attempt}s...")
            time.sleep(3 * attempt)
    return []


def tts_voice(story: Story, voice: str, rate: str, work: Path) -> Voice:
    t_mp3, b_mp3 = work / "title.mp3", work / "body.mp3"
    edge_tts_retry(story.title, voice, rate, t_mp3)
    words = edge_tts_retry(story.body, voice, rate, b_mp3)
    t_dur = duration(t_mp3)
    offset = t_dur + TITLE_GAP
    out = work / "voice.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(t_mp3), "-i", str(b_mp3), "-filter_complex",
         f"[0:a]apad=pad_dur={TITLE_GAP}[t];[t][1:a]concat=n=2:v=0:a=1[a]",
         "-map", "[a]", "-ar", "44100", str(out)])
    for w in words:
        w.start += offset
        w.end += offset
    return Voice(out, t_dur, words)


def external_voice(story: Story, audio: Path, work: Path) -> Voice:
    """User-supplied voiceover (e.g. Vocify / ElevenLabs) narrating title + body."""
    out = work / "voice.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(audio), "-ar", "44100", str(out)])
    total = duration(out)
    words = whisper_words(out)
    if words is None:
        words = estimate_words(story.title + " " + story.body, 0.0, total)
    # split title words from body words
    n_title = len(story.title.split())
    if len(words) > n_title:
        title_end = words[n_title - 1].end
        return Voice(out, title_end, words[n_title:])
    return Voice(out, min(3.0, total), words)


def whisper_words(audio: Path) -> list[Word] | None:
    try:
        from faster_whisper import WhisperModel  # optional: pip install faster-whisper
    except ImportError:
        return None
    print("  transcribing with faster-whisper for exact word timings...")
    model = WhisperModel("small", compute_type="int8")
    segments, _ = model.transcribe(str(audio), word_timestamps=True)
    return [Word(w.word.strip(), w.start, w.end) for s in segments for w in s.words]


def estimate_words(text: str, start: float, end: float) -> list[Word]:
    """Fallback timing: spread words over the audio by length, pausing at punctuation."""
    tokens = text.split()
    weights = [len(t) + 2 + (6 if t[-1] in ".!?" else 3 if t[-1] in ",;:" else 0)
               for t in tokens]
    scale = (end - start) / sum(weights)
    words, t = [], start
    for tok, wgt in zip(tokens, weights):
        d = wgt * scale
        words.append(Word(tok, t, t + d * 0.85))
        t += d
    return words


# --------------------------------------------------------------------------- title card

def wrap(draw, text: str, font, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur] if cur else lines


def make_title_card(story: Story, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    card_w, pad = 940, 48
    f_title = ImageFont.truetype(find_font(True), 54)
    f_name = ImageFont.truetype(find_font(True), 36)
    f_small = ImageFont.truetype(find_font(False), 30)

    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = wrap(probe, story.title, f_title, card_w - 2 * pad)
    line_h = 68
    card_h = pad + 96 + 28 + len(lines) * line_h + 28 + 50 + pad

    img = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=36, fill=(255, 255, 255, 255))

    # header: avatar + username + label
    ax, ay, ar = pad, pad, 48
    d.ellipse((ax, ay, ax + 2 * ar, ay + 2 * ar), fill=(255, 112, 67))
    initial = (story.username[:1] or "?").upper()
    d.text((ax + ar, ay + ar), initial, font=f_name, fill="white", anchor="mm")
    d.text((ax + 2 * ar + 24, ay + 10), story.username, font=f_name, fill=(26, 26, 27))
    d.text((ax + 2 * ar + 24, ay + 56), story.label, font=f_small, fill=(120, 124, 126))

    y = pad + 96 + 28
    for line in lines:
        d.text((pad, y), line, font=f_title, fill=(26, 26, 27))
        y += line_h

    # footer: like + comment counters
    y += 28
    likes, comments = random.randint(2, 48), random.randint(1, 9)
    d.text((pad, y), f"\u2665  {likes}.{random.randint(1, 9)}K", font=f_small, fill=(120, 124, 126))
    bx, by, grey = pad + 230, y + 6, (120, 124, 126)
    d.rounded_rectangle((bx, by, bx + 30, by + 22), radius=6, outline=grey, width=3)
    d.polygon([(bx + 7, by + 21), (bx + 7, by + 30), (bx + 15, by + 21)], fill=grey)
    d.text((bx + 46, y), f"{comments}.{random.randint(1, 9)}K", font=f_small, fill=grey)
    img.save(out)


# --------------------------------------------------------------------------- captions

def ass_time(t: float) -> str:
    cs = max(0, round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def chunk_words(words: list[Word], max_words: int) -> list[list[Word]]:
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or w.text[-1:] in ".,!?;:" or len(" ".join(x.text for x in cur)) > 16:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def make_captions(words: list[Word], out: Path, font_name: str, max_words: int, end_time: float) -> None:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font_name},96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    chunks = chunk_words(words, max_words)
    lines = []
    for i, ch in enumerate(chunks):
        start = ch[0].start
        stop = chunks[i + 1][0].start if i + 1 < len(chunks) else end_time
        stop = min(stop, ch[-1].end + 0.6) if i + 1 < len(chunks) else stop
        text = " ".join(w.text for w in ch).upper().replace("{", "(").replace("}", ")")
        pop = r"{\fscx75\fscy75\t(0,90,\fscx108\fscy108)\t(90,160,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(stop)},Cap,,0,0,0,,{pop}{text}")
    out.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- render

def pick_gameplay(src: Path, need: float) -> tuple[Path, float, bool]:
    clips = [src] if src.is_file() else sorted(
        p for p in src.iterdir() if p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"})
    if not clips:
        sys.exit(f"No gameplay videos found in {src}. See gameplay/README.md")
    clip = random.choice(clips)
    dur = duration(clip)
    if dur > need + 1:
        return clip, random.uniform(0, dur - need - 1), False
    return clip, 0.0, True  # too short: loop it


def render(story_path: Path, args: argparse.Namespace) -> Path:
    story = load_story(story_path)
    out = Path(args.out)
    if out.suffix.lower() != ".mp4":
        out.mkdir(parents=True, exist_ok=True)
        out = out / f"{story_path.stem}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"\n> {story_path.name}: {story.title[:70]}")

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if args.voice_audio:
            voice = external_voice(story, Path(args.voice_audio), work)
        else:
            print(f"  voiceover: edge-tts ({story.voice or args.voice})")
            voice = tts_voice(story, story.voice or args.voice, args.rate, work)
        total = duration(voice.audio) + 0.6
        print(f"  length: {total:.1f}s")

        make_title_card(story, work / "card.png")
        font_path = Path(find_font(True))
        font_name = "Montserrat ExtraBold" if "Montserrat" in font_path.name else (
            "DejaVu Sans" if "DejaVu" in font_path.name else "Liberation Sans")
        shutil.copy(font_path, work / font_path.name)
        make_captions(voice.words, work / "captions.ass", font_name, args.words, total)

        clip, start, loop = pick_gameplay(Path(args.gameplay), total)
        print(f"  gameplay: {clip.name} @ {start:.0f}s")

        fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
        if args.layout == "blur":
            bg = (f"[0:v]split[a][b];[a]{fit},gblur=sigma=40,eq=brightness=-0.08[bg];"
                  f"[b]scale={W}:-2,setsar=1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[g]")
        else:
            bg = f"[0:v]{fit}[g]"
        graph = (f"{bg};[g]fps={FPS}[g2];"
                 f"[g2][1:v]overlay=(W-w)/2:(H-h)/2-80:enable='lte(t,{voice.title_end + TITLE_GAP:.2f})'[c];"
                 f"[c]ass=captions.ass:fontsdir=.[v]")

        cmd = ["ffmpeg", "-y", "-v", "error", "-stats"]
        cmd += (["-stream_loop", "-1"] if loop else ["-ss", f"{start:.2f}"])
        cmd += ["-i", str(clip.resolve()), "-i", "card.png", "-i", "voice.wav"]
        audio = "[2:a]anull[aout]"
        if args.music:
            cmd += ["-stream_loop", "-1", "-i", str(Path(args.music).resolve())]
            audio = (f"[3:a]volume={args.music_volume}[m];"
                     f"[2:a][m]amix=inputs=2:duration=first:normalize=0[aout]")
        cmd += ["-filter_complex", f"{graph};{audio}", "-map", "[v]", "-map", "[aout]",
                "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", args.preset, "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                str(out.resolve())]
        run(cmd, cwd=work)

        if args.keep_captions:
            shutil.copy(work / "captions.ass", out.with_suffix(".ass"))
    print(f"  done -> {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("story", help="story .txt file, or a folder of them")
    ap.add_argument("--gameplay", default=str(ROOT / "gameplay"), help="gameplay video or folder")
    ap.add_argument("--out", default=str(ROOT / "output"), help="output folder or .mp4 path")
    ap.add_argument("--voice", default="en-US-AndrewNeural",
                    help="edge-tts voice (e.g. en-US-AriaNeural, en-US-GuyNeural)")
    ap.add_argument("--rate", default="+12%", help="speech speed, e.g. +0%%, +15%%")
    ap.add_argument("--voice-audio", help="use your own voiceover file (Vocify, ElevenLabs...)")
    ap.add_argument("--music", help="optional background music file")
    ap.add_argument("--music-volume", type=float, default=0.08)
    ap.add_argument("--layout", choices=["crop", "blur"], default="crop",
                    help="crop: fill screen with gameplay; blur: full gameplay on blurred bg")
    ap.add_argument("--words", type=int, default=2, help="max words per caption")
    ap.add_argument("--preset", default="veryfast", help="x264 preset")
    ap.add_argument("--seed", type=int, help="random seed (gameplay pick / card numbers)")
    ap.add_argument("--keep-captions", action="store_true", help="save the .ass captions file too")
    args = ap.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found - install FFmpeg first")

    src = Path(args.story)
    stories = sorted(src.glob("*.txt")) if src.is_dir() else [src]
    if src.is_dir() and args.out.lower().endswith(".mp4"):
        sys.exit("--out must be a folder when rendering a folder of stories")
    if args.voice_audio and len(stories) > 1:
        sys.exit("--voice-audio works with a single story only")
    for s in stories:
        render(s, args)


if __name__ == "__main__":
    main()
