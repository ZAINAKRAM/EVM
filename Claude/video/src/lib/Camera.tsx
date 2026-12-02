import React, {createContext, useContext} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {sp} from './anim';
type Cam = {x: number; y: number; zoom: number; shakeX: number; shakeY: number};
const Ctx = createContext<Cam>({x: 0, y: 0, zoom: 1, shakeX: 0, shakeY: 0});
export const BlurCtx = createContext(true);
export const NoTextCtx = createContext(false);
// Scene camera: soft punch on the cut (starts zoomed, springs back), slow 3% push, gentle drift, impact shakes.
export const Camera: React.FC<{children: React.ReactNode; seed?: number; punches?: number[]; shakes?: number[]; extraPush?: {at: number; amount: number}}> =
  ({children, seed = 0, punches = [], shakes = [], extraPush}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const punch = (1 - sp(f, 0, {stiffness: 110})) * 0.07 + punches.reduce((a, p) => a + (f >= p ? (1 - sp(f, p, {stiffness: 160})) * 0.05 : 0), 0);
  const push = 0.03 * (f / Math.max(durationInFrames, 1));
  const extra = extraPush ? sp(f, extraPush.at, {stiffness: 40, damping: 18}) * extraPush.amount : 0;
  const zoom = 1 + punch + push + extra;
  const x = Math.sin(f / 70 + seed) * 14 + Math.sin(f / 31 + seed * 2) * 4;
  const y = Math.cos(f / 85 + seed) * 10;
  let shakeX = 0, shakeY = 0;
  for (const s of shakes) {
    const t = f - s;
    if (t >= 0 && t < 20) { const k = (1 - t / 20) ** 2 * 14; shakeX += Math.sin(t * 2.7) * k; shakeY += Math.cos(t * 3.1) * k * 0.7; }
  }
  return <Ctx.Provider value={{x, y, zoom, shakeX, shakeY}}>
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>{children}</div>
  </Ctx.Provider>;
};
// A parallax layer: depth 0.4 = background, 1 = hero, 1.8 = foreground prop
export const Layer: React.FC<{depth: number; children: React.ReactNode; z?: number}> = ({depth, children, z = 0}) => {
  const c = useContext(Ctx);
  const zoom = 1 + (c.zoom - 1) * depth;
  return <div style={{position: 'absolute', inset: 0, zIndex: z, transformOrigin: '50% 50%',
    transform: `translate(${(c.x + c.shakeX) * depth}px, ${(c.y + c.shakeY) * depth}px) scale(${zoom})`}}>{children}</div>;
};
export const Page: React.FC<{color: string}> = ({color}) => (
  <Layer depth={0.4} z={0}><div style={{position: 'absolute', left: -200, top: -300, right: -200, bottom: -300, background: color}} /></Layer>
);
