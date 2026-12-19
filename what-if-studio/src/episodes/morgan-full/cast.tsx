import React from 'react';
import { Hero, Look, Expr, Limb, Pose, basePose, LEG_LEN, LOOKS, toWorld, camT, kf, easeInOut } from '../../engine';
import { INK } from '../../engine/props2';

// The cast for the long J.P. Morgan episode: all built on the one rig. Original caricature-style characters;
// every one is the same body with its own colours and one extra piece.
const suit = LOOKS.suit;
export const MORGAN: Look = { ...suit, skin: '#E0BFA8', skinShade: '#C9A58C', hand: '#E0BFA8', hair: '#F1EEE6', accent: '#8A1E2E', extra: 'tycoon' };
export const BANKER_A: Look = { ...suit, skin: '#CDB394', skinShade: '#B69A7C', hand: '#CDB394', hair: '#4A3426', jacket: '#3A3A4E', jacketShade: '#2E2E40', accent: '#2F6E69' };
export const BANKER_B: Look = { ...suit, skin: '#8F6A50', skinShade: '#785640', hand: '#8F6A50', hair: '#1A1416', jacket: '#4A3A3A', jacketShade: '#382C2C', accent: '#C9940A' };
export const BANKER_C: Look = { ...suit, skin: '#E6CDB4', skinShade: '#CFB69C', hand: '#E6CDB4', hair: '#8E8A84', jacket: '#33423C', jacketShade: '#27332E', accent: '#A8323E' };
export const BANKERS = [BANKER_A, BANKER_B, BANKER_C];
export const ROOSEVELT: Look = { ...suit, skin: '#E3BFA0', skinShade: '#CCA888', hand: '#E3BFA0', hair: '#6A4426', stache: '#6A4426', nose: '#E3BFA0', jacket: '#7A6A4A', jacketShade: '#62553A', accent: '#2F6E69', extra: 'tycoon' };
export const CARNEGIE: Look = { ...suit, skin: '#E6CDB4', skinShade: '#CFB69C', hand: '#E6CDB4', hair: '#D8D4CC', stache: '#D8D4CC', nose: '#E6B8A0', jacket: '#4A5E4A', jacketShade: '#3A4C3A', accent: '#B03A3A', extra: 'tycoon' };
export const CLEVELAND: Look = { ...suit, skin: '#E0BFA8', skinShade: '#C9A58C', hand: '#E0BFA8', hair: '#4A3A30', stache: '#4A3A30', nose: '#D9A890', jacket: '#2E2E3A', jacketShade: '#24242E', accent: '#E9C46A', extra: 'tycoon' };
export const EDISON: Look = { ...LOOKS.mo, skin: '#E6CDB4', skinShade: '#CFB69C', hand: '#E6CDB4', hair: '#C8C4BC', jacket: '#6A5A4A', jacketShade: '#54483A' };
export const BOY: Look = { ...LOOKS.pip, jacket: '#4A6A8A', jacketShade: '#3A5470', accent: '#E9C46A' };
export const GREENE: Look = { ...LOOKS.mom, skin: '#C9A07A', skinShade: '#B08860', hand: '#C9A07A', hair: '#2A1C18', jacket: '#3A5A5A', jacketShade: '#2E4848' };
export const MINER: Look = { ...LOOKS.mo, skin: '#B89A80', skinShade: '#9A7E66', hand: '#B89A80', jacket: '#4A4038', jacketShade: '#3A322C', hair: '#2A2018', accent: '#C9940A' };
export const LAWYER: Look = { ...suit, skin: '#D9B898', skinShade: '#C2A280', hand: '#D9B898', hair: '#2A2430', jacket: '#4A3A4E', jacketShade: '#382C3C', accent: '#C9940A' };
export const TEACHER: Look = { ...LOOKS.mom, jacket: '#5A7A4A', jacketShade: '#46603A' };
export const KID_B: Look = { ...LOOKS.mo, jacket: '#B0503A', jacketShade: '#8C4030' };
export const KID_C: Look = { ...LOOKS.sis, jacket: '#6A4A8A', jacketShade: '#523870' };

export type HatKind = 'top' | 'bowler' | 'cap' | 'fire' | 'none';

/** A character standing with their feet at y = floor, scale s; `t` drives a gentle idle (breathing, blinks). */
export const Me: React.FC<{
  look: Look; x: number; floor: number; s?: number; yaw?: number; face?: Expr; t?: number; armR?: Limb; armL?: Limb; tilt?: number; headTilt?: number;
  rim?: string; hat?: HatKind; pose?: Partial<Pose>; idle?: number; shadow?: number;
}> = ({ look, x, floor, s = 1, yaw = 0, face = 'neutral', t = 0, armR, armL, tilt = 0, headTilt = 0, rim = 'rimR', hat = 'none', pose: extra = {}, idle = 1, shadow = 0.5 }) => {
  const bob = Math.sin(t / 14 + x) * 2 * s * idle;
  const p: Pose = {
    ...basePose,
    x,
    y: floor - LEG_LEN * s + bob,
    scale: s,
    yaw,
    expr: face,
    tilt: tilt + Math.sin(t / 19 + x * 0.1) * 1.2 * idle,
    headTilt,
    look: yaw * 0.6,
    blink: t % 96 < 3 ? 1 : 0,
    armR: armR ?? basePose.armR,
    armL: armL ?? basePose.armL,
    ...extra,
  };
  const top = toWorld(p, { x: 0, y: -232 });
  const fill = { top: '#16131D', bowler: '#1C1824', cap: '#3A3A44', fire: '#B03A3A', none: 'none' }[hat];
  return (
    <g>
      <Hero look={look} pose={p} rimId={rim} shadow={shadow} />
      {hat === 'top' ? (
        <g transform={`translate(${top.x} ${top.y + 6 * s}) scale(${s}) rotate(${p.tilt + p.headTilt})`}>
          <rect x={-70} y={-4} width={140} height={14} rx={6} fill={fill} stroke={INK} strokeWidth={4} />
          <rect x={-44} y={-100} width={88} height={100} rx={8} fill={fill} stroke={INK} strokeWidth={4} />
          <rect x={-44} y={-30} width={88} height={14} fill="#5A5068" />
        </g>
      ) : null}
      {hat === 'bowler' ? (
        <g transform={`translate(${top.x} ${top.y + 6 * s}) scale(${s}) rotate(${p.tilt + p.headTilt})`}>
          <ellipse cx={0} cy={4} rx={80} ry={12} fill={fill} stroke={INK} strokeWidth={4} />
          <path d="M -50 2 Q -50 -64 0 -64 Q 50 -64 50 2 Z" fill={fill} stroke={INK} strokeWidth={4} />
        </g>
      ) : null}
      {hat === 'cap' ? (
        <g transform={`translate(${top.x} ${top.y + 14 * s}) scale(${s}) rotate(${p.tilt + p.headTilt})`}>
          <path d="M -62 6 Q -50 -50 10 -48 Q 62 -46 66 6 Z" fill={fill} stroke={INK} strokeWidth={4} />
          <path d="M 20 6 L 100 12 L 60 22 L 20 14 Z" fill="#2A2A32" stroke={INK} strokeWidth={4} />
        </g>
      ) : null}
      {hat === 'fire' ? (
        <g transform={`translate(${top.x} ${top.y + 12 * s}) scale(${s}) rotate(${p.tilt + p.headTilt})`}>
          <path d="M -66 8 Q -62 -70 0 -72 Q 62 -70 66 8 Z" fill={fill} stroke={INK} strokeWidth={4} />
          <path d="M -80 10 L 80 10 L 70 -4 L -70 -4 Z" fill="#8C2A2A" stroke={INK} strokeWidth={4} />
          <circle cy={-36} r={14} fill="#E9C46A" stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
    </g>
  );
};

/** A gentle camera move: pushes from z0 to z1 and drifts from (x0, y0) to (x1, y1) over the shot. */
export const Cam: React.FC<{ t: number; len: number; x: number; y?: number; z?: number; z1?: number; dx?: number; dy?: number; children: React.ReactNode }> = ({ t, len, x, y = 540, z = 1, z1, dx = 0, dy = 0, children }) => (
  <g transform={camT(kf(t, [[0, x], [len, x + dx]], easeInOut), kf(t, [[0, y], [len, y + dy]], easeInOut), kf(t, [[0, z], [len, z1 ?? z * 1.06]], easeInOut))}>{children}</g>
);
