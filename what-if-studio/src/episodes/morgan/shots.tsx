import React from 'react';
import {
  Hero, Look, LOOKS, poseAt, faceAt, kf, clamp, lerp, easeOut, easeIn, backOut, joints, toWorld, camT, Foreground, TitleCard, Tag, FloatLabel, Sparkle,
  Study, STUDY, Desk, stand, walkPose, LEG_LEN, Glow, Dust, Tabletop, Schematic, SCH, DrawOn, Arrow, SchLabel, CountUp, rnd, ShotProps, FONT,
} from '../../engine';
import { Street, Queue, Person, STREET } from '../../engine/sets/street';

// "The banker who was the Fed": Panic of 1907, in the style of a long-form finance explainer, with our own cast.
// J.P. Morgan is a caricature built on the suit rig (white moustache, round nose); the bankers are suit-rig variants.
const MORGAN: Look = { ...LOOKS.suit, skin: '#E0BFA8', skinShade: '#C9A58C', hand: '#E0BFA8', hair: '#F1EEE6', accent: '#8A1E2E', extra: 'tycoon' };
const BANKER_A: Look = { ...LOOKS.suit, skin: '#CDB394', skinShade: '#B69A7C', hand: '#CDB394', hair: '#4A3426', jacket: '#3A3A4E', jacketShade: '#2E2E40', accent: '#2F6E69' };
const BANKER_B: Look = { ...LOOKS.suit, skin: '#8F6A50', skinShade: '#785640', hand: '#8F6A50', hair: '#1A1416', jacket: '#4A3A3A', jacketShade: '#382C2C', accent: '#C9940A' };
const BANKER_C: Look = { ...LOOKS.suit, skin: '#E6CDB4', skinShade: '#CFB69C', hand: '#E6CDB4', hair: '#8E8A84', jacket: '#33423C', jacketShade: '#27332E', accent: '#A8323E' };
const BANKERS = [BANKER_A, BANKER_B, BANKER_C, BANKER_A];

const key = (x: number, y: number, rot = 0, s = 1) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <circle cx={0} cy={0} r={15} fill="none" stroke="#E9C46A" strokeWidth={8} />
    <rect x={14} y={-4} width={64} height={8} fill="#E9C46A" />
    <rect x={58} y={4} width={8} height={14} fill="#E9C46A" />
    <rect x={70} y={4} width={8} height={10} fill="#E9C46A" />
  </g>
);

// ---------- S1: Wall Street at dusk: the queue, and the premise over it ----------
export const S1: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={camT(kf(t, [[0, 960], [len, 930]]), 540, kf(t, [[0, 1.0], [len, 1.08]]))}>
    <Street t={t} id="s1" queue={16} />
    <TitleCard t={t} lines={['NEW YORK, 1907', 'THE BANKER WHO WAS THE FED']} accent="FED" accentT={46} y={150} size={88} />
  </g>
);

// ---------- S2: the bank door: a grille coming down, a hand-lettered sign, passbooks waved ----------
export const S2: React.FC<ShotProps> = ({ t, len }) => {
  const dropped = kf(t, [[0, 0.05], [30, 0.62]], easeIn);
  const sign = backOut(clamp((t - 8) / 8));
  const dx = (STREET.bankX0 + STREET.bankX1) / 2;
  return (
    <g transform={camT(kf(t, [[0, 1330], [len, 1290]]), 650, kf(t, [[0, 1.3], [len, 1.42]]))}>
      <Street t={t + 40} id="s2" queue={0} shutter={dropped} />
      <Queue n={9} t={t} seed={9} x0={dx + 60} x1={dx - 700} y0={870} y1={940} k2={1.3} />
      <g transform={`translate(${dx} 560) scale(${sign})`}>
        <rect x={-120} y={-34} width={240} height={68} rx={4} fill="#E8DFC8" transform="rotate(-4)" />
        <text y={14} textAnchor="middle" fontFamily={FONT.hand} fontSize={50} fill="#8A1E2E" transform="rotate(-4)">
          NO CASH
        </text>
      </g>
      <Foreground blur={10}>
        <path d="M 60 1160 L 60 800 Q 70 700 180 700 L 460 700 Q 560 700 570 800 L 590 1160 Z" fill="#100C17" />
      </Foreground>
    </g>
  );
};

// ---------- S3: Morgan, calm, playing solitaire while the city panics ----------
export const S3: React.FC<ShotProps> = ({ t, len }) => {
  const pose = poseAt(t, [
    { f: 0, p: { x: 960, y: 712, yaw: 0.35, look: 0.5, headTilt: 0, armR: { a: 22, b: 24 }, armL: { a: 14, b: 10 } } },
    { f: 10, p: { armR: { a: 56, b: 8 } }, ease: easeOut },
    { f: 18, p: { armR: { a: 26, b: 22 } } },
    { f: 34, p: { armR: { a: 56, b: 8 } }, ease: easeOut },
  ]);
  const card = (x: number, y: number, c: string, rot = 0) => (
    <rect x={x} y={y} width={34} height={48} rx={4} fill={c} stroke="#2A2430" strokeWidth={2} transform={`rotate(${rot} ${x + 17} ${y + 24})`} />
  );
  return (
    <g transform={camT(kf(t, [[0, 990], [len, 975]]), 560, kf(t, [[0, 1.7], [len, 1.85]]))}>
      <Study t={t + 60} id="s3" />
      <Hero look={MORGAN} pose={{ ...pose, headTilt: 3 * Math.sin(t / 11), look: 0.5 + 0.4 * Math.sin(t / 17), ...faceAt(t, [[0, 'neutral'], [20, 'smug']]) }} rimId="rimR" shadow={0} />
      <Desk x0={520} x1={1360} y={700} laptop={false} />
      {[0, 1, 2, 3].map((i) => card(840 + i * 40, 664, i % 2 ? '#7A2A38' : '#E8DFC8', (i - 1.5) * 3))}
      {card(kf(t, [[8, 1030], [18, 996]]), kf(t, [[8, 650], [18, 664]]), '#E8DFC8', -6)}
      <Tag x={760} y={420} t={t - 8} text="J.P. MORGAN" w={460} />
      <Dust t={t} seed={3} x0={700} y0={380} w={500} h={300} n={20} o={0.5} />
    </g>
  );
};

// ---------- S4: two banks side by side: one saved, one left to fall ----------
const MiniBank: React.FC<{ x: number; lit: boolean; t: number }> = ({ x, lit, t }) => (
  <g transform={`translate(${x} 0)`}>
    <polygon points="-250,300 250,300 0,170" fill={lit ? '#6A5F78' : '#2E2838'} />
    <rect x={-250} y={300} width={500} height={30} fill={lit ? '#7A6F88' : '#352E40'} />
    {[-200, -120, -40, 40, 120, 200].map((cx) => (
      <rect key={cx} x={cx - 20} y={330} width={40} height={330} fill={lit ? '#8A7E98' : '#2A2434'} />
    ))}
    <rect x={-250} y={660} width={500} height={34} fill={lit ? '#7A6F88' : '#352E40'} />
    <rect x={-70} y={440} width={140} height={220} fill={lit ? '#FFC56A' : '#120E18'} opacity={lit ? 0.9 : 1} />
    {lit ? <Glow x={0} y={560} r={300} kind="warm" o={0.8 + 0.1 * Math.sin(t / 5)} /> : null}
    {!lit ? <rect x={-70} y={440} width={140} height={220 * kf(t, [[14, 0], [24, 1]], easeIn)} fill="#14101C" stroke="#4A4258" strokeWidth={4} /> : null}
  </g>
);
export const S4: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={camT(960, 520, kf(t, [[0, 1.0], [len, 1.06]]))}>
    <rect x={-400} y={-400} width={2720} height={1900} fill="#16111F" />
    <rect x={-400} y={700} width={2720} height={800} fill="#241E2E" />
    <MiniBank x={560} lit t={t} />
    <MiniBank x={1360} lit={false} t={t} />
    <Tag x={560} y={800} t={t - 6} text="SAVED" mark="check" markT={10} w={300} />
    <Tag x={1360} y={800} t={t - 18} text="FALLS" mark="x" markT={10} w={300} />
    <Dust t={t} seed={5} x0={300} y0={300} w={1300} h={500} n={26} o={0.35} />
  </g>
);

// ---------- S5: the library: bankers file in, Morgan waiting at the back ----------
export const S5: React.FC<ShotProps> = ({ t, len }) => {
  const mp = poseAt(t, [{ f: 0, p: { x: 960, y: 712, yaw: -0.2, look: -0.4, armR: { a: 20, b: 20 }, armL: { a: 14, b: 10 } } }]);
  const spots: [number, number][] = [[0.2, 0.55], [0.34, 0.7], [0.74, 0.62], [0.86, 0.5]];
  return (
    <g transform={camT(980, 560, kf(t, [[0, 0.95], [len, 1.05]]))}>
      <Study t={t + 120} id="s5" veil={0.3} />
      <Hero look={MORGAN} pose={{ ...mp, ...faceAt(t, [[0, 'smug']]) }} rimId="rimR" shadow={0} />
      <Desk x0={560} x1={1360} y={700} laptop={false} />
      {spots.map(([u, w], i) => {
        const s = stand(STUDY, u, w, 0.62);
        const dir = u < 0.5 ? 1 : -1; // walking in from the left means facing right
        const t0 = i * 8;
        const walk = clamp((t - t0) / 34);
        const x = s.x - dir * 300 * (1 - easeOut(walk));
        const ground = s.y + LEG_LEN * s.scale;
        const standing = poseAt(t, [{ f: 0, p: { x: s.x, y: s.y, scale: s.scale, yaw: dir * 0.5, look: dir * 0.6, tilt: Math.sin(t / 13 + i) * 1.5, armR: { a: 12, b: -6 }, armL: { a: 12, b: -6 } } }]);
        const p = walk < 1 ? { ...walkPose(x, t * 0.6 + i, ground, s.scale, {}, dir as 1 | -1), x } : standing;
        return <Hero key={i} look={BANKERS[i]} pose={{ ...p, ...faceAt(t, [[0, 'neutral'], [t0 + 34, i % 2 ? 'worried' : 'neutral']]) }} rimId={u < 0.5 ? 'rimR' : 'rimL'} shadow={0.6} />;
      })}
    </g>
  );
};

// ---------- S6: macro: the key turns, the bolt slides across ----------
export const S6: React.FC<ShotProps> = ({ t, len }) => {
  const jolt = t > 23 && t < 30 ? Math.sin(t * 2.9) * 6 * (1 - (t - 23) / 7) : 0;
  const insert = kf(t, [[0, 190], [10, 0]], easeOut);
  const turn = kf(t, [[12, 0], [20, 90]], easeOut);
  const bolt = kf(t, [[16, 0], [23, 150]], easeIn);
  return (
    <g transform={`translate(960 ${540 + jolt}) scale(${kf(t, [[0, 1], [len, 1.12]])}) translate(-960 -540)`}>
      <rect x={-200} y={-200} width={2320} height={1480} fill="#2C1E1C" />
      {Array.from({ length: 24 }).map((_, i) => (
        <path key={i} d={`M ${-200 + i * 110} -200 Q ${-160 + i * 110 + Math.sin(i) * 30} 540 ${-200 + i * 110} 1280`} stroke="#241816" strokeWidth={4 + (i % 3)} fill="none" />
      ))}
      <rect x={640} y={190} width={640} height={700} rx={26} fill="#3A2826" stroke="#1E1412" strokeWidth={8} />
      {/* the brass lock plate */}
      <rect x={760} y={330} width={400} height={420} rx={40} fill="#B98B3A" stroke="#6E4E16" strokeWidth={8} />
      <rect x={780} y={350} width={360} height={380} rx={30} fill="#D7AA58" opacity={0.55} />
      <circle cx={960} cy={500} r={46} fill="#2A1C10" />
      <rect x={942} y={500} width={36} height={80} rx={14} fill="#2A1C10" />
      {/* the bolt in the door edge */}
      <rect x={1160} y={470} width={60 + bolt} height={60} rx={10} fill="#C9B890" stroke="#6E6040" strokeWidth={5} transform={`translate(${-(60 + bolt) + 120 + 0} 0)`} />
      {/* the key seen end-on: a bow turning in the lock, the shank sliding in from the left, a hand pinching the bow */}
      <g transform={`translate(${960 + insert * -1.4} 500) rotate(${turn})`}>
        <rect x={-72} y={-8} width={72} height={16} fill="#E9C46A" stroke="#8A6A1E" strokeWidth={3} />
        <rect x={-30} y={8} width={10} height={16} fill="#E9C46A" />
        <rect x={-14} y={8} width={8} height={11} fill="#E9C46A" />
        <circle cx={-118} cy={0} r={38} fill="none" stroke="#E9C46A" strokeWidth={14} />
        <circle cx={-118} cy={0} r={38} fill="none" stroke="#8A6A1E" strokeWidth={2} opacity={0.6} />
      </g>
      {(() => {
        const a = (turn * Math.PI) / 180;
        const bx = 960 + insert * -1.4 + Math.cos(a) * -118;
        const by = 500 + Math.sin(a) * -118;
        return (
          <g>
            <path d={`M ${bx - 330} ${by - 230} L ${bx - 20} ${by - 18}`} stroke="#262A36" strokeWidth={104} strokeLinecap="round" />
            <path d={`M ${bx - 330} ${by - 230} L ${bx - 20} ${by - 18}`} stroke="#3A4052" strokeWidth={12} strokeLinecap="round" transform="translate(-30 -30)" opacity={0.5} />
            <ellipse cx={bx - 4} cy={by - 6} rx={50} ry={40} fill="#E0BFA8" stroke="#1D2033" strokeWidth={5} transform={`rotate(${turn * 0.3} ${bx} ${by})`} />
            <ellipse cx={bx + 22} cy={by + 4} rx={16} ry={10} fill="#D2AE96" stroke="#1D2033" strokeWidth={3} />
          </g>
        );
      })()}
      {t > 22 ? <Sparkle x={1250} y={500} t={t - 22} s={1.2} /> : null}
      <Glow x={960} y={500} r={420} kind="warm" o={0.25} />
    </g>
  );
};

// ---------- S7: over the shoulder: Morgan pockets the key, the bankers stare ----------
export const S7: React.FC<ShotProps> = ({ t, len }) => {
  const arm = kf(t, [[0, 54], [10, 70], [18, 18]], easeOut);
  const pose = poseAt(t, [{ f: 0, p: { x: 960, y: 712, yaw: -0.1, look: -0.5, armR: { a: arm, b: 10 }, armL: { a: 12, b: 8 } } }]);
  const j = joints({ ...pose, armR: { a: arm, b: 10 } });
  const hand = toWorld(pose, j.armR.end);
  const s = stand(STUDY, 0.3, 0.55, 0.62);
  return (
    <g transform={camT(kf(t, [[0, 960], [len, 940]]), 560, kf(t, [[0, 1.8], [len, 1.95]]))}>
      <Study t={t + 160} id="s7" />
      <Hero look={MORGAN} pose={{ ...pose, armR: { a: arm, b: 10 }, ...faceAt(t, [[0, 'smug']]) }} rimId="rimR" shadow={0} />
      <Desk x0={560} x1={1360} y={700} laptop={false} />
      {t < 20 ? key(hand.x + 6, hand.y + 18, 70, 0.9) : null}
      <Hero look={BANKER_B} pose={{ ...poseAt(t, [{ f: 0, p: { x: s.x + 80, y: s.y, scale: s.scale * 1.05, yaw: 0.5, look: 0.7 } }]), ...faceAt(t, [[0, 'neutral'], [14, 'shock']]) }} rimId="rimR" shadow={0} />
      <Foreground blur={10}>
        <path d="M 330 1240 L 330 800 Q 350 680 480 650 Q 640 620 700 760 Q 780 800 820 960 L 840 1240 Z" fill="#100C17" />
        <circle cx={520} cy={620} r={110} fill="#161220" />
        <path d="M 400 560 Q 440 470 540 480 Q 620 490 640 560" stroke="#FFB46A" strokeWidth={5} fill="none" opacity={0.35} />
      </Foreground>
    </g>
  );
};

// ---------- S8: top-down: the agreement is signed, ticks stamp down ----------
export const S8: React.FC<ShotProps> = ({ t, len }) => {
  const sig = clamp((t - 8) / 14);
  const pen = { x: lerp(850, 1010, sig), y: lerp(560, 600, sig) + Math.sin(sig * 24) * 8 };
  return (
    <g transform={camT(960, 540, kf(t, [[0, 1.0], [len, 1.1]]))}>
      <Tabletop edge={1260} />
      <g transform="rotate(-3 960 540)">
        <rect x={640} y={150} width={640} height={800} rx={6} fill="#EFE6D0" stroke="#B8AA88" strokeWidth={4} />
        <rect x={668} y={186} width={584} height={10} fill="#4A4258" opacity={0.8} />
        {Array.from({ length: 9 }).map((_, i) => (
          <rect key={i} x={680} y={250 + i * 48} width={560 - ((i * 53) % 130)} height={10} rx={4} fill="#8A8294" opacity={0.7} />
        ))}
        <path d="M 760 640 L 1140 640" stroke="#4A4258" strokeWidth={4} />
        <path d="M 780 626 q 24 -50 40 -4 q 14 -34 40 4 q 30 -44 56 -6 q 22 -30 50 4 q 30 -24 70 -2" stroke="#1D2033" strokeWidth={6} fill="none" strokeLinecap="round" strokeDasharray={520} strokeDashoffset={520 * (1 - sig)} />
        {[0, 1, 2].map((i) => {
          const k = clamp((t - (24 + i * 4)) / 4);
          return k > 0 ? <path key={i} d={`M ${1130 - i * 0} ${300 + i * 130} l 18 24 l 44 -52`} stroke="#4FB36B" strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={120} strokeDashoffset={120 * (1 - k)} /> : null;
        })}
      </g>
      {/* the sleeve comes in from the top with the pen */}
      <g transform={`translate(${pen.x} ${pen.y})`}>
        <path d="M -40 -520 L 40 -520 L 52 -90 L -52 -90 Z" fill="#262A36" />
        <ellipse cx={0} cy={-70} rx={62} ry={50} fill="#E0BFA8" stroke="#1D2033" strokeWidth={5} />
        <rect x={-6} y={-60} width={12} height={110} rx={5} fill="#15121C" transform="rotate(14)" />
      </g>
    </g>
  );
};

// ---------- S9: dawn in the library: bankers slumped, Morgan still upright ----------
export const S9: React.FC<ShotProps> = ({ t, len }) => {
  const mp = poseAt(t, [{ f: 0, p: { x: 960, y: 712, yaw: 0.2, look: 0.3, armR: { a: 22, b: 24 }, armL: { a: 14, b: 10 } } }]);
  const spots: [number, number][] = [[0.2, 0.55], [0.34, 0.7], [0.74, 0.62], [0.86, 0.5]];
  const dawn = kf(t, [[0, 0.3], [len, 1]]);
  return (
    <g transform={camT(980, 560, kf(t, [[0, 0.95], [len, 1.0]]))}>
      <Study t={t + 200} id="s9" veil={0.3} />
      <Glow x={1085} y={560} r={520} kind="warm" o={0.55 * dawn} />
      <Hero look={MORGAN} pose={{ ...mp, ...faceAt(t, [[0, 'smug']]) }} rimId="rimR" shadow={0} />
      <Desk x0={560} x1={1360} y={700} laptop={false} />
      {spots.map(([u, w], i) => {
        const s = stand(STUDY, u, w, 0.62);
        const p = poseAt(t, [{ f: 0, p: { x: s.x, y: s.y, scale: s.scale, yaw: u < 0.5 ? 0.5 : -0.5, tilt: (u < 0.5 ? 1 : -1) * (10 + 3 * Math.sin(t / 20 + i)), headTilt: (u < 0.5 ? 1 : -1) * 18, armR: { a: 6, b: 4 }, armL: { a: 6, b: 4 }, blink: 1 } }]);
        return (
          <g key={i}>
            <Hero look={BANKERS[i]} pose={p} rimId={u < 0.5 ? 'rimR' : 'rimL'} shadow={0.6} />
            <FloatLabel x={s.x + 40} y={s.y - 330} t={t - 4 - i * 5} text="z z" size={54} color="#CFE4FF" />
          </g>
        );
      })}
      <Dust t={t} seed={8} x0={900} y0={380} w={500} h={300} n={26} o={0.6} />
    </g>
  );
};

// ---------- S10: the same street, calm ----------
export const S10: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={camT(kf(t, [[0, 960], [len, 980]]), 540, kf(t, [[0, 1.0], [len, 1.06]]))}>
    <Street t={t + 100} id="s10" calm />
    {[0, 1, 2].map((i) => {
      const x = kf(t, [[0, -200 + i * 150], [len, 700 + i * 150]], (v) => v);
      return <Person key={i} x={x} y={900 + i * 30 - Math.abs(Math.sin(t / 3 + i)) * 7} s={1.4 + i * 0.1} seed={30 + i} t={t} hat={(['top', 'bowler', 'flat'] as const)[i]} coat={['#2A2438', '#3A2E3C', '#262B3C'][i]} />;
    })}
    <Tag x={960} y={250} t={t - 6} text="PANIC OVER" mark="check" markT={12} w={520} />
  </g>
);

// ---------- S11: schematic: 1907 to 1913, six years ----------
export const S11: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.05]])}) translate(-960 -540)`}>
    <Schematic t={t} id="sch11" />
    <DrawOn d="M 300 520 L 1620 520" t={t - 4} dur={22} width={6} />
    {[0, 1, 2, 3, 4, 5, 6].map((i) => (
      <DrawOn key={i} d={`M ${300 + i * 220} 490 L ${300 + i * 220} 550`} t={t - 8 - i * 3} dur={5} width={5} color={i === 0 || i === 6 ? SCH.live : SCH.line} />
    ))}
    <SchLabel x={300} y={410} t={t - 2} text="1907" size={110} anchor="middle" />
    <SchLabel x={1620} y={410} t={t - 24} text="1913" size={110} anchor="middle" color={SCH.live} />
    <SchLabel x={300} y={630} t={t - 6} text="THE PANIC" size={34} color={SCH.dim} anchor="middle" />
    <CountUp x={960} y={800} t={t - 12} to={6} dur={24} size={150} suffix=" YEARS" color={SCH.live} />
  </g>
);

// ---------- S12: schematic: the Federal Reserve draws on ----------
export const S12: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.06]])}) translate(-960 -540)`}>
    <Schematic t={t} id="sch12" />
    <DrawOn d="M 560 360 L 1360 360 L 960 190 Z" t={t - 2} dur={14} width={6} />
    <DrawOn d="M 590 400 L 1330 400" t={t - 8} dur={8} width={6} />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <DrawOn key={i} d={`M ${640 + i * 128} 430 L ${640 + i * 128} 660`} t={t - 12 - i * 3} dur={7} width={14} />
    ))}
    <DrawOn d="M 560 690 L 1360 690 M 520 730 L 1400 730" t={t - 30} dur={10} width={6} />
    <SchLabel x={960} y={850} t={t - 34} text="THE FEDERAL RESERVE" size={86} anchor="middle" />
    <SchLabel x={960} y={920} t={t - 40} text="A BANK FOR THE BANKS" size={34} color={SCH.dim} anchor="middle" />
  </g>
);
