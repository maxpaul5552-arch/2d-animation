import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { AGENTS, BRAND, COLOR, COUNT, FONT } from './theme';
import { arc, enter, exit, inOut, lerp, outSoft, press, prog, sway } from './motion';
import { At, Bg, Camera, Check, Counter, CursorArrow, LogoMark } from './ui';

// Scenes 3 + 4 share one dashboard, so they are one component, local frames 0-864 (scene 3 = 0-480, scene 4 = 480-840,
// 24 frames of exit that overlap the start of scene 5).
//  scene 3: the cursor types the prompt and hits Run; four agent cards come in one by one, each pulses when it starts
//           working, tasks fly in from the pile below; camera zooms into the prompt bar on the click, then eases back.
//  scene 4: checkmarks cascade down the cards, the counter drops 200 -> 0 in ~1 s, camera pulls back to the clear board
//           (held for 1.5 s), "Zero busywork."

export const T = {
  typeStart: 80,
  typeEnd: 150,
  run: 165,
  card: (i: number) => 180 + i * 14,
  work: (i: number) => 180 + i * 14 + 26,
  chip: (i: number) => 195 + i * 8,
  check: (i: number) => 500 + i * 16,
  zeroStart: 560,
  zeroEnd: 620,
  pull: 630,
  end: 840,
};

const CARD = { w: 460, h: 200 };
const POS: [number, number][] = [[-250, -40], [250, -40], [-250, 190], [250, 190]];
const PROMPT: [number, number] = [0, -250];

export const Scene34: React.FC = () => {
  const f = useCurrentFrame();
  const out = exit(f, 840, 24);
  const board = 0.96 + 0.04 * enter(f, 0, 30);

  // camera: zoom into the prompt bar on the click and ease back; then a slow push to the counter and a pull-back to the whole board
  const zIn = inOut(prog(f, 60, 80));
  const zOut = inOut(prog(f, 175, 70));
  const k3 = zIn * (1 - zOut);
  const push = inOut(prog(f, 480, 90));
  const pull = inOut(prog(f, T.pull, 120));
  let cam = { px: PROMPT[0] * k3, py: PROMPT[1] * k3, z: 1 + 0.3 * k3 };
  if (f >= 480) {
    const a = push * (1 - pull);
    cam = { px: 330 * 0.5 * a, py: -410 * 0.5 * a, z: lerp(1, 1.12, a) - 0.1 * pull };
  }
  const idle = 1 + 0.01 * Math.sin((f / 300) * Math.PI * 2);

  // cursor: in -> prompt bar -> Run button (inside the bar)
  const runBtn: [number, number] = [PROMPT[0] + 350, PROMPT[1]];
  const barClick: [number, number] = [PROMPT[0] - 120, PROMPT[1] + 6];
  let cur: [number, number] = arc([320, 120], barClick, inOut(prog(f, 20, 55)));
  if (f >= T.typeEnd - 10) cur = arc(barClick, runBtn, inOut(prog(f, T.typeEnd - 10, 22)), 0.2);
  if (f >= T.run + 10) cur = arc(runBtn, [520, 360], inOut(prog(f, T.run + 10, 80)), 0.2);
  const clickScale = Math.min(press(f, 74), press(f, T.run));

  const typed = BRAND.prompt.slice(0, Math.floor(BRAND.prompt.length * inOut(prog(f, T.typeStart, T.typeEnd - T.typeStart))));
  const caret = Math.floor(f / 24) % 2 === 0;

  const count = f < T.zeroStart ? COUNT : Math.round(COUNT * (1 - outSoft(prog(f, T.zeroStart, T.zeroEnd - T.zeroStart))));
  const glow = f < T.zeroStart ? 0.55 : 0.55 * (count / COUNT);

  return (
    <AbsoluteFill style={{ opacity: out, transform: `scale(${lerp(1, 0.62, 1 - out)})` }}>
      <Bg v={3} shift={-f * 0.12} />
      <Camera px={cam.px + sway(f, 3, 300)} py={cam.py} z={cam.z * idle}>
        <At cx={0} cy={0} s={board}>
          <div style={{ width: 1560, height: 940, borderRadius: 34, background: 'rgba(20,27,51,0.92)', border: `2px solid ${COLOR.line}`, boxShadow: '0 40px 120px rgba(0,0,0,0.55)' }} />
        </At>
        {/* top bar */}
        <At cx={-330} cy={-410} s={board}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}><LogoMark size={52} draw={1} /><span style={{ fontFamily: FONT.head, fontWeight: 700, fontSize: 38, color: COLOR.text }}>{BRAND.name}</span></div>
        </At>
        <At cx={330} cy={-410} s={board * 0.78}><Counter value={count} glow={glow} w={340} zero={count === 0} /></At>
        {/* prompt bar */}
        <At cx={PROMPT[0]} cy={PROMPT[1]} s={board}>
          <div style={{ width: 920, height: 88, borderRadius: 24, background: COLOR.panel2, border: `2px solid ${f > 70 && f < T.run + 8 ? COLOR.accent : COLOR.line}`, display: 'flex', alignItems: 'center', padding: '0 20px 0 30px', boxSizing: 'border-box', gap: 14 }}>
            <span style={{ flex: 1, fontFamily: FONT.ui, fontWeight: 500, fontSize: 32, color: typed ? COLOR.text : COLOR.mute }}>
              {typed || 'Ask an agent…'}
              {f > T.typeStart - 6 && f < T.run && caret ? <span style={{ color: COLOR.accent2 }}>|</span> : null}
            </span>
            <div style={{ transform: `scale(${press(f, T.run)})`, padding: '14px 34px', borderRadius: 16, background: f >= T.run ? COLOR.accent2 : COLOR.accent, fontFamily: FONT.ui, fontWeight: 700, fontSize: 28, color: '#fff' }}>Run</div>
          </div>
        </At>
        {/* flying tasks, from the pile just below the board */}
        {Array.from({ length: 12 }).map((_, i) => {
          const a = i % 4;
          const p = inOut(prog(f, T.chip(i), 46));
          if (p <= 0 || p >= 1) return null;
          const from: [number, number] = [-330 + i * 60, 640];
          const to: [number, number] = [POS[a][0], POS[a][1]];
          const [x, y] = arc(from, to, p, 0.25);
          return <At key={i} cx={x} cy={y} s={lerp(1, 0.5, p)} o={1 - p * p}><div style={{ padding: '8px 18px', borderRadius: 12, background: COLOR.panel2, border: `2px solid ${AGENTS[a].color}`, fontFamily: FONT.ui, fontWeight: 600, fontSize: 22, color: COLOR.text, whiteSpace: 'nowrap' }}>{['Update CRM', 'Export leads', 'Send reminders'][i % 3]}</div></At>;
        })}
        {/* agent cards */}
        {AGENTS.map((a, i) => {
          const e = enter(f, T.card(i), 30);
          const start = T.work(i);
          const pulse = 1 + 0.045 * Math.sin(prog(f, start, 24) * Math.PI);
          const bar = inOut(prog(f, start + 8, 230 - i * 6));
          const done = f >= T.check(i);
          const ck = prog(f, T.check(i), 22);
          return (
            <At key={a.name} cx={POS[i][0]} cy={POS[i][1] + (1 - e) * 60 + sway(f + i * 40, 3, 260)} s={Math.max(0.01, e) * pulse} o={Math.min(1, prog(f, T.card(i), 8))}>
              <div style={{ width: CARD.w, height: CARD.h, borderRadius: 26, background: COLOR.panel2, border: `2px solid ${done ? COLOR.ok : f >= start ? a.color : COLOR.line}`, boxShadow: f >= start && !done ? `0 0 ${24 + 18 * Math.sin(prog(f, start, 24) * Math.PI)}px ${a.color}55` : '0 18px 40px rgba(0,0,0,0.4)', padding: 26, boxSizing: 'border-box' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                  <div style={{ width: 52, height: 52, borderRadius: 16, background: a.color, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT.head, fontWeight: 700, fontSize: 28, color: '#fff' }}>{a.name[0]}</div>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontFamily: FONT.head, fontWeight: 700, fontSize: 34, color: COLOR.text }}>{a.name}</div>
                    <div style={{ fontFamily: FONT.ui, fontWeight: 500, fontSize: 22, color: done ? COLOR.ok : COLOR.mute }}>{done ? `${a.count} tasks done` : f >= start ? `Working on ${a.count} tasks…` : 'Ready'}</div>
                  </div>
                  <div style={{ width: 44, height: 44 }}>{done ? <Check p={ck} /> : null}</div>
                </div>
                <div style={{ marginTop: 28, height: 14, borderRadius: 7, background: 'rgba(255,255,255,0.08)', overflow: 'hidden' }}>
                  <div style={{ width: `${(done ? 1 : bar) * 100}%`, height: '100%', borderRadius: 7, background: done ? COLOR.ok : a.color }} />
                </div>
              </div>
            </At>
          );
        })}
        {/* "Zero busywork." */}
        <At cx={0} cy={395}>
          <div style={{ display: 'flex', gap: 26 }}>
            {['Zero', 'busywork.'].map((w, i) => {
              const at = T.zeroEnd + 4 + i * 10;
              return <span key={w} style={{ display: 'inline-block', fontFamily: FONT.head, fontWeight: 700, fontSize: 96, color: i ? COLOR.ok : COLOR.text, opacity: Math.min(1, prog(f, at, 10)), transform: `translateY(${(1 - enter(f, at, 30)) * 40}px)` }}>{w}</span>;
            })}
          </div>
        </At>
        <At cx={cur[0]} cy={cur[1]} style={{ zIndex: 9 }} o={f < T.run + 90 ? 1 : 0}>
          <div style={{ transform: 'translate(20px, 24px)' }}><CursorArrow s={clickScale} /></div>
        </At>
      </Camera>
    </AbsoluteFill>
  );
};
