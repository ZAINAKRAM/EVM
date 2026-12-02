import {spring, interpolate} from 'remotion';
import words from '../words.json';
export const FPS = 60;
// house spring: damping 14, slight overshoot
export const SPRING = {damping: 14, mass: 0.9, stiffness: 140};
export const sp = (frame: number, delay = 0, config: Partial<typeof SPRING> = {}) =>
  spring({frame: frame - delay, fps: FPS, config: {...SPRING, ...config}});
// velocity of a spring (per frame) -> used for motion blur
export const spVel = (frame: number, delay = 0, config: Partial<typeof SPRING> = {}) =>
  Math.abs(sp(frame, delay, config) - sp(frame - 1, delay, config));
// frame a word is spoken (absolute, video timeline)
export const W = (i: number) => Math.round(words[i].start * FPS);
export const WE = (i: number) => Math.round(words[i].end * FPS);
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (p: number, a: number, b: number) => a + (b - a) * p;
export {interpolate, words};
