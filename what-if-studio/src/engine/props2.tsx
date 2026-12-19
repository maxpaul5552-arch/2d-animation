import React from 'react';
import { rnd, clamp, lerp, easeOut, backOut } from './anim';
import { FONT } from './fonts';
import { Glow } from './light';

// A drawing kit for explainer scenes: flat shapes with a dark outline, the same ink as the cast. Every prop is a pure
// function of its own props and a clock `t`, so shots can play them forward, backward or held.
export const INK = '#1D2033';
const W = 4; // outline weight

type P = { x: number; y: number; s?: number };
const at = ({ x, y, s = 1 }: P) => `translate(${x} ${y}) scale(${s})`;

// ---------- backdrops ----------
/** A plain backdrop for doodle-style explainer scenes: a tinted wall, a floor band, a soft pool of light. */
export const Stage: React.FC<{ id: string; wall?: string; floor?: string; floorY?: number; light?: [number, number, number]; kind?: 'wall' | 'paper' | 'night' | 'dusk' }> = ({
  id, wall = '#4A3F58', floor = '#2A2230', floorY = 780, light = [960, 420, 780], kind = 'wall',
}) => {
  const top = kind === 'paper' ? '#F4EAD2' : kind === 'night' ? '#0E1426' : kind === 'dusk' ? '#3A2A5A' : wall;
  const bot = kind === 'paper' ? '#E2D3B2' : kind === 'night' ? '#1C2440' : kind === 'dusk' ? '#E08A4A' : wall;
  return (
    <g>
      <defs>
        <linearGradient id={`${id}bg`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={top} />
          <stop offset="100%" stopColor={bot} />
        </linearGradient>
      </defs>
      <rect x={-400} y={-400} width={2720} height={1900} fill={`url(#${id}bg)`} />
      {kind === 'night'
        ? Array.from({ length: 40 }).map((_, i) => <circle key={i} cx={rnd(3, i) * 1920} cy={rnd(4, i) * 600} r={1.5 + rnd(5, i) * 2} fill="#EFE6C8" opacity={0.4 + 0.5 * rnd(6, i)} />)
        : null}
      {kind === 'dusk' ? <circle cx={light[0]} cy={floorY - 20} r={150} fill="#FFC47A" opacity={0.9} /> : null}
      <rect x={-400} y={floorY} width={2720} height={900} fill={kind === 'paper' ? '#CDB890' : floor} />
      <rect x={-400} y={floorY} width={2720} height={6} fill="#000" opacity={0.18} />
      {kind === 'paper' ? null : <Glow x={light[0]} y={light[1]} r={light[2]} kind="warm" o={0.28} />}
    </g>
  );
};

// ---------- small things ----------
export const Coin: React.FC<{ x: number; y: number; r?: number; c?: string; rot?: number }> = ({ x, y, r = 30, c = '#E9C46A', rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <circle r={r} fill={c} stroke={INK} strokeWidth={W} />
    <circle r={r * 0.68} fill="none" stroke={INK} strokeWidth={2.5} opacity={0.55} />
    <text y={r * 0.3} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={r * 0.9} fill={INK} opacity={0.6}>
      $
    </text>
  </g>
);

export const Lemon: React.FC<{ x: number; y: number; r?: number }> = ({ x, y, r = 26 }) => (
  <g transform={`translate(${x} ${y})`}>
    <ellipse rx={r * 1.2} ry={r} fill="#F6DE4B" stroke={INK} strokeWidth={3.5} />
    <path d={`M ${r * 1.2} 0 q 10 -4 14 -10`} stroke={INK} strokeWidth={3.5} fill="none" strokeLinecap="round" />
    <ellipse cx={-r * 0.35} cy={-r * 0.3} rx={r * 0.3} ry={r * 0.18} fill="#fff" opacity={0.55} />
  </g>
);

export const LemonadeStand: React.FC<P & { t?: number; sign?: string }> = ({ x, y, s = 1, t = 0, sign }) => (
  <g transform={at({ x, y, s })}>
    <ellipse cx={0} cy={4} rx={190} ry={16} fill="#000" opacity={0.25} />
    <rect x={-160} y={-120} width={320} height={120} fill="#F3E3B8" stroke={INK} strokeWidth={W} />
    {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
      <rect key={i} x={-160 + i * 40} y={-250} width={40} height={64} fill={i % 2 ? '#fff' : '#F2A93B'} stroke={INK} strokeWidth={3} />
    ))}
    <path d="M -170 -186 Q 0 -150 170 -186 L 170 -176 Q 0 -140 -170 -176 Z" fill="#E0892A" stroke={INK} strokeWidth={3} />
    <rect x={-150} y={-250} width={8} height={250} fill="#B98B3A" />
    <rect x={142} y={-250} width={8} height={250} fill="#B98B3A" />
    <rect x={-140} y={-110} width={280} height={14} fill="#B98B3A" stroke={INK} strokeWidth={3} />
    <rect x={-70} y={-196} width={140} height={54} rx={8} fill="#FFF7D6" stroke={INK} strokeWidth={3} transform={`rotate(${Math.sin(t / 12) * 1.5} 0 -170)`} />
    <text y={-158} textAnchor="middle" fontFamily={FONT.hand} fontSize={26} fill="#B85A1F">
      {sign ?? 'LEMONADE'}
    </text>
    <rect x={-60} y={-160} width={36} height={50} rx={6} fill="#FFF3A0" stroke={INK} strokeWidth={3} />
    <Lemon x={60} y={-128} r={16} />
  </g>
);

export const LemonTree: React.FC<P> = ({ x, y, s = 1 }) => (
  <g transform={at({ x, y, s })}>
    <ellipse cx={0} cy={4} rx={70} ry={10} fill="#000" opacity={0.25} />
    <rect x={-12} y={-130} width={24} height={130} fill="#7A5230" stroke={INK} strokeWidth={W} />
    <circle cx={0} cy={-170} r={78} fill="#3E8C4A" stroke={INK} strokeWidth={W} />
    <circle cx={-50} cy={-140} r={46} fill="#3E8C4A" stroke={INK} strokeWidth={W} />
    <circle cx={50} cy={-140} r={46} fill="#3E8C4A" stroke={INK} strokeWidth={W} />
    {[[-30, -180], [34, -160], [-4, -130], [50, -200], [-56, -150]].map(([lx, ly], i) => <Lemon key={i} x={lx} y={ly} r={11} />)}
  </g>
);

export const Smoke: React.FC<{ x: number; y: number; t: number; n?: number; c?: string; rise?: number }> = ({ x, y, t, n = 4, c = '#CFC8D8', rise = 160 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const k = ((t / 40 + i / n) % 1);
      return <circle key={i} cx={x + Math.sin(k * 6 + i) * 18 + k * 40} cy={y - k * rise} r={14 + k * 30} fill={c} opacity={0.65 * (1 - k)} />;
    })}
  </g>
);

export const Locomotive: React.FC<P & { t?: number; dir?: 1 | -1; color?: string }> = ({ x, y, s = 1, t = 0, dir = 1, color = '#B03A3A' }) => (
  <g transform={`translate(${x} ${y}) scale(${s * dir} ${s})`}>
    <ellipse cx={0} cy={4} rx={190} ry={12} fill="#000" opacity={0.25} />
    <rect x={-150} y={-150} width={110} height={110} fill={color} stroke={INK} strokeWidth={W} />
    <rect x={-170} y={-170} width={150} height={26} fill="#2A2634" stroke={INK} strokeWidth={W} />
    <rect x={-136} y={-130} width={42} height={44} fill="#FFE9A8" stroke={INK} strokeWidth={3} />
    <rect x={-40} y={-120} width={190} height={80} rx={40} fill="#2F2A3A" stroke={INK} strokeWidth={W} />
    <rect x={40} y={-170} width={34} height={56} fill="#2A2634" stroke={INK} strokeWidth={W} />
    <path d="M 30 -170 L 84 -170 L 74 -190 L 40 -190 Z" fill="#2A2634" stroke={INK} strokeWidth={3} />
    <circle cx={150} cy={-80} r={14} fill="#FFE27A" stroke={INK} strokeWidth={3} />
    <path d="M 150 -40 L 200 0 L 120 0 Z" fill="#6A5F78" stroke={INK} strokeWidth={3} />
    {[-100, -30, 40, 110].map((wx, i) => (
      <g key={i} transform={`translate(${wx} -26) rotate(${(t * 6 * dir) % 360})`}>
        <circle r={i === 0 ? 34 : 26} fill="#3A3548" stroke={INK} strokeWidth={W} />
        <path d="M -20 0 L 20 0 M 0 -20 L 0 20" stroke="#8A8294" strokeWidth={4} />
      </g>
    ))}
    <Smoke x={57} y={-190} t={t} />
  </g>
);

export const Track: React.FC<{ x0: number; x1: number; y: number }> = ({ x0, x1, y }) => (
  <g>
    {Array.from({ length: Math.ceil((x1 - x0) / 40) }).map((_, i) => <rect key={i} x={x0 + i * 40} y={y + 4} width={14} height={26} fill="#5A4030" />)}
    <rect x={x0} y={y} width={x1 - x0} height={7} fill="#8A8294" />
    <rect x={x0} y={y + 14} width={x1 - x0} height={7} fill="#6A5F78" />
  </g>
);

export const Bulb: React.FC<P & { face?: 'mad' | 'smile' | 'shock' | null; hair?: string; glasses?: boolean; glow?: number; stache?: boolean }> = ({ x, y, s = 1, face = null, hair, glasses = false, glow = 1, stache = false }) => (
  <g transform={at({ x, y, s })}>
    <Glow x={0} y={-70} r={190 * glow} kind="warm" o={0.8 * glow} />
    <path d="M -34 -20 Q -96 -80 -70 -150 Q -40 -214 0 -214 Q 40 -214 70 -150 Q 96 -80 34 -20 Z" fill="#FFF3B0" stroke={INK} strokeWidth={W} />
    <rect x={-32} y={-24} width={64} height={22} fill="#8A8294" stroke={INK} strokeWidth={W} />
    <rect x={-26} y={-4} width={52} height={14} fill="#6A5F78" stroke={INK} strokeWidth={W} />
    <path d="M -10 -24 L -12 -80 L 12 -80 L 10 -24" stroke="#C9940A" strokeWidth={4} fill="none" />
    {hair ? <path d="M -70 -150 Q -50 -230 0 -222 Q 56 -230 74 -150 Q 54 -190 0 -186 Q -54 -190 -70 -150 Z" fill={hair} stroke={INK} strokeWidth={3} /> : null}
    {face ? (
      <g>
        <ellipse cx={-24} cy={-120} rx={8} ry={face === 'shock' ? 12 : 9} fill={INK} />
        <ellipse cx={24} cy={-120} rx={8} ry={face === 'shock' ? 12 : 9} fill={INK} />
        {face === 'mad' ? <path d="M -40 -142 L -12 -132 M 40 -142 L 12 -132" stroke={INK} strokeWidth={5} strokeLinecap="round" /> : null}
        <path d={face === 'smile' ? 'M -18 -92 Q 0 -74 18 -92' : face === 'mad' ? 'M -18 -84 Q 0 -98 18 -84' : 'M -8 -92 Q 0 -80 8 -92 Z'} stroke={INK} strokeWidth={5} fill={face === 'shock' ? INK : 'none'} strokeLinecap="round" />
      </g>
    ) : null}
    {glasses ? (
      <g stroke={INK} strokeWidth={4} fill="none">
        <circle cx={-24} cy={-120} r={17} />
        <circle cx={24} cy={-120} r={17} />
        <path d="M -7 -120 L 7 -120" />
      </g>
    ) : null}
    {stache ? <path d="M 0 -100 Q -30 -112 -50 -92 Q -30 -80 0 -92 Q 30 -80 50 -92 Q 30 -112 0 -100 Z" fill="#F4F1EA" stroke={INK} strokeWidth={3} /> : null}
  </g>
);

export const Plug: React.FC<{ x: number; y: number; dir: 1 | -1; s?: number }> = ({ x, y, dir, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${dir * s} ${s})`}>
    <rect x={-110} y={-26} width={90} height={52} rx={12} fill="#2A2634" stroke={INK} strokeWidth={W} />
    <rect x={-20} y={-18} width={44} height={10} fill="#C9C4BC" stroke={INK} strokeWidth={3} />
    <rect x={-20} y={8} width={44} height={10} fill="#C9C4BC" stroke={INK} strokeWidth={3} />
    <path d="M -110 0 Q -170 0 -190 40" stroke="#2A2634" strokeWidth={14} fill="none" strokeLinecap="round" />
  </g>
);

export const Beam: React.FC<P & { rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-120} y={-34} width={240} height={14} fill="#8A94A8" stroke={INK} strokeWidth={W} />
    <rect x={-120} y={20} width={240} height={14} fill="#8A94A8" stroke={INK} strokeWidth={W} />
    <rect x={-8} y={-22} width={16} height={44} fill="#7A8498" stroke={INK} strokeWidth={W} />
  </g>
);

export const Pencil: React.FC<P & { rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-70} y={-9} width={110} height={18} fill="#F2B33D" stroke={INK} strokeWidth={3} />
    <path d="M 40 -9 L 74 0 L 40 9 Z" fill="#EBC9A0" stroke={INK} strokeWidth={3} />
    <rect x={-84} y={-9} width={14} height={18} fill="#E06A5A" stroke={INK} strokeWidth={3} />
  </g>
);

export const Vault: React.FC<P & { open?: number }> = ({ x, y, s = 1, open = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-230} y={-330} width={460} height={330} rx={14} fill="#4A5060" stroke={INK} strokeWidth={W} />
    <rect x={-210} y={-310} width={420} height={290} rx={8} fill="#2A2E3A" stroke={INK} strokeWidth={3} />
    <g transform={`translate(0 -165) scale(${1 - 0.55 * open} 1) translate(${-open * 120} 0)`}>
      <circle r={118} fill="#8A94A8" stroke={INK} strokeWidth={W} />
      <circle r={86} fill="#6A7488" stroke={INK} strokeWidth={4} />
      <path d="M -60 0 L 60 0 M 0 -60 L 0 60 M -42 -42 L 42 42 M 42 -42 L -42 42" stroke={INK} strokeWidth={8} strokeLinecap="round" />
      <circle r={14} fill="#C9940A" stroke={INK} strokeWidth={3} />
    </g>
  </g>
);

export const GoldBars: React.FC<{ x: number; y: number; n: number; s?: number }> = ({ x, y, n, s = 1 }) => (
  <g transform={at({ x, y, s })}>
    {Array.from({ length: n }).map((_, i) => {
      const row = Math.floor((Math.sqrt(8 * i + 1) - 1) / 2);
      const col = i - (row * (row + 1)) / 2;
      return (
        <g key={i} transform={`translate(${(col - row / 2) * 84} ${-row * 34})`}>
          <path d="M -40 0 L 40 0 L 32 -28 L -32 -28 Z" fill="#E9C46A" stroke={INK} strokeWidth={3} />
          <path d="M -32 -28 L 32 -28 L 28 -34 L -28 -34 Z" fill="#FFE59A" stroke={INK} strokeWidth={2.5} />
        </g>
      );
    })}
  </g>
);

export const Bill: React.FC<P & { rot?: number; gold?: boolean }> = ({ x, y, s = 1, rot = 0, gold = false }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-130} y={-62} width={260} height={124} rx={8} fill="#CFE3B8" stroke={INK} strokeWidth={W} />
    <rect x={-116} y={-48} width={232} height={96} rx={4} fill="none" stroke="#4E7A4A" strokeWidth={3} />
    <circle r={32} fill="#B6D29C" stroke="#4E7A4A" strokeWidth={3} />
    <text y={14} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill="#3E6A3A">
      $
    </text>
    {gold ? <path d="M 70 62 L 130 62 L 122 90 L 78 90 Z" fill="#E9C46A" stroke={INK} strokeWidth={3} /> : null}
  </g>
);

export const Hand: React.FC<{ x: number; y: number; rot?: number; sleeve?: string; len?: number; s?: number }> = ({ x, y, rot = 0, sleeve = '#262A36', len = 420, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-46} y={-len} width={92} height={len - 10} rx={36} fill={sleeve} stroke={INK} strokeWidth={4} />
    <ellipse cx={0} cy={4} rx={50} ry={44} fill="#E0BFA8" stroke={INK} strokeWidth={4} />
    <ellipse cx={34} cy={-6} rx={14} ry={24} fill="#D2AE96" stroke={INK} strokeWidth={3} transform="rotate(-30 34 -6)" />
  </g>
);

export const Calendar: React.FC<P & { month?: string; day?: string; flip?: number }> = ({ x, y, s = 1, month = 'FEB', day = '8', flip = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-120} y={-140} width={240} height={280} rx={12} fill="#F4EEE0" stroke={INK} strokeWidth={W} />
    <path d="M -120 -140 L 120 -140 L 120 -80 L -120 -80 Z" fill="#C0392B" stroke={INK} strokeWidth={W} />
    <circle cx={-60} cy={-146} r={9} fill="#2A2634" />
    <circle cx={60} cy={-146} r={9} fill="#2A2634" />
    <text y={-98} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill="#fff">
      {month}
    </text>
    <text y={58} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={132} fill={INK}>
      {day}
    </text>
    {flip > 0 ? <path d={`M -120 -80 L 120 -80 L 120 ${-80 + 220 * flip} L -120 ${-80 + 220 * flip} Z`} fill="#F4EEE0" opacity={0.9} /> : null}
  </g>
);

export const Clock: React.FC<{ x: number; y: number; r?: number; t?: number; speed?: number }> = ({ x, y, r = 70, t = 0, speed = 3 }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#F4EEE0" stroke={INK} strokeWidth={W} />
    {Array.from({ length: 12 }).map((_, i) => <path key={i} d={`M 0 ${-r + 6} L 0 ${-r + 14}`} stroke={INK} strokeWidth={3} transform={`rotate(${i * 30})`} />)}
    <path d={`M 0 0 L 0 ${-r * 0.75}`} stroke={INK} strokeWidth={5} strokeLinecap="round" transform={`rotate(${t * speed})`} />
    <path d={`M 0 0 L 0 ${-r * 0.5}`} stroke={INK} strokeWidth={7} strokeLinecap="round" transform={`rotate(${t * speed / 12 + 40})`} />
    <circle r={5} fill={INK} />
  </g>
);

export const Ship: React.FC<P & { t?: number; dir?: 1 | -1; hull?: string; funnels?: number }> = ({ x, y, s = 1, t = 0, dir = 1, hull = '#2A2E3A', funnels = 3 }) => (
  <g transform={`translate(${x} ${y + Math.sin(t / 12) * 4}) scale(${s * dir} ${s}) rotate(${Math.sin(t / 15) * 1.2})`}>
    <path d="M -230 -40 L 250 -40 L 200 30 L -190 30 Z" fill={hull} stroke={INK} strokeWidth={W} />
    <rect x={-230} y={-50} width={480} height={12} fill="#C0392B" stroke={INK} strokeWidth={3} />
    <rect x={-150} y={-100} width={300} height={52} fill="#EFE6D0" stroke={INK} strokeWidth={W} />
    {[-120, -80, -40, 0, 40, 80, 120].map((wx) => <circle key={wx} cx={wx} cy={-74} r={9} fill="#2A2E3A" />)}
    {Array.from({ length: funnels }).map((_, i) => {
      const fx = -90 + i * 70;
      return (
        <g key={i}>
          <rect x={fx - 20} y={-170} width={40} height={72} fill="#E9C46A" stroke={INK} strokeWidth={W} />
          <rect x={fx - 20} y={-176} width={40} height={14} fill="#2A2634" stroke={INK} strokeWidth={3} />
          <Smoke x={fx} y={-176} t={t + i * 9} n={2} rise={90} />
        </g>
      );
    })}
    <path d="M -240 36 Q -200 52 -160 36 T -80 36 T 0 36 T 80 36 T 160 36 T 240 36" stroke="#8FB8E0" strokeWidth={7} fill="none" strokeLinecap="round" />
  </g>
);

export const Newspaper: React.FC<P & { head: string; sub?: string; rot?: number }> = ({ x, y, s = 1, head, sub, rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-210} y={-250} width={420} height={500} fill="#EDE4CE" stroke={INK} strokeWidth={W} />
    <text y={-190} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={34} fill={INK}>
      THE DAILY TIMES
    </text>
    <path d="M -190 -170 L 190 -170" stroke={INK} strokeWidth={4} />
    <text y={-110} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={head.length > 16 ? 48 : 66} fill={INK}>
      {head}
    </text>
    {sub ? (
      <text y={-60} textAnchor="middle" fontFamily={FONT.ui} fontSize={26} fill="#5A5266">
        {sub}
      </text>
    ) : null}
    <rect x={-190} y={-30} width={170} height={110} fill="#B8AE98" />
    {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={-4} y={-26 + i * 24} width={190 - ((i * 37) % 60)} height={9} fill="#8A8294" />)}
    {[0, 1, 2, 3, 4, 5, 6].map((i) => <rect key={`b${i}`} x={-190} y={110 + i * 20} width={380 - ((i * 53) % 120)} height={8} fill="#8A8294" />)}
  </g>
);

export const Factory: React.FC<P & { t?: number; stamp?: boolean }> = ({ x, y, s = 1, t = 0, stamp = false }) => (
  <g transform={at({ x, y, s })}>
    <ellipse cx={0} cy={4} rx={180} ry={12} fill="#000" opacity={0.25} />
    <rect x={-170} y={-150} width={340} height={150} fill="#6A5F78" stroke={INK} strokeWidth={W} />
    <path d="M -170 -150 L -110 -200 L -50 -150 L 10 -200 L 70 -150 L 130 -200 L 170 -170 L 170 -150 Z" fill="#574D66" stroke={INK} strokeWidth={W} />
    {[-120, -60, 0, 60, 120].map((wx) => <rect key={wx} x={wx - 16} y={-120} width={32} height={40} fill="#FFD27A" stroke={INK} strokeWidth={3} opacity={0.9} />)}
    <rect x={90} y={-290} width={44} height={140} fill="#7A6F88" stroke={INK} strokeWidth={W} />
    <rect x={-130} y={-260} width={40} height={110} fill="#7A6F88" stroke={INK} strokeWidth={W} />
    <Smoke x={112} y={-290} t={t} />
    <Smoke x={-110} y={-260} t={t + 11} />
    {stamp ? <rect x={-60} y={-60} width={120} height={60} fill="#B03A3A" stroke={INK} strokeWidth={3} /> : null}
  </g>
);

export const Gavel: React.FC<P & { rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-14} y={-10} width={28} height={190} rx={8} fill="#8A5A30" stroke={INK} strokeWidth={W} />
    <rect x={-80} y={-70} width={160} height={74} rx={14} fill="#A06A36" stroke={INK} strokeWidth={W} />
    <rect x={-80} y={-50} width={160} height={10} fill="#6E4420" />
  </g>
);

export const Columns: React.FC<{ id: string; x: number; y: number; w: number; h: number; n?: number; lit?: number; sign?: string; tone?: 'stone' | 'dark' }> = ({ id, x, y, w, h, n = 6, lit = 0, sign, tone = 'stone' }) => {
  const stone = tone === 'stone' ? '#8A7E98' : '#3A3448';
  const shade = tone === 'stone' ? '#3E3650' : '#1E1A28';
  const gap = (w - 60) / (n - 1);
  return (
    <g transform={`translate(${x} ${y})`}>
      <defs>
        <linearGradient id={`${id}c`} x1="0" x2="1">
          <stop offset="0%" stopColor={stone} />
          <stop offset="60%" stopColor={tone === 'stone' ? '#6A5F78' : '#2A2536'} />
          <stop offset="100%" stopColor={shade} />
        </linearGradient>
      </defs>
      <polygon points={`${-w / 2 - 20},${-h * 0.62} ${w / 2 + 20},${-h * 0.62} 0,${-h}`} fill={tone === 'stone' ? '#5A5068' : '#2A2536'} stroke={INK} strokeWidth={W} />
      <polygon points={`${-w / 2 + 30},${-h * 0.65} ${w / 2 - 30},${-h * 0.65} 0,${-h * 0.93}`} fill={shade} opacity={0.6} />
      <rect x={-w / 2 - 20} y={-h * 0.62} width={w + 40} height={h * 0.08} fill={tone === 'stone' ? '#6A5F78' : '#2E2938'} stroke={INK} strokeWidth={W} />
      {sign ? (
        <text y={-h * 0.64 + 44} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={h * 0.07} letterSpacing={10} fill="#E9C46A">
          {sign}
        </text>
      ) : null}
      {Array.from({ length: n }).map((_, i) => (
        <g key={i}>
          <rect x={-w / 2 + 30 + i * gap - 22} y={-h * 0.54} width={44} height={h * 0.54} fill={`url(#${id}c)`} stroke={INK} strokeWidth={3} />
          <rect x={-w / 2 + 30 + i * gap - 30} y={-h * 0.54} width={60} height={14} fill={stone} stroke={INK} strokeWidth={3} />
          <rect x={-w / 2 + 30 + i * gap - 30} y={-14} width={60} height={14} fill={stone} stroke={INK} strokeWidth={3} />
        </g>
      ))}
      {lit > 0 ? (
        <g>
          <rect x={-38} y={-h * 0.34} width={76} height={h * 0.34} fill="#FFC56A" stroke={INK} strokeWidth={3} opacity={0.95} />
          <Glow x={0} y={-h * 0.18} r={h * 0.5} kind="warm" o={0.7 * lit} />
        </g>
      ) : null}
      <rect x={-w / 2 - 30} y={0} width={w + 60} height={20} fill={stone} stroke={INK} strokeWidth={W} />
      <rect x={-w / 2 - 50} y={20} width={w + 100} height={20} fill={tone === 'stone' ? '#574D66' : '#2A2536'} stroke={INK} strokeWidth={W} />
    </g>
  );
};

export const Spines: React.FC<{ x: number; y: number; w: number; h: number; seed?: number; rows?: number }> = ({ x, y, w, h, seed = 2, rows = 4 }) => {
  const cols = ['#7A2A38', '#2F5A6A', '#B88A3A', '#3E6A4A', '#5A3A6A', '#8A5A3A', '#2A3A5A', '#A04A3A'];
  const out: React.ReactNode[] = [];
  const rh = h / rows;
  for (let r = 0; r < rows; r++) {
    let bx = x;
    let i = 0;
    while (bx < x + w - 24) {
      const bw = 18 + rnd(seed + r, i) * 18;
      const bh = rh * (0.62 + rnd(seed + 9, r * 31 + i) * 0.3);
      out.push(<rect key={`${r}-${i}`} x={bx} y={y + (r + 1) * rh - bh - 8} width={bw} height={bh} fill={cols[(i + r * 3) % cols.length]} stroke={INK} strokeWidth={2} />);
      out.push(<rect key={`g${r}-${i}`} x={bx + 2} y={y + (r + 1) * rh - bh + 8} width={bw - 4} height={3} fill="#E9C46A" opacity={0.8} />);
      bx += bw + 1;
      i++;
    }
    out.push(<rect key={`s${r}`} x={x - 10} y={y + (r + 1) * rh - 8} width={w + 20} height={10} fill="#4A2F22" stroke={INK} strokeWidth={3} />);
  }
  return <g>{out}</g>;
};

export const WorldMap: React.FC<{ x: number; y: number; w: number; h: number; pins?: [number, number][]; t?: number; paper?: string }> = ({ x, y, w, h, pins = [], t = 0, paper = '#EADFC4' }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect width={w} height={h} fill={paper} stroke={INK} strokeWidth={W} />
    {[[0.12, 0.28, 0.2, 0.28], [0.3, 0.52, 0.12, 0.34], [0.5, 0.26, 0.16, 0.3], [0.52, 0.5, 0.14, 0.32], [0.7, 0.3, 0.2, 0.3], [0.8, 0.66, 0.1, 0.16]].map(([px, py, pw, ph], i) => (
      <path key={i} d={`M ${px * w} ${py * h} q ${pw * w * 0.5} ${-ph * h * 0.35} ${pw * w} 0 q ${pw * w * 0.12} ${ph * h * 0.6} ${-pw * w * 0.4} ${ph * h} q ${-pw * w * 0.5} ${-ph * h * 0.2} ${-pw * w * 0.6} ${-ph * h}`} fill="#C9B48A" stroke="#8A7650" strokeWidth={3} />
    ))}
    {pins.map(([px, py], i) => {
      const k = backOut(clamp((t - i * 4) / 8));
      return (
        <g key={i} transform={`translate(${px * w} ${py * h}) scale(${k})`}>
          <path d="M 0 0 L -9 -26 A 14 14 0 1 1 9 -26 Z" fill="#C0392B" stroke={INK} strokeWidth={3} />
          <circle cy={-30} r={5} fill="#fff" />
        </g>
      );
    })}
  </g>
);

export const Telegram: React.FC<P & { text?: string; rot?: number }> = ({ x, y, s = 1, text = 'APPROVED', rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-190} y={-110} width={380} height={220} fill="#F1E8CC" stroke={INK} strokeWidth={W} />
    <rect x={-190} y={-110} width={380} height={40} fill="#C0392B" stroke={INK} strokeWidth={W} />
    <text y={-80} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={26} letterSpacing={6} fill="#fff">
      TELEGRAM
    </text>
    {[0, 1, 2].map((i) => <rect key={i} x={-160} y={-40 + i * 28} width={320 - i * 70} height={10} fill="#8A8294" />)}
    <text y={86} textAnchor="middle" fontFamily={FONT.hand} fontSize={36} fill="#8A1E2E">
      {text}
    </text>
  </g>
);

export const Stamp: React.FC<{ x: number; y: number; t: number; text: string; color?: string; rot?: number; size?: number }> = ({ x, y, t, text, color = '#B03A3A', rot = -8, size = 70 }) => {
  if (t < 0) return null;
  const k = clamp(t / 5);
  const sc = lerp(2.2, 1, easeOut(k));
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${sc})`} opacity={k}>
      <rect x={-text.length * size * 0.36} y={-size * 0.8} width={text.length * size * 0.72} height={size * 1.4} rx={10} fill="none" stroke={color} strokeWidth={8} />
      <text y={size * 0.28} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={size} letterSpacing={4} fill={color}>
        {text}
      </text>
    </g>
  );
};

export const Graph: React.FC<{ x: number; y: number; w: number; h: number; t: number; dur?: number; up?: boolean }> = ({ x, y, w, h, t, dur = 24, up = false }) => {
  const pts = [0, 0.05, 0.12, 0.1, 0.2, 0.3, 0.28, 0.55, 0.85, 1].map((v, i, a) => [(i / (a.length - 1)) * w, (up ? 1 - v : v) * h]);
  const d = pts.map(([px, py], i) => `${i ? 'L' : 'M'} ${px} ${py}`).join(' ');
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={-20} y={-20} width={w + 40} height={h + 40} rx={12} fill="#1B2236" stroke={INK} strokeWidth={W} />
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M 0 ${(i * h) / 3} L ${w} ${(i * h) / 3}`} stroke="#2E3855" strokeWidth={2} />)}
      <path d={d} stroke="#E8505B" strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={1400} strokeDashoffset={1400 * (1 - clamp(t / dur))} />
    </g>
  );
};

export const Dominoes: React.FC<{ x: number; y: number; n?: number; t: number; stopAt?: number; gap?: number }> = ({ x, y, n = 9, t, stopAt = n, gap = 78 }) => (
  <g transform={`translate(${x} ${y})`}>
    {Array.from({ length: n }).map((_, i) => {
      const fall = i < stopAt ? clamp((t - i * 4) / 10) : 0;
      return (
        <g key={i} transform={`translate(${i * gap} 0) rotate(${fall * 78} 0 0)`}>
          <rect x={-14} y={-120} width={28} height={120} rx={4} fill="#F4EEE0" stroke={INK} strokeWidth={3.5} />
          <circle cy={-84} r={5} fill={INK} />
          <circle cy={-60} r={5} fill={INK} />
          <circle cy={-36} r={5} fill={INK} />
        </g>
      );
    })}
  </g>
);

export const Jar: React.FC<{ x: number; y: number; s?: number; coins?: number; label?: string }> = ({ x, y, s = 1, coins = 14, label }) => (
  <g transform={at({ x, y, s })}>
    <ellipse cx={0} cy={4} rx={100} ry={12} fill="#000" opacity={0.25} />
    {Array.from({ length: coins }).map((_, i) => <Coin key={i} x={-52 + (i % 4) * 34 + rnd(1, i) * 8} y={-30 - Math.floor(i / 4) * 24} r={20} rot={rnd(2, i) * 40} />)}
    <path d="M -80 -230 L -88 -30 Q -88 0 -60 0 L 60 0 Q 88 0 88 -30 L 80 -230 Z" fill="#BFE3F2" opacity={0.35} stroke={INK} strokeWidth={W} />
    <rect x={-92} y={-262} width={184} height={34} rx={10} fill="#C9940A" stroke={INK} strokeWidth={W} />
    {label ? (
      <g>
        <rect x={-70} y={-170} width={140} height={60} rx={6} fill="#F4EEE0" stroke={INK} strokeWidth={3} />
        <text y={-128} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={22} fill="#B03A3A">
          {label}
        </text>
      </g>
    ) : null}
  </g>
);

export const Ledger: React.FC<P & { rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-120} y={-80} width={240} height={160} rx={6} fill="#6A3A2A" stroke={INK} strokeWidth={W} />
    <rect x={-110} y={-70} width={220} height={140} fill="#F1E8CC" stroke={INK} strokeWidth={3} />
    <path d="M 0 -70 L 0 70" stroke={INK} strokeWidth={3} />
    {[0, 1, 2, 3, 4].map((i) => (
      <g key={i}>
        <rect x={-96} y={-52 + i * 26} width={80} height={8} fill="#8A8294" />
        <rect x={14} y={-52 + i * 26} width={72} height={8} fill="#8A8294" />
      </g>
    ))}
  </g>
);

export const Phone: React.FC<P & { ring?: number }> = ({ x, y, s = 1, ring = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${Math.sin(ring * 2) * 2})`}>
    <ellipse cx={0} cy={4} rx={110} ry={12} fill="#000" opacity={0.25} />
    <path d="M -100 0 L -80 -60 Q 0 -90 80 -60 L 100 0 Z" fill="#2A2634" stroke={INK} strokeWidth={W} />
    <rect x={-120} y={-86} width={240} height={26} rx={13} fill="#3A3548" stroke={INK} strokeWidth={W} />
    <circle r={26} cy={-30} fill="#8A8294" stroke={INK} strokeWidth={3} />
    {ring > 0 ? <path d="M -140 -120 L -170 -140 M 140 -120 L 170 -140 M 0 -134 L 0 -170" stroke="#E9C46A" strokeWidth={6} strokeLinecap="round" opacity={0.5 + 0.5 * Math.sin(ring)} /> : null}
  </g>
);

export const RuleBook: React.FC<P & { title: string; rot?: number; dusty?: boolean }> = ({ x, y, s = 1, title, rot = 0, dusty = true }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <rect x={-150} y={-190} width={300} height={380} rx={10} fill="#3A4A6A" stroke={INK} strokeWidth={W} />
    <rect x={-132} y={-170} width={264} height={110} fill="#F1E8CC" stroke={INK} strokeWidth={3} />
    <text x={0} y={-132} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={26} fill={INK}>
      {title.split('|')[0]}
    </text>
    <text x={0} y={-98} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={26} fill={INK}>
      {title.split('|')[1] ?? ''}
    </text>
    {dusty ? Array.from({ length: 12 }).map((_, i) => <circle key={i} cx={-130 + rnd(8, i) * 260} cy={-180 + rnd(9, i) * 360} r={3 + rnd(3, i) * 5} fill="#CFC8D8" opacity={0.5} />) : null}
  </g>
);

export const Snow: React.FC<{ t: number; n?: number }> = ({ t, n = 60 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const k = (t / 160 + rnd(5, i)) % 1;
      return <circle key={i} cx={((rnd(6, i) * 2100 + Math.sin(t / 20 + i) * 30) % 2100) - 100} cy={k * 1200 - 60} r={3 + rnd(7, i) * 4} fill="#fff" opacity={0.7} />;
    })}
  </g>
);

export const Cart: React.FC<P & { full?: boolean }> = ({ x, y, s = 1, full = false }) => (
  <g transform={at({ x, y, s })}>
    <ellipse cx={0} cy={6} rx={110} ry={10} fill="#000" opacity={0.25} />
    <path d="M -100 -80 L 100 -80 L 80 0 L -80 0 Z" fill="#4A3F58" stroke={INK} strokeWidth={W} />
    {full ? <path d="M -90 -80 Q -50 -140 0 -110 Q 50 -140 90 -80 Z" fill="#14101C" stroke={INK} strokeWidth={3} /> : null}
    <circle cx={-60} cy={6} r={20} fill="#2A2634" stroke={INK} strokeWidth={4} />
    <circle cx={60} cy={6} r={20} fill="#2A2634" stroke={INK} strokeWidth={4} />
  </g>
);

export const Ticket: React.FC<P & { text?: string; rot?: number }> = ({ x, y, s = 1, text = 'FIRST CLASS', rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <path d="M -170 -80 L 170 -80 L 170 -20 Q 150 0 170 20 L 170 80 L -170 80 L -170 20 Q -150 0 -170 -20 Z" fill="#F1E8CC" stroke={INK} strokeWidth={W} />
    <text y={-20} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={34} fill={INK}>
      {text}
    </text>
    <text y={28} textAnchor="middle" fontFamily={FONT.ui} fontSize={24} fill="#5A5266">
      SOUTHAMPTON - NEW YORK
    </text>
  </g>
);

export const Web: React.FC<{ cx: number; cy: number; pts: [number, number][]; t: number }> = ({ cx, cy, pts, t }) => (
  <g>
    {pts.map(([px, py], i) => (
      <path key={i} d={`M ${cx} ${cy} L ${px} ${py}`} stroke="#E8505B" strokeWidth={5} strokeDasharray={900} strokeDashoffset={900 * (1 - clamp((t - i * 3) / 10))} opacity={0.8} />
    ))}
    <circle cx={cx} cy={cy} r={18} fill="#E9C46A" stroke={INK} strokeWidth={W} />
  </g>
);

export const Portrait: React.FC<{ x: number; y: number; s?: number; hair?: string; skin?: string; stache?: string }> = ({ x, y, s = 1, hair = '#2A1C18', skin = '#E0BFA8', stache }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-70} y={-90} width={140} height={180} rx={8} fill="#8A5A30" stroke={INK} strokeWidth={W} />
    <rect x={-58} y={-78} width={116} height={156} fill="#3A3448" />
    <path d="M -50 78 Q -50 20 0 14 Q 50 20 50 78 Z" fill="#20202C" />
    <circle cy={-14} r={34} fill={skin} stroke={INK} strokeWidth={3} />
    <path d="M -34 -22 Q 0 -66 34 -22 Q 0 -44 -34 -22 Z" fill={hair} />
    {stache ? <path d="M 0 0 Q -22 -8 -34 6 Q -16 14 0 6 Q 16 14 34 6 Q 22 -8 0 0 Z" fill={stache} stroke={INK} strokeWidth={2} /> : null}
  </g>
);

export const Flag: React.FC<P & { t?: number }> = ({ x, y, s = 1, t = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-5} y={-300} width={10} height={300} fill="#B8AE98" stroke={INK} strokeWidth={3} />
    <path d={`M 5 -300 Q 60 ${-310 + Math.sin(t / 8) * 6} 120 -296 L 120 -216 Q 60 ${-226 + Math.sin(t / 8) * 6} 5 -214 Z`} fill="#B03A3A" stroke={INK} strokeWidth={3} />
    {[0, 1, 2].map((i) => <path key={i} d={`M 5 ${-282 + i * 24} Q 60 ${-292 + i * 24 + Math.sin(t / 8) * 6} 120 ${-278 + i * 24}`} stroke="#fff" strokeWidth={8} fill="none" />)}
    <rect x={5} y={-300} width={44} height={44} fill="#2A3A6A" />
  </g>
);

export const Tower: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-60} y={-420} width={120} height={420} fill="#7A6F88" stroke={INK} strokeWidth={W} />
    <polygon points="-70,-420 70,-420 0,-500" fill="#574D66" stroke={INK} strokeWidth={W} />
    <circle cy={-340} r={44} fill="#F4EEE0" stroke={INK} strokeWidth={W} />
    <path d="M 0 -340 L 0 -372 M 0 -340 L 24 -332" stroke={INK} strokeWidth={5} strokeLinecap="round" />
    {[0, 1, 2].map((i) => <rect key={i} x={-16} y={-250 + i * 70} width={32} height={46} rx={14} fill="#15111E" />)}
  </g>
);

export const Tray: React.FC<P> = ({ x, y, s = 1 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-120} y={-14} width={240} height={30} rx={8} fill="#9AA4B6" stroke={INK} strokeWidth={W} />
    <rect x={-100} y={-40} width={90} height={30} rx={6} fill="#F2A93B" stroke={INK} strokeWidth={3} />
    <circle cx={50} cy={-34} r={26} fill="#E8D4A0" stroke={INK} strokeWidth={3} />
  </g>
);
