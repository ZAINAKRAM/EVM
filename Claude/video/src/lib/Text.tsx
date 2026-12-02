import React, {useContext} from 'react';
import {NoTextCtx} from './Camera';
import {useCurrentFrame} from 'remotion';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {loadFont as loadArchivo} from '@remotion/google-fonts/ArchivoBlack';
import {sp, clamp, words, FPS} from './anim';
export const {fontFamily: POPPINS} = loadPoppins('normal', {weights: ['700', '800'], subsets: ['latin']});
export const {fontFamily: ARCHIVO} = loadArchivo('normal', {weights: ['400'], subsets: ['latin']});
export const COLORS = {red: '#E5322D', blue: '#2F6BFF', green: '#5FA80A', coral: '#D9714E', ink: '#2E2E33'};
// Name tag: small coloured box, white heavy text, bouncy pop
export const Tag: React.FC<{text: string; at: number; x: number; y: number; color?: string; size?: number; rot?: number; z?: number}> =
  ({text, at, x, y, color = COLORS.red, size = 54, rot = -3, z = 5}) => {
  const f = useCurrentFrame();
  if (useContext(NoTextCtx)) return null;
  if (f < at) return null;
  const p = sp(f, at, {stiffness: 260, damping: 12});
  const t = f - at;
  return <div style={{position: 'absolute', left: x, top: y + Math.sin(t / 30) * 3, zIndex: z,
    transform: `translate(-50%,-50%) scale(${p}) rotate(${rot + (1 - p) * -12 + Math.sin(t / 45) * 0.6}deg)`,
    background: color, color: 'white', fontFamily: POPPINS, fontWeight: 800, fontSize: size, lineHeight: 1,
    padding: `${size * 0.2}px ${size * 0.32}px ${size * 0.14}px`, borderRadius: 6, letterSpacing: 1, whiteSpace: 'nowrap',
    boxShadow: '0 10px 18px rgba(0,0,0,0.25)'}}>{text}</div>;
};
// Slam text: huge heavy word that slams in from oversized and sits behind the hero
export const Slam: React.FC<{text: string; at: number; x?: number; y: number; size: number; color?: string; z?: number; spacing?: number}> =
  ({text, at, x = 540, y, size, color = 'white', z = 1, spacing = -4}) => {
  const f = useCurrentFrame();
  if (useContext(NoTextCtx)) return null;
  if (f < at) return null;
  const p = sp(f, at, {stiffness: 300, damping: 16});
  const scale = 2.6 - 1.6 * p;
  return <div style={{position: 'absolute', left: x, top: y, zIndex: z, transform: `translate(-50%,-50%) scale(${scale})`,
    opacity: clamp((f - at) / 4), fontFamily: ARCHIVO, fontSize: size, lineHeight: 0.92, color, letterSpacing: spacing,
    textAlign: 'center', whiteSpace: 'pre', textShadow: '0 12px 30px rgba(0,0,0,0.18)'}}>{text}</div>;
};
// Word-by-word caption (top third). Each word fades up with blur-in 1-2 frames before it is spoken.
export const Caption: React.FC<{line: number; offset: number; color: string; until?: number}> = ({line, offset, color, until}) => {
  const f = useCurrentFrame();
  if (useContext(NoTextCtx)) return null;
  if (until !== undefined && f >= until) return null;
  const ws = words.filter((w) => w.line === line);
  return <div style={{position: 'absolute', left: 70, right: 70, top: 230, zIndex: 20, textAlign: 'center',
    fontFamily: POPPINS, fontWeight: 700, fontSize: 60, lineHeight: 1.18, color}}>
    {ws.map((w, i) => {
      const at = Math.round(w.start * FPS) - offset - 2;
      const p = clamp((f - at) / 9);
      const e = 1 - (1 - p) ** 3;
      return <span key={i} style={{display: 'inline-block', marginRight: 16, opacity: e,
        transform: `translateY(${(1 - e) * 18}px)`, filter: `blur(${(1 - e) * 8}px)`}}>{w.text}</span>;
    })}
  </div>;
};
