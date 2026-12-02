import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {sp, clamp} from './anim';
import {POPPINS} from './Text';
// Postage stamp with perforated edge, a photo and a name; slaps down
export const Stamp: React.FC<{src: string; name: string; sub?: string; at: number; x: number; y: number; w?: number; rot?: number; seed?: number}> =
  ({src, name, sub = '2025', at, x, y, w = 380, rot = 0, seed = 0}) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const h = w * 1.2, r = 11, gap = 30;
  const p = sp(f, at, {stiffness: 320, damping: 15});
  const holes: React.ReactNode[] = [];
  const nx = Math.round(w / gap), ny = Math.round(h / gap);
  for (let i = 0; i <= nx; i++) { const cx = (i * w) / nx; holes.push(<circle key={`t${i}`} cx={cx} cy={0} r={r} />, <circle key={`b${i}`} cx={cx} cy={h} r={r} />); }
  for (let j = 0; j <= ny; j++) { const cy = (j * h) / ny; holes.push(<circle key={`l${j}`} cx={0} cy={cy} r={r} />, <circle key={`r${j}`} cx={w} cy={cy} r={r} />); }
  const id = `m${seed}`;
  const t = f - at;
  return <div style={{position: 'absolute', left: x, top: y + Math.sin(t / 40 + seed) * 4, width: w, height: h,
    opacity: clamp(p * 3), transform: `translate(-50%,-50%) scale(${1.5 - 0.5 * p}) rotate(${rot + (1 - p) * 14 + Math.sin(t / 50 + seed) * 0.6}deg)`,
    filter: 'drop-shadow(0 22px 22px rgba(0,0,0,0.35)) drop-shadow(0 4px 5px rgba(0,0,0,0.25))'}}>
    <svg width={w} height={h} style={{position: 'absolute', inset: 0}}>
      <defs><mask id={id}><rect width={w} height={h} fill="white" /><g fill="black">{holes}</g></mask></defs>
      <rect width={w} height={h} fill="#FBF6EA" mask={`url(#${id})`} />
    </svg>
    <div style={{position: 'absolute', left: 26, right: 26, top: 26, height: h * 0.66, overflow: 'hidden', background: '#ddd'}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
    <div style={{position: 'absolute', left: 30, right: 30, top: 26 + h * 0.66 + 10, fontFamily: POPPINS, fontWeight: 800,
      fontSize: w * 0.11, color: '#2E2E33', textAlign: 'center', lineHeight: 1.05}}>{name}</div>
    <div style={{position: 'absolute', left: 30, bottom: 18, fontFamily: POPPINS, fontWeight: 700, fontSize: w * 0.045, color: '#8a8478'}}>TPU</div>
    <div style={{position: 'absolute', right: 30, bottom: 18, fontFamily: POPPINS, fontWeight: 700, fontSize: w * 0.045, color: '#8a8478'}}>{sub}</div>
  </div>;
};
