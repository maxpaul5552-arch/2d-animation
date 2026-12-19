import React from 'react';
import { rnd, clamp } from '../anim';
import { DuskSky, Sun, Skyline, Haze } from '../kit';
import { Glow } from '../light';
import { FONT } from '../fonts';

// A city street at dusk, 1907: a stone bank with a columned front on the right, a dark neighbour on the left, gas
// lamps, cobbles, and a queue of silhouettes along the pavement. `queue` is how many people wait (0 for a calm
// street), `shutter` lowers the bank's grille (0..1), `lit` is how warmly the doorway glows, `sign` the board over the
// door. Characters stand on the pavement at about y 840 (feet) in front of the queue.
export const STREET = { ground: 800, bankX0: 1010, bankX1: 1790 };

export const Person: React.FC<{ x: number; y: number; s: number; seed: number; t: number; hat: 'top' | 'bowler' | 'flat' | 'bonnet'; coat: string; wave?: number }> = ({ x, y, s, seed, t, hat, coat, wave = 0 }) => {
  const sway = Math.sin(t / 14 + seed * 3) * 2 * s;
  return (
    <g transform={`translate(${x + sway} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={4} rx={44} ry={10} fill="#000" opacity={0.3} />
      <path d="M -26 -120 Q -34 -40 -30 0 L 30 0 Q 34 -40 26 -120 Q 0 -134 -26 -120 Z" fill={coat} />
      <path d="M 8 -120 Q 30 -40 30 0 L 12 0 Q 14 -50 8 -120 Z" fill="#000" opacity={0.28} />
      {/* an arm lifted with a passbook */}
      {wave > 0 ? <path d={`M 20 -104 Q 56 ${-130 - wave * 30} 50 ${-168 - wave * 20}`} stroke={coat} strokeWidth={16} fill="none" strokeLinecap="round" /> : null}
      {wave > 0 ? <rect x={36} y={-196 - wave * 20} width={26} height={34} rx={3} fill="#E8DFC8" transform={`rotate(${12 + Math.sin(t / 3 + seed) * 8} 49 ${-180 - wave * 20})`} /> : null}
      <circle cx={0} cy={-148} r={24} fill="#C7B39A" />
      <path d="M -24 -148 Q 0 -134 24 -148" fill="#000" opacity={0.18} />
      {hat === 'top' ? (
        <g>
          <rect x={-34} y={-176} width={68} height={8} rx={3} fill="#15121C" />
          <rect x={-22} y={-224} width={44} height={52} rx={4} fill="#1C1824" />
        </g>
      ) : hat === 'bowler' ? (
        <g>
          <ellipse cx={0} cy={-170} rx={34} ry={7} fill="#15121C" />
          <path d="M -22 -170 Q -22 -204 0 -204 Q 22 -204 22 -170 Z" fill="#1C1824" />
        </g>
      ) : hat === 'flat' ? (
        <path d="M -28 -168 Q -4 -190 30 -172 L 34 -166 L -28 -164 Z" fill="#2A2535" />
      ) : (
        <g>
          <path d="M -28 -158 Q -30 -190 0 -190 Q 30 -190 28 -158 Q 14 -170 0 -166 Q -14 -170 -28 -158 Z" fill="#5A3A4A" />
          <circle cx={20} cy={-186} r={7} fill="#C9940A" />
        </g>
      )}
    </g>
  );
};

const HATS: ('top' | 'bowler' | 'flat' | 'bonnet')[] = ['top', 'bowler', 'flat', 'bonnet', 'bowler', 'top', 'flat'];
const COATS = ['#2A2438', '#3A2E3C', '#262B3C', '#42323A', '#2C3A3A', '#34303F'];

/** The queue: people standing along the pavement, closer ones larger, a few with passbooks held up. */
export const Queue: React.FC<{ n: number; t: number; seed?: number; x0?: number; x1?: number; y0?: number; y1?: number; wave?: boolean; k2?: number }> = ({ n, t, seed = 4, x0 = 1050, x1 = 120, y0 = 860, y1 = 960, wave = true, k2 = 1 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const k = n > 1 ? i / (n - 1) : 0;
      const x = x0 + (x1 - x0) * k + (rnd(seed, i) - 0.5) * 30;
      const y = y0 + (y1 - y0) * k;
      const s = (0.62 + 0.5 * k) * k2;
      return <Person key={i} x={x} y={y} s={s} seed={seed + i} t={t} hat={HATS[i % HATS.length]} coat={COATS[(i * 5 + seed) % COATS.length]} wave={wave && rnd(seed + 1, i) > 0.62 ? 0.4 + rnd(seed + 2, i) * 0.6 : 0} />;
    })}
  </g>
);

const GasLamp: React.FC<{ x: number; y: number; t: number; s?: number; on?: number }> = ({ x, y, t, s = 1, on = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-6} y={-330} width={12} height={330} fill="#1A1622" />
    <rect x={-16} y={-14} width={32} height={14} fill="#241E2E" />
    <path d="M -22 -330 L 22 -330 L 16 -388 L -16 -388 Z" fill="#15121C" />
    <path d="M -14 -334 L 14 -334 L 11 -380 L -11 -380 Z" fill="#FFD27A" opacity={0.9 * on} />
    <Glow x={0} y={-356} r={190} kind="warm" o={(0.8 + 0.1 * Math.sin(t / 5)) * on} />
  </g>
);

export const Street: React.FC<{ t: number; id?: string; lit?: number; shutter?: number; sign?: string; queue?: number; calm?: boolean; sunX?: number; red?: number }> = ({
  t, id = 'st', lit = 1, shutter = 0, sign = 'BANK', queue = 0, calm = false, sunX = 520, red = 0,
}) => {
  const { ground, bankX0: x0, bankX1: x1 } = STREET;
  const cols = 7;
  const gap = (x1 - x0 - 60) / (cols - 1);
  const doorX = (x0 + x1) / 2;
  return (
    <g>
      <DuskSky id={`${id}sky`} horizonY={620} red={red} />
      <Sun x={sunX} y={560} r={120} t={t} />
      <Skyline y={ground - 60} seed={7} color="#2A1B45" h={260} />
      <Haze y={ground - 220} h={240} o={0.35} />
      {/* the neighbour on the left: dark, narrow windows, a glowing shop window */}
      <rect x={-200} y={140} width={780} height={ground - 140} fill="#2C2638" />
      <rect x={-200} y={140} width={780} height={14} fill="#3A3248" />
      {Array.from({ length: 4 }).map((_, r) =>
        Array.from({ length: 5 }).map((__, c) => (
          <g key={`${r}-${c}`}>
            <rect x={-130 + c * 130} y={190 + r * 130} width={64} height={88} rx={30} fill="#15111E" />
            {rnd(11, r * 5 + c) > 0.55 ? <rect x={-124 + c * 130} y={198 + r * 130} width={52} height={74} rx={24} fill="#FFD27A" opacity={0.55} /> : null}
          </g>
        )),
      )}
      {/* the bank: stone front, pediment, columns, steps, a door that glows */}
      <rect x={x0 - 40} y={250} width={x1 - x0 + 80} height={ground - 250} fill="#4A4258" />
      <polygon points={`${x0 - 70},250 ${x1 + 70},250 ${doorX},130`} fill="#5A5068" />
      <polygon points={`${x0 + 40},242 ${x1 - 40},242 ${doorX},158`} fill="#3E3650" />
      <rect x={x0 - 70} y={250} width={x1 - x0 + 140} height={26} fill="#6A5F78" />
      <rect x={x0 - 40} y={276} width={x1 - x0 + 80} height={84} fill="#3A3248" />
      <text x={doorX} y={336} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={64} letterSpacing={14} fill="#E9C46A">
        {sign}
      </text>
      <defs>
        <linearGradient id={`${id}col`} x1="0" x2="1" y1="0" y2="0">
          <stop offset="0%" stopColor="#8A7E98" />
          <stop offset="55%" stopColor="#6A5F78" />
          <stop offset="100%" stopColor="#3E3650" />
        </linearGradient>
      </defs>
      {Array.from({ length: cols }).map((_, i) => (
        <g key={i}>
          <rect x={x0 + i * gap - 4} y={364} width={68} height={ground - 364} fill={`url(#${id}col)`} />
          <rect x={x0 + i * gap - 12} y={364} width={84} height={16} fill="#7A6F88" />
          <rect x={x0 + i * gap - 12} y={ground - 22} width={84} height={22} fill="#7A6F88" />
        </g>
      ))}
      {/* the doorway between the middle columns */}
      <rect x={doorX - 100} y={470} width={200} height={ground - 470} fill="#1E1828" />
      <rect x={doorX - 88} y={484} width={176} height={ground - 484} fill="#FFC56A" opacity={0.85 * lit} />
      <Glow x={doorX} y={620} r={330} kind="warm" o={0.9 * lit} />
      <path d={`M ${doorX} 484 L ${doorX} ${ground}`} stroke="#1E1828" strokeWidth={6} />
      {/* the grille comes down over the door */}
      {shutter > 0 ? (
        <g>
          <rect x={doorX - 100} y={470} width={200} height={(ground - 470) * shutter} fill="#14101C" />
          {Array.from({ length: 9 }).map((_, i) => (
            <path key={i} d={`M ${doorX - 92 + i * 23} 470 L ${doorX - 92 + i * 23} ${470 + (ground - 470) * shutter}`} stroke="#4A4258" strokeWidth={4} />
          ))}
        </g>
      ) : null}
      {/* steps */}
      <rect x={x0 - 60} y={ground} width={x1 - x0 + 120} height={26} fill="#6A5F78" />
      <rect x={x0 - 90} y={ground + 26} width={x1 - x0 + 180} height={26} fill="#574D66" />
      {/* the pavement and the cobbles */}
      <rect x={-300} y={ground + 52} width={2600} height={500} fill="#2A2330" />
      {Array.from({ length: 9 }).map((_, i) => (
        <path key={i} d={`M -300 ${ground + 70 + i * i * 6 + i * 18} L 2300 ${ground + 70 + i * i * 6 + i * 18}`} stroke="#1E1824" strokeWidth={2 + i * 0.5} />
      ))}
      {Array.from({ length: 30 }).map((_, i) => (
        <path key={`v${i}`} d={`M ${-200 + i * 90} ${ground + 52} L ${-700 + i * 160} 1200`} stroke="#1E1824" strokeWidth={2.5} />
      ))}
      <rect x={-300} y={ground + 52} width={2600} height={500} fill="url(#g3fadeDown)" opacity={0.5} />
      <GasLamp x={640} y={ground + 40} t={t} s={1} />
      <GasLamp x={1900} y={ground + 70} t={t + 9} s={1.15} />
      {calm ? <Queue n={4} t={t} seed={21} x0={1300} x1={300} y0={880} y1={930} wave={false} k2={1.5} /> : <Queue n={queue} t={t} k2={1.45} y0={880} y1={1000} />}
    </g>
  );
};

/** A tiny helper for shots: how far a sign or shutter has moved by frame t (0 before `from`, 1 after `from + dur`). */
export const prog = (t: number, from: number, dur: number) => clamp((t - from) / dur);
