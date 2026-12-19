import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { COLOR, COUNT, FONT, TASKS } from './theme';
import { enter, exit, inOut, lerp, outSoft, prog, sway } from './motion';
import { At, Bg, Camera, Counter, TaskCard } from './ui';

// Scene 1 · Pile-up (hook), local frames 0-240.
// Cards drop with overshoot, staggered 9 f apart; the counter climbs over ~1 s with a growing red glow;
// the headline lands word by word; slow push-in 100% -> 106%.

export const CARD_START = (i: number) => 8 + i * 9; // first frame of card i's drop (shared with the sound plan)
const heap = (i: number): [number, number, number] => {
  const col = i % 3;
  const row = Math.floor(i / 3);
  return [(col - 1) * 410 + Math.sin(i * 2.3) * 28, 372 - row * 64 + Math.cos(i * 1.7) * 6, Math.sin(i * 1.9) * 5];
};
const HEAD = ['200 tasks.', 'Before lunch.'];

export const Scene1: React.FC = () => {
  const f = useCurrentFrame();
  const out = exit(f, 214, 26);
  const count = Math.round(COUNT * outSoft(prog(f, 30, 66)));
  const z = 1 + 0.06 * inOut(prog(f, 0, 240));
  return (
    <AbsoluteFill>
      <Bg v={1} shift={-f * 0.2} />
      <Camera z={z}>
        <AbsoluteFill style={{ opacity: out, transform: `translateY(${(1 - out) * 60}px)` }}>
          {TASKS.map((t, i) => {
            const [x, y, r] = heap(i);
            const k = enter(f, CARD_START(i), 34);
            const y0 = y - 560;
            return <At key={t} cx={x} cy={lerp(y0, y, k) + sway(f + i * 20, 3)} r={r} o={Math.min(1, prog(f, CARD_START(i), 6) * 1.5)}><TaskCard label={t} /></At>;
          })}
          <At cx={330} cy={-400} s={enter(f, 24, 30)} o={Math.min(1, prog(f, 24, 8))}>
            <Counter value={count} glow={count / COUNT} />
          </At>
          {HEAD.map((line, li) => (
            <At key={line} cx={0} cy={-190 + li * 150}>
              <div style={{ display: 'flex', gap: 30 }}>
                {line.split(' ').map((w, wi) => {
                  const idx = li === 0 ? wi : 2 + wi;
                  const k = enter(f, 110 + idx * 10, 30);
                  return <span key={wi} style={{ display: 'inline-block', fontFamily: FONT.head, fontWeight: 700, fontSize: 132, color: li === 1 && wi === 1 ? COLOR.accent2 : COLOR.text, opacity: Math.min(1, prog(f, 110 + idx * 10, 10)), transform: `translateY(${(1 - k) * 50}px)` }}>{w}</span>;
                })}
              </div>
            </At>
          ))}
        </AbsoluteFill>
      </Camera>
    </AbsoluteFill>
  );
};
