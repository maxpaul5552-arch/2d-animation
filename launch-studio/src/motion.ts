import { Easing } from 'remotion';

// The skill's motion rules as small functions. Frame numbers are 60 fps.
//   enter ~0.5 s (30 f) with a slight overshoot, exit ~60% of that (18 f) with ease-in, nothing linear,
//   clicks press 1 -> 0.96 -> 1 over ~8 f, cursor travels on an arc, held things keep drifting.

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const prog = (f: number, start: number, dur: number) => clamp01((f - start) / dur);

export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
export const outSoft = Easing.bezier(0.16, 1, 0.3, 1);
export const inSoft = Easing.bezier(0.5, 0, 0.85, 0.4);
export const overshoot = Easing.bezier(0.34, 1.56, 0.64, 1);

/** 0 -> 1 (with a slight overshoot on the way) over `dur` frames from `start`. */
export const enter = (f: number, start: number, dur = 30) => overshoot(prog(f, start, dur));
/** 1 -> 0 over 18 frames from `start`, ease-in: leaves faster than it came. */
export const exit = (f: number, start: number, dur = 18) => 1 - inSoft(prog(f, start, dur));

/** A point on a quadratic arc from a to b, the control point offset by `bend` of the distance (a hand does not move in a line). */
export const arc = (a: [number, number], b: [number, number], t: number, bend = 0.15): [number, number] => {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const d = Math.hypot(dx, dy);
  const cx = (a[0] + b[0]) / 2 - (dy / (d || 1)) * d * bend;
  const cy = (a[1] + b[1]) / 2 + (dx / (d || 1)) * d * bend;
  const u = 1 - t;
  return [u * u * a[0] + 2 * u * t * cx + t * t * b[0], u * u * a[1] + 2 * u * t * cy + t * t * b[1]];
};

/** 1 -> 0.96 -> 1 over 8 frames starting at `at`: the tiny press every click gets. */
export const press = (f: number, at: number) => {
  const k = (f - at) / 8;
  return k < 0 || k > 1 ? 1 : 1 - 0.04 * Math.sin(k * Math.PI);
};

/** Slow scale 1 -> 1 + amp over `len` frames: held elements never fully stop. */
export const drift = (f: number, len: number, amp = 0.02) => 1 + amp * inOut(prog(f, 0, len));
export const sway = (f: number, amp = 4, period = 240) => Math.sin((f / period) * Math.PI * 2) * amp;
