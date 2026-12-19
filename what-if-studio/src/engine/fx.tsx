import React from 'react';
import { clamp } from './anim';
import { INK } from './props2';
import { simulateDrop } from './physics';
import type { LayerProps } from './episode';

// Overlay effects that run on top of any picture (they join TEXTS in overlays.tsx, so timeline.texts can call them):
//   coins   physics-driven coins or bills dropping and piling up (Matter.js, see physics.ts)
//   dust    slow drifting motes, so a held shot keeps a little life ("nothing fully stops")
//   sparks  a burst from a point (a flash of light, a struck match, a cash register)
// All of it is a pure function of the frame clock t, so it renders the same every time. (tsParticles is a real-time
// engine with its own animation loop, which cannot be stepped frame by frame, so the particles here are our own.)

const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/** Coins or bills dropping into a pile. props: count, x0, x1, floorY, gap (frames between drops), shape, seed. */
export const CoinRain: React.FC<LayerProps> = ({ t, len, count = 36, x0 = 560, x1 = 1360, floorY = 980, gap = 3, shape = 'coin', seed = 7 }) => {
  const frames = simulateDrop({ count, x0, x1, y: -80, gap, floorY, size: shape === 'coin' ? [26, 40] : [22, 30], shape, seed, len: Math.max(len, count * gap + 90) });
  const pcs = frames[Math.min(Math.max(0, Math.round(t)), frames.length - 1)];
  const fade = clamp((len - t) / 10);
  return (
    <g opacity={fade}>
      {pcs.map((p, i) =>
        p.on ? (
          <g key={i} transform={`translate(${p.x} ${p.y}) rotate(${(p.a * 180) / Math.PI})`}>
            {shape === 'coin' ? (
              <>
                <circle r={p.r} fill="#E9B93A" stroke={INK} strokeWidth={4} />
                <circle r={p.r * 0.62} fill="none" stroke="#B8861B" strokeWidth={3} />
                <path d={`M ${-p.r * 0.45} ${-p.r * 0.35} Q 0 ${-p.r * 0.7} ${p.r * 0.45} ${-p.r * 0.35}`} stroke="#FFF2B0" strokeWidth={3} fill="none" strokeLinecap="round" />
              </>
            ) : (
              <>
                <rect x={-p.r * 1.6} y={-p.r * 0.8} width={p.r * 3.2} height={p.r * 1.6} rx={4} fill="#6FB07A" stroke={INK} strokeWidth={4} />
                <circle r={p.r * 0.42} fill="#9ED1A5" stroke={INK} strokeWidth={3} />
              </>
            )}
          </g>
        ) : null,
      )}
    </g>
  );
};

/** Soft motes drifting upward and sideways. props: n, color, seed, size (px). */
export const Dust: React.FC<LayerProps> = ({ t, len, n = 38, color = '#FFE9B8', seed = 3, size = 5 }) => {
  const fade = clamp(t / 12) * clamp((len - t) / 12);
  return (
    <g opacity={fade}>
      {Array.from({ length: n }).map((_, i) => {
        const h = (k: number) => hash(seed * 100 + i * 7 + k);
        const speed = 10 + h(1) * 26; // px a second
        const y = (((h(2) * 1180 - (t / 30) * speed) % 1180) + 1180) % 1180 - 50;
        const x = h(3) * 1920 + Math.sin(t / 30 * (0.4 + h(4)) + h(5) * 6) * (20 + h(6) * 40);
        const tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t / 30 * (1 + h(7) * 2) + h(8) * 6));
        return <circle key={i} cx={x} cy={y} r={size * (0.5 + h(9))} fill={color} opacity={0.15 + 0.5 * tw} />;
      })}
    </g>
  );
};

/** A burst of sparks from a point. props: x, y, n, color, seed, power (px a second). */
export const Sparks: React.FC<LayerProps> = ({ t, len, x = 960, y = 540, n = 28, color = '#FFD36B', seed = 5, power = 900 }) => {
  const s = t / 30;
  return (
    <g>
      {Array.from({ length: n }).map((_, i) => {
        const h = (k: number) => hash(seed * 100 + i * 5 + k);
        const ang = h(1) * Math.PI * 2;
        const v = power * (0.35 + 0.65 * h(2));
        const life = 0.5 + h(3) * 0.7;
        const k = s / life;
        if (k < 0 || k > 1) return null;
        const px = x + Math.cos(ang) * v * s * (1 - 0.45 * k);
        const py = y + Math.sin(ang) * v * s * (1 - 0.45 * k) + 520 * s * s;
        return <circle key={i} cx={px} cy={py} r={3 + h(4) * 5} fill={color} opacity={(1 - k) * clamp((len - t) / 6)} />;
      })}
    </g>
  );
};
