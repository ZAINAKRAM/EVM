import React, {useContext} from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {sp, spVel, clamp} from './anim';
import {BlurCtx} from './Camera';
export type Enter = 'rise' | 'drop' | 'left' | 'right' | 'deal';
export type Move = {at: number; x?: number; y?: number; w?: number; rot?: number; opacity?: number; stiffness?: number};
// A photo cutout that springs onto the page, then keeps a tiny idle float.
export const Cutout: React.FC<{
  src: string; x: number; y: number; w: number; at: number; rot?: number; enter?: Enter;
  kick?: {at: number; dir?: 1 | -1}; moves?: Move[]; shadow?: boolean; seed?: number; z?: number; children?: React.ReactNode;
}> = ({src, x, y, w, at, rot = 0, enter = 'rise', kick, moves = [], shadow = true, seed = 0, z = 0, children}) => {
  const f = useCurrentFrame();
  const blurOn = useContext(BlurCtx);
  if (f < at) return null;
  const p = sp(f, at);
  const v = spVel(f, at);
  // entrance offsets
  const off = {rise: [0, 520], drop: [0, -900], left: [-1100, 80], right: [1100, 80], deal: [700, -1200]}[enter];
  let cx = x + off[0] * (1 - p), cy = y + off[1] * (1 - p);
  let cw = w, cr = rot + (1 - p) * (enter === 'deal' ? 35 : 7), op = clamp(p * 4);
  let scale = 0.85 + 0.15 * p;
  let speed = v * Math.hypot(off[0], off[1]);
  // later spring moves (slide together, shrink into, etc.)
  for (const m of moves) {
    if (f < m.at) continue;
    const q = sp(f, m.at, m.stiffness ? {stiffness: m.stiffness} : {});
    speed += spVel(f, m.at, m.stiffness ? {stiffness: m.stiffness} : {}) * (Math.hypot((m.x ?? x) - x, (m.y ?? y) - y) + Math.abs((m.w ?? w) - w));
    if (m.x !== undefined) cx = cx + (m.x - x) * q;
    if (m.y !== undefined) cy = cy + (m.y - y) * q;
    if (m.w !== undefined) cw = cw + (m.w - w) * q;
    if (m.rot !== undefined) cr = cr + (m.rot - rot) * q;
    if (m.opacity !== undefined) op = op + (m.opacity - 1) * q;
  }
  // flick off screen
  if (kick && f >= kick.at) {
    const k = sp(f, kick.at, {stiffness: 120, damping: 16});
    speed += spVel(f, kick.at, {stiffness: 120, damping: 16}) * 1600;
    cx += (kick.dir ?? 1) * 1500 * k; cy -= 260 * k; cr += (kick.dir ?? 1) * 50 * k;
  }
  // idle float so nothing freezes
  const t = f - at;
  cy += Math.sin(t / 38 + seed) * 6;
  cr += Math.sin(t / 53 + seed * 1.7) * 0.8;
  const blur = blurOn ? Math.min(speed * 0.3, 14) : 0;
  const settle = clamp(p);
  return (
    <div style={{position: 'absolute', left: cx, top: cy, width: cw, zIndex: z, opacity: op,
      transform: `translate(-50%,-50%) rotate(${cr}deg) scale(${scale})`}}>
      {shadow && <div style={{position: 'absolute', left: '12%', right: '12%', bottom: '-5%', height: '9%', borderRadius: '50%',
        background: 'radial-gradient(closest-side, rgba(0,0,0,0.38), rgba(0,0,0,0))', filter: 'blur(6px)', opacity: settle}} />}
      <Img src={staticFile(src)} style={{width: '100%', display: 'block', position: 'relative',
        filter: `${shadow ? 'drop-shadow(0 28px 30px rgba(0,0,0,0.33)) drop-shadow(0 6px 8px rgba(0,0,0,0.22))' : ''} ${blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : ''}`}} />
      {children}
    </div>
  );
};
// Out-of-focus foreground prop in a corner (depth layer)
export const Prop: React.FC<{src: string; x: number; y: number; w: number; rot?: number; blur?: number}> = ({src, x, y, w, rot = 0, blur = 16}) => {
  const f = useCurrentFrame();
  const p = sp(f, 2, {stiffness: 70});
  return <div style={{position: 'absolute', left: x, top: y + (1 - p) * 300, width: w,
    transform: `translate(-50%,-50%) rotate(${rot + Math.sin(f / 60) * 1.5}deg)`}}>
    <Img src={staticFile(src)} style={{width: '100%', filter: `blur(${blur}px)`}} />
  </div>;
};
