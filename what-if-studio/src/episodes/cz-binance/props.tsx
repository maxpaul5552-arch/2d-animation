import React from 'react';
import { rnd, clamp, lerp, easeOut, backOut, FONT, Glow } from '../../engine';
import { INK, Columns, Coin } from '../../engine/props2';

// Props for the Binance episode, on the same flat-shape language as props2: dark outline, one soft shadow side.
type P = { x: number; y: number; s?: number };
const at = ({ x, y, s = 1 }: P) => `translate(${x} ${y}) scale(${s})`;

/** A laptop seen from the front: lid with a screen (children are drawn in screen space, 0,0 = screen centre), stickers optional. */
export const Laptop: React.FC<P & { stickers?: boolean; children?: React.ReactNode; glow?: string }> = ({ x, y, s = 1, stickers = false, children, glow = '#8FD3F4' }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-190} y={-250} width={380} height={250} rx={14} fill="#3A4252" stroke={INK} strokeWidth={5} />
    <rect x={-172} y={-234} width={344} height={218} rx={6} fill="#14203A" stroke={INK} strokeWidth={3} />
    <g transform="translate(0 -125)">{children ?? <rect x={-150} y={-90} width={300} height={180} fill={glow} opacity={0.25} />}</g>
    {stickers ? [[-168, -228, '#E8505B'], [168, -228, '#E9C46A'], [-168, -26, '#4FB36B'], [168, -26, '#8A6AD8']].map(([sx, sy, c], i) => <circle key={i} cx={sx as number} cy={sy as number} r={13} fill={c as string} stroke={INK} strokeWidth={3} />) : null}
    <path d="M -230 0 L 230 0 L 200 30 L -200 30 Z" fill="#59627A" stroke={INK} strokeWidth={5} />
    <rect x={-40} y={4} width={80} height={10} rx={5} fill="#3A4252" />
  </g>
);

/** A row of candlesticks that grows with `t` (a pure function of its seed). */
export const Candles: React.FC<{ x: number; y: number; w: number; h: number; t: number; seed?: number; trend?: number; n?: number }> = ({ x, y, w, h, t, seed = 3, trend = 0.5, n = 16 }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-10} y={-10} width={w + 20} height={h + 20} rx={10} fill="#12182C" stroke={INK} strokeWidth={4} />
    {Array.from({ length: n }).map((_, i) => {
      const k = clamp((t - i * 2) / 8);
      const base = h * (0.75 - trend * (i / n) * 0.55) + (rnd(seed, i) - 0.5) * h * 0.22;
      const up = rnd(seed + 1, i) > 0.4;
      const bh = (12 + rnd(seed + 2, i) * 40) * k;
      return (
        <g key={i} transform={`translate(${12 + (i * (w - 24)) / n} 0)`}>
          <path d={`M ${w / n / 2 - 8} ${base - bh - 14} L ${w / n / 2 - 8} ${base + 14}`} stroke="#8A94A8" strokeWidth={3} />
          <rect x={0} y={base - bh} width={w / n - 14} height={Math.max(2, bh)} fill={up ? '#4FB36B' : '#E8505B'} stroke={INK} strokeWidth={2.5} />
        </g>
      );
    })}
  </g>
);

/** A city skyline strip, lit windows, deterministic. */
export const Skyline: React.FC<{ x: number; y: number; w: number; seed?: number; lit?: number; h?: number }> = ({ x, y, w, seed = 1, lit = 0.45, h = 420 }) => (
  <g transform={`translate(${x} ${y})`}>
    {Array.from({ length: Math.ceil(w / 90) }).map((_, i) => {
      const bw = 70 + rnd(seed, i) * 60;
      const bh = 120 + rnd(seed + 3, i) * h;
      const bx = i * 90;
      return (
        <g key={i}>
          <rect x={bx} y={-bh} width={bw} height={bh} fill="#2A2644" stroke={INK} strokeWidth={4} />
          {Array.from({ length: Math.floor(bh / 46) }).map((__, r) =>
            [0, 1].map((c) => <rect key={`${r}${c}`} x={bx + 14 + c * 30} y={-bh + 14 + r * 46} width={18} height={26} fill={rnd(seed + 7, i * 40 + r * 2 + c) < lit ? '#FFD27A' : '#14101C'} />),
          )}
        </g>
      );
    })}
  </g>
);

/** Distant hills with a snow cap (Vancouver, mountains). */
export const Mountains: React.FC<{ x: number; y: number; w: number }> = ({ x, y, w }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d={`M 0 0 L ${w * 0.14} -230 L ${w * 0.3} -90 L ${w * 0.5} -300 L ${w * 0.72} -110 L ${w * 0.86} -210 L ${w} 0 Z`} fill="#4C5A7A" stroke={INK} strokeWidth={4} />
    <path d={`M ${w * 0.14} -230 L ${w * 0.1} -190 L ${w * 0.15} -200 L ${w * 0.19} -180 Z M ${w * 0.5} -300 L ${w * 0.44} -240 L ${w * 0.5} -252 L ${w * 0.56} -236 Z`} fill="#F4F0F8" stroke={INK} strokeWidth={3} />
  </g>
);

/** A courthouse: columns, a pediment and the word COURT. */
export const Courthouse: React.FC<{ id: string; x: number; y: number; w?: number; h?: number; lit?: number; sign?: string }> = ({ id, x, y, w = 900, h = 620, lit = 0, sign = 'COURT' }) => <Columns id={id} x={x} y={y} w={w} h={h} n={6} sign={sign} lit={lit} />;

/** The White House, loosely: a long white block with columns and a flag. */
export const WhiteHouse: React.FC<{ id: string; x: number; y: number; w?: number }> = ({ id, x, y, w = 1000 }) => (
  <g>
    <rect x={x - w / 2} y={y - 220} width={w} height={220} fill="#EDE8F4" stroke={INK} strokeWidth={5} />
    {Array.from({ length: 9 }).map((_, i) => <rect key={i} x={x - w / 2 + 40 + i * ((w - 120) / 8)} y={y - 190} width={36} height={150} fill="#B8AEC8" stroke={INK} strokeWidth={3} />)}
    <rect x={x - w / 2 - 14} y={y - 236} width={w + 28} height={26} fill="#C9C0D8" stroke={INK} strokeWidth={5} />
    <Columns id={id} x={x} y={y - 12} w={560} h={520} n={5} />
  </g>
);

/** A prison gate with bars; `open` 0 (shut) to 1 (swung open). */
export const PrisonGate: React.FC<P & { open?: number }> = ({ x, y, s = 1, open = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-300} y={-420} width={600} height={420} fill="#4A4658" stroke={INK} strokeWidth={5} />
    <rect x={-210} y={-360} width={420} height={360} fill="#1A1626" stroke={INK} strokeWidth={5} />
    {[-1, 1].map((d) => (
      <g key={d} transform={`translate(${d * 210} 0) scale(${1 - open * 0.85} 1) translate(${-d * 210} 0)`}>
        <rect x={d > 0 ? 0 : -210} y={-350} width={210} height={350} fill="none" stroke={INK} strokeWidth={5} />
        {Array.from({ length: 6 }).map((_, i) => <rect key={i} x={(d > 0 ? 0 : -210) + 12 + i * 33} y={-350} width={10} height={350} fill="#8A94A8" stroke={INK} strokeWidth={2.5} />)}
      </g>
    ))}
    <path d="M -300 -420 L 300 -420" stroke={INK} strokeWidth={5} />
  </g>
);

/** A paper sign taped up (lines split on |). */
export const PaperSign: React.FC<P & { text: string; rot?: number; color?: string }> = ({ x, y, s = 1, text, rot = 0, color = INK }) => {
  const lines = text.split('|');
  return (
    <g transform={`${at({ x, y, s })} rotate(${rot})`}>
      <rect x={-130} y={-34 - (lines.length - 1) * 24} width={260} height={68 + (lines.length - 1) * 48} fill="#F4EEE0" stroke={INK} strokeWidth={4} />
      <rect x={-30} y={-48 - (lines.length - 1) * 24} width={60} height={22} fill="#D8CDB0" opacity={0.8} />
      {lines.map((l, i) => (
        <text key={i} y={8 + (i - (lines.length - 1) / 2) * 48} textAnchor="middle" fontFamily={FONT.hand} fontSize={38} fill={color}>
          {l}
        </text>
      ))}
    </g>
  );
};

/** A speech bubble with one line of big text; the tail points down. */
export const Bubble: React.FC<{ x: number; y: number; t: number; text: string; size?: number; from?: number }> = ({ x, y, t, text, size = 90, from = 0 }) => {
  const k = backOut(clamp((t - from) / 8));
  const w = text.length * size * 0.58 + 70;
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`}>
      <path d={`M -20 ${size * 0.7} L -6 ${size * 1.3} L 26 ${size * 0.7} Z`} fill="#fff" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <rect x={-w / 2} y={-size * 0.8} width={w} height={size * 1.6} rx={40} fill="#fff" stroke={INK} strokeWidth={5} />
      <rect x={-12} y={size * 0.62} width={34} height={14} fill="#fff" />
      <text y={size * 0.3} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={size} fill={INK}>
        {text}
      </text>
    </g>
  );
};

export const Padlock: React.FC<P & { label?: string; open?: number }> = ({ x, y, s = 1, label, open = 0 }) => (
  <g transform={at({ x, y, s })}>
    <path d={`M -50 -110 Q -50 -190 0 -190 Q 50 -190 50 -110 L 50 ${-110 + open * -30}`} fill="none" stroke="#8A94A8" strokeWidth={22} strokeLinecap="round" />
    <path d={`M -50 -110 Q -50 -190 0 -190 Q 50 -190 50 -110 L 50 ${-110 + open * -30}`} fill="none" stroke={INK} strokeWidth={4} opacity={0.5} />
    <rect x={-90} y={-120} width={180} height={140} rx={20} fill="#E9C46A" stroke={INK} strokeWidth={5} />
    <circle cy={-60} r={16} fill={INK} />
    <rect x={-6} y={-60} width={12} height={40} rx={4} fill={INK} />
    {label ? (
      <text y={86} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={44} letterSpacing={4} fill="#FFE27A" stroke={INK} strokeWidth={8} paintOrder="stroke">
        {label}
      </text>
    ) : null}
  </g>
);

/** A sticky note. */
export const Sticky: React.FC<P & { text: string; rot?: number }> = ({ x, y, s = 1, text, rot = -4 }) => {
  const lines = text.split('|');
  return (
    <g transform={`${at({ x, y, s })} rotate(${rot})`}>
      <rect x={-150} y={-120} width={300} height={240} fill="#FFE27A" stroke={INK} strokeWidth={4} />
      <path d="M 100 120 L 150 120 L 150 70 Z" fill="#E8C24A" />
      {lines.map((l, i) => (
        <text key={i} y={-30 + i * 56} textAnchor="middle" fontFamily={FONT.hand} fontSize={50} fill={INK}>
          {l}
        </text>
      ))}
    </g>
  );
};

export const Magnifier: React.FC<P & { rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`${at({ x, y, s })} rotate(${rot})`}>
    <path d="M 40 40 L 150 150" stroke="#5A3A20" strokeWidth={30} strokeLinecap="round" />
    <path d="M 40 40 L 150 150" stroke={INK} strokeWidth={6} strokeLinecap="round" opacity={0.5} />
    <circle r={70} fill="#BFE3F2" opacity={0.35} stroke="#8A94A8" strokeWidth={18} />
    <circle r={70} fill="none" stroke={INK} strokeWidth={4} />
  </g>
);

/** A cash register with a drawer that slides open and coins that pop out. */
export const Register: React.FC<P & { open?: number; t?: number }> = ({ x, y, s = 1, open = 0, t = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-150} y={-120} width={300} height={120} rx={10} fill="#8A5A30" stroke={INK} strokeWidth={5} />
    <rect x={-120} y={-230} width={240} height={110} rx={8} fill="#3A4252" stroke={INK} strokeWidth={5} />
    <rect x={-96} y={-212} width={192} height={52} fill="#BDF2C8" stroke={INK} strokeWidth={3} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={-100 + i * 50} y={-146} width={40} height={20} rx={4} fill="#C9C0D8" stroke={INK} strokeWidth={2.5} />)}
    <rect x={-130 + open * 20} y={-40 + open * 16} width={260 - open * 40} height={40} fill="#6A4A2A" stroke={INK} strokeWidth={4} />
    {open > 0.3 ? [0, 1, 2, 3, 4].map((i) => <Coin key={i} x={-90 + i * 45} y={-60 - ((t * 3 + i * 17) % 70) - open * 20} r={20} rot={i * 30} />) : null}
  </g>
);

/** A coin-shaped token with a B on it (not any real logo: just a letter). */
export const Token: React.FC<{ x: number; y: number; r?: number; letter?: string; c?: string }> = ({ x, y, r = 44, letter = 'B', c = '#F2B93B' }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill={c} stroke={INK} strokeWidth={5} />
    <circle r={r * 0.7} fill="none" stroke={INK} strokeWidth={3} opacity={0.5} />
    <text y={r * 0.32} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={r * 1.0} fill={INK}>
      {letter}
    </text>
  </g>
);

/** A chalkboard on legs. */
export const Chalkboard: React.FC<P & { children?: React.ReactNode }> = ({ x, y, s = 1, children }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-300} y={-420} width={600} height={360} rx={10} fill="#2C3E34" stroke="#8A6A40" strokeWidth={16} />
    <g transform="translate(0 -240)">{children}</g>
    <rect x={-260} y={-60} width={20} height={150} fill="#6A4A2A" stroke={INK} strokeWidth={4} />
    <rect x={240} y={-60} width={20} height={150} fill="#6A4A2A" stroke={INK} strokeWidth={4} />
  </g>
);

/** A seesaw balanced at `tilt` degrees with a label on each end. */
export const Seesaw: React.FC<P & { tilt?: number; left: string; right: string }> = ({ x, y, s = 1, tilt = 0, left, right }) => (
  <g transform={at({ x, y, s })}>
    <path d="M -60 0 L 0 -150 L 60 0 Z" fill="#6A5F78" stroke={INK} strokeWidth={5} />
    <g transform={`translate(0 -150) rotate(${tilt})`}>
      <rect x={-440} y={-14} width={880} height={28} rx={10} fill="#C9940A" stroke={INK} strokeWidth={5} />
      <g transform="translate(-340 -70)">
        <rect x={-130} y={-46} width={260} height={84} rx={12} fill="#F4EEE0" stroke={INK} strokeWidth={4} />
        <text y={14} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill="#B03A3A">{left}</text>
      </g>
      <g transform="translate(340 -70)">
        <rect x={-150} y={-46} width={300} height={84} rx={12} fill="#F4EEE0" stroke={INK} strokeWidth={4} />
        <text y={14} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill="#2F6E69">{right}</text>
      </g>
    </g>
  </g>
);

/** A glass vault with N pipes leaving it; coins stream out along them as t runs. */
export const PipesVault: React.FC<{ x: number; y: number; t: number; n?: number }> = ({ x, y, t, n = 10 }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-220} y={-300} width={440} height={300} rx={14} fill="#BFE3F2" opacity={0.3} stroke={INK} strokeWidth={5} />
    <rect x={-220} y={-300} width={440} height={300} rx={14} fill="none" stroke={INK} strokeWidth={5} />
    {Array.from({ length: n }).map((_, i) => {
      const ang = -50 + (i * 100) / (n - 1);
      const k = (t / 24 + rnd(4, i)) % 1;
      return (
        <g key={i} transform={`translate(${i % 2 ? 220 : -220} ${-240 + (i % 5) * 50})`}>
          <path d={`M 0 0 L ${(i % 2 ? 1 : -1) * 260} ${ang}`} stroke="#6A7488" strokeWidth={14} strokeLinecap="round" />
          <Coin x={(i % 2 ? 1 : -1) * 260 * k} y={ang * k} r={16} />
        </g>
      );
    })}
    {[0, 1, 2, 3].map((i) => <Coin key={i} x={-120 + i * 80} y={-40 - (i % 2) * 24} r={30} />)}
  </g>
);

/** A ring of keys on a hook. */
export const Keyring: React.FC<P & { taken?: number }> = ({ x, y, s = 1, taken = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-60} y={-60} width={120} height={20} rx={6} fill="#6A4A2A" stroke={INK} strokeWidth={4} />
    <circle cy={-10 + taken * 160} cx={taken * 90} r={22} fill="none" stroke="#8A94A8" strokeWidth={8} />
    {[0, 1, 2].map((i) => (
      <g key={i} transform={`translate(${taken * 90 + (i - 1) * 24} ${20 + taken * 160}) rotate(${(i - 1) * 14})`}>
        <rect x={-6} y={0} width={12} height={70} fill="#E9C46A" stroke={INK} strokeWidth={3} />
        <rect x={-6} y={50} width={24} height={10} fill="#E9C46A" stroke={INK} strokeWidth={3} />
      </g>
    ))}
  </g>
);

/** A doorway that can light up (a way into the vault). */
export const DoorLit: React.FC<P & { lit?: number }> = ({ x, y, s = 1, lit = 0 }) => (
  <g transform={at({ x, y, s })}>
    <rect x={-70} y={-220} width={140} height={220} rx={8} fill={lit > 0.5 ? '#FFC56A' : '#2A2236'} stroke={INK} strokeWidth={5} />
    {lit > 0.5 ? <Glow x={0} y={-110} r={180} kind="warm" o={0.8} /> : null}
    <circle cx={46} cy={-100} r={8} fill="#E9C46A" />
  </g>
);

/** A shopping mall front with a sign and lit windows. */
export const Mall: React.FC<{ x: number; y: number; w?: number }> = ({ x, y, w = 1100 }) => (
  <g>
    <rect x={x - w / 2} y={y - 380} width={w} height={380} fill="#6A5F8A" stroke={INK} strokeWidth={6} />
    <rect x={x - w / 2 - 20} y={y - 410} width={w + 40} height={36} fill="#4A4068" stroke={INK} strokeWidth={6} />
    <rect x={x - 220} y={y - 360} width={440} height={80} rx={12} fill="#E9C46A" stroke={INK} strokeWidth={5} />
    <text x={x} y={y - 300} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={60} letterSpacing={14} fill={INK}>MALL</text>
    {Array.from({ length: 6 }).map((_, i) => <rect key={i} x={x - w / 2 + 50 + i * ((w - 140) / 5)} y={y - 240} width={120} height={150} fill="#FFD27A" stroke={INK} strokeWidth={4} opacity={0.9} />)}
    <rect x={x - 90} y={y - 130} width={180} height={130} fill="#2A2236" stroke={INK} strokeWidth={5} />
  </g>
);

/** A little growing bar chart: one bar `big` races past the rest. */
export const RaceBars: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-20} y={-420} width={900} height={440} rx={14} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
    {[0.42, 0.3, 0.5, 0.36, 0.26].map((v, i) => (
      <g key={i}>
        <rect x={50 + i * 120} y={-30 - 300 * v * easeOut(clamp((t - i * 3) / 14))} width={80} height={300 * v * easeOut(clamp((t - i * 3) / 14))} fill="#9AA4B6" stroke={INK} strokeWidth={4} />
      </g>
    ))}
    <rect x={680} y={-30 - 360 * lerp(0.1, 1, easeOut(clamp((t - 10) / 26)))} width={110} height={360 * lerp(0.1, 1, easeOut(clamp((t - 10) / 26)))} fill="#F2B93B" stroke={INK} strokeWidth={5} />
  </g>
);

/** A pair of big eyes that look toward `look` (-1 left .. 1 right). */
export const Eyes: React.FC<P & { look?: number }> = ({ x, y, s = 1, look = 0 }) => (
  <g transform={at({ x, y, s })}>
    {[-90, 90].map((ex) => (
      <g key={ex}>
        <ellipse cx={ex} cy={0} rx={70} ry={56} fill="#fff" stroke={INK} strokeWidth={6} />
        <circle cx={ex + look * 36} cy={4} r={26} fill={INK} />
        <circle cx={ex + look * 36 + 8} cy={-6} r={8} fill="#fff" />
      </g>
    ))}
    <path d="M -170 -70 Q -90 -110 -20 -76 M 20 -76 Q 90 -110 170 -70" stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" />
  </g>
);

/** A hand-drawn arrow, for stairs and links. */
export const StringLink: React.FC<{ x0: number; y0: number; x1: number; y1: number }> = ({ x0, y0, x1, y1 }) => (
  <path d={`M ${x0} ${y0} Q ${(x0 + x1) / 2} ${Math.max(y0, y1) + 120} ${x1} ${y1}`} stroke="#E8505B" strokeWidth={6} fill="none" strokeDasharray="14 10" strokeLinecap="round" />
);

/** A pill label that is as wide as its text (the engine's Tag has a fixed width). */
export const Tag: React.FC<{ x: number; y: number; t: number; text: string; w?: number }> = ({ x, y, t, text }) => {
  if (t < 0) return null;
  const s = backOut(clamp(t / 6));
  const w = text.length * 27 + 80;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-w / 2} y={-40} width={w} height={80} rx={40} fill="#14101C" opacity={0.78} />
      <rect x={-w / 2} y={-40} width={w} height={80} rx={40} fill="none" stroke="#F6EFE3" strokeWidth={3} opacity={0.85} />
      <text y={16} textAnchor="middle" fontFamily={FONT.ui} fontWeight={600} fontSize={44} letterSpacing={1} fill="#F6EFE3">
        {text}
      </text>
    </g>
  );
};
