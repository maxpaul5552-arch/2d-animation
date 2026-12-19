import React from 'react';
import { ShotProps, kf, clamp, lerp, easeOut, easeIn, backOut, Foreground, Glow, Dust, Tag, FloatLabel, Sparkle, walkPose, WallFrame, rnd } from '../../engine';
import {
  Stage, Coin, Lemon, LemonadeStand, LemonTree, Locomotive, Track, Bulb, Plug, Beam, Pencil, Vault, GoldBars, Bill, Hand, Calendar, Clock, Ship, Newspaper, Factory,
  Gavel, Columns, Spines, WorldMap, Telegram, Stamp, Ledger, Phone, RuleBook, Smoke, INK,
} from '../../engine/props2';
import { Street } from '../../engine/sets/street';
import { Me, Cam, MORGAN, BANKER_A, BANKER_B, BANKER_C, ROOSEVELT, CARNEGIE, CLEVELAND, EDISON, BOY, LAWYER } from './cast';

// Chapters 0 to 4 of the long episode: the cold open, the early years, the railroads, the lights, the 1895 gold rescue.
const pop = (t: number, from: number, dur = 8) => backOut(clamp((t - from) / dur));

// ---------- B01: Wall Street at dusk, the queue (no title) ----------
export const B01: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1} dx={-30}>
    <Street t={t + 30} id="b01" queue={18} />
  </Cam>
);

// ---------- B03: an empty phone, a dusty rule book with blank pages ----------
export const B03: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.05} z1={1.2}>
    <Stage id="b03" wall="#3A2F48" floorY={760} light={[960, 380, 720]} />
    <rect x={380} y={700} width={1160} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={400} y={760} width={90} height={360} fill="#4A3430" />
    <rect x={1430} y={760} width={90} height={360} fill="#4A3430" />
    <Phone x={640} y={706} s={1.5} ring={0} />
    <RuleBook x={1220} y={560} s={1.1} title="WHAT TO DO IN|A PANIC" rot={-6} />
    <Dust t={t} seed={2} x0={700} y0={300} w={600} h={400} n={30} o={0.5} />
    <Tag x={960} y={250} t={t - 10} text="NO ONE CALLS" w={520} />
  </Cam>
);

// ---------- B06: a Hartford townhouse, a small boy at the window ----------
export const B06: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.12}>
    <Stage id="b06" kind="dusk" floorY={800} light={[1500, 620, 600]} />
    <rect x={560} y={260} width={720} height={540} fill="#8A4A3A" stroke={INK} strokeWidth={5} />
    <polygon points="520,262 1320,262 920,120" fill="#4A3A4A" stroke={INK} strokeWidth={5} />
    {[0, 1, 2].map((c) => [0, 1].map((r) => (
      <g key={`${c}${r}`}>
        <rect x={620 + c * 220} y={310 + r * 200} width={110} height={140} fill={c === 1 && r === 0 ? '#FFD27A' : '#2A2230'} stroke={INK} strokeWidth={4} />
        <path d={`M ${675 + c * 220} 310 L ${675 + c * 220} 450 M ${620 + c * 220} 380 L ${730 + c * 220} 380`} stroke={INK} strokeWidth={3} />
      </g>
    )))}
    <rect x={850} y={600} width={140} height={200} fill="#3A2A22" stroke={INK} strokeWidth={4} />
    <circle cx={970} cy={710} r={8} fill="#E9C46A" />
    <rect x={800} y={800} width={240} height={26} fill="#6A5F78" stroke={INK} strokeWidth={4} />
    <Glow x={895} y={380} r={220} kind="warm" o={0.7} />
    <Me look={BOY} x={895} floor={452} s={0.42} yaw={0.1} face="neutral" t={t} armR={{ a: 60, b: 20 }} />
    <rect x={840} y={380} width={110} height={72} fill="none" stroke={INK} strokeWidth={4} />
    <Dust t={t} seed={4} x0={400} y0={300} w={900} h={400} n={20} o={0.35} />
  </Cam>
);

// ---------- B07: two men at a desk with ledgers, a London street outside ----------
export const B07: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b07" wall="#46384F" floorY={800} light={[960, 400, 760]} />
    <rect x={560} y={200} width={800} height={360} fill="#2A2A44" stroke={INK} strokeWidth={6} />
    <rect x={576} y={216} width={768} height={328} fill="#6A6A92" />
    <rect x={576} y={216} width={768} height={328} fill="#C9A06A" opacity={0.25} />
    <g transform="translate(1170 544) scale(0.34)">
      <path d="M -60 0 L -60 -420 L 60 -420 L 60 0 Z" fill="#4A4258" stroke={INK} strokeWidth={10} />
    </g>
    <rect x={600} y={440} width={720} height={104} fill="#3A3448" opacity={0.7} />
    <path d="M 960 216 L 960 544 M 576 380 L 1344 380" stroke={INK} strokeWidth={6} />
    <rect x={380} y={640} width={1160} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={420} y={700} width={90} height={380} fill="#4A3430" />
    <rect x={1410} y={700} width={90} height={380} fill="#4A3430" />
    <Me look={{ ...MORGAN, hair: '#8A6A4A', stache: '#8A6A4A', nose: '#E0BFA8' }} x={700} floor={800} s={1.0} yaw={0.4} face="neutral" t={t} rim="rimR" />
    <Me look={BANKER_A} x={1260} floor={800} s={0.95} yaw={-0.4} face="happy" t={t + 20} rim="rimL" />
    <rect x={380} y={640} width={1160} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} opacity={0} />
    <Ledger x={900} y={630} s={0.9} rot={-4} />
    <Ledger x={1050} y={632} s={0.8} rot={5} />
    <Glow x={960} y={300} r={460} kind="warm" o={0.4} />
  </Cam>
);

// ---------- B08: a boy with a suitcase covered in stamps, a ship ----------
export const B08: React.FC<ShotProps> = ({ t, len }) => {
  const go = kf(t, [[0, 0], [len, 140]], (v) => v);
  return (
    <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
      <Stage id="b08" kind="dusk" floorY={800} light={[600, 620, 600]} />
      <Ship x={1280} y={740} s={1.4} t={t} />
      <rect x={-400} y={800} width={2720} height={400} fill="#2A2230" />
      <rect x={300} y={790} width={1000} height={30} fill="#6A5F78" stroke={INK} strokeWidth={4} />
      <Me look={BOY} x={560 + go} floor={800} s={0.62} yaw={0.7} face="happy" t={t} armR={{ a: 20, b: 10 }} />
      <g transform={`translate(${650 + go} 740)`}>
        <rect x={-70} y={-110} width={140} height={110} rx={10} fill="#8A5A30" stroke={INK} strokeWidth={5} />
        <rect x={-70} y={-68} width={140} height={10} fill="#5A3A20" />
        {[[-40, -90, '#C0392B'], [10, -96, '#2F6E69'], [38, -70, '#E9C46A'], [-30, -50, '#4A6A8A']].map(([sx, sy, c], i) => (
          <rect key={i} x={sx as number} y={sy as number} width={30} height={24} fill={c as string} stroke={INK} strokeWidth={2} transform={`rotate(${(i - 1.5) * 12} ${sx} ${sy})`} />
        ))}
      </g>
    </Cam>
  );
};

// ---------- B09: a lemonade stand, coins flowing in and a little more flowing back ----------
export const B09: React.FC<ShotProps> = ({ t, len }) => {
  const k = (n: number) => clamp((t - n) / 22);
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
      <Stage id="b09" kind="paper" floorY={800} />
      <LemonadeStand x={960} y={800} s={1.7} t={t} />
      <Me look={BOY} x={420} floor={800} s={0.9} yaw={0.5} face="worried" t={t} armR={{ a: 80, b: 0 }} />
      <Me look={MORGAN} x={1500} floor={800} s={1.0} yaw={-0.5} face="smug" t={t} armL={{ a: 80, b: 0 }} rim="rimL" />
      {[0, 1, 2].map((i) => (
        <g key={`in${i}`}>
          {k(i * 6) > 0 && k(i * 6) < 1 ? <Coin x={lerp(1450, 760, k(i * 6))} y={620 - Math.sin(k(i * 6) * Math.PI) * 130} r={30} /> : null}
        </g>
      ))}
      {[0, 1, 2, 3].map((i) => (
        <g key={`out${i}`}>
          {k(40 + i * 5) > 0 && k(40 + i * 5) < 1 ? <Coin x={lerp(1160, 520, k(40 + i * 5))} y={640 - Math.sin(k(40 + i * 5) * Math.PI) * 120} r={30} /> : null}
        </g>
      ))}
      <FloatLabel x={1200} y={430} t={t - 50} text="+ a little extra" size={52} color="#B85A1F" />
    </Cam>
  );
};

// ---------- B10: lemonade stands turn into locomotives, light bulbs and steel beams ----------
export const B10: React.FC<ShotProps> = ({ t }) => (
  <g>
    <Stage id="b10" kind="paper" floorY={800} />
    <g opacity={clamp(1 - (t - 10) / 14)}><LemonadeStand x={420} y={780} s={1.0} t={t} /></g>
    <g transform={`translate(1080 780) scale(${pop(t, 10, 10)}) translate(-1080 -780)`}>
      <Track x0={800} x1={1400} y={778} />
      <Locomotive x={1080} y={778} s={0.95} t={t} />
    </g>
    <g transform={`translate(1560 780) scale(${pop(t, 22, 10)}) translate(-1560 -780)`}>
      <Bulb x={1560} y={600} s={1.1} face="smile" />
    </g>
    <g transform={`translate(1690 780) scale(${pop(t, 34, 10)}) translate(-1690 -780)`}>
      <Beam x={1740} y={720} s={0.8} rot={-10} />
    </g>
    <path d="M 650 540 L 760 540 M 1420 540 L 1470 540" stroke={INK} strokeWidth={8} strokeLinecap="round" opacity={clamp((t - 8) / 6)} />
  </g>
);

// ---------- B11: a classroom: one kid with a stack of pencils, classmates handing him theirs ----------
export const B11: React.FC<ShotProps> = ({ t, len }) => {
  return (
    <Cam t={t} len={len} x={960} y={570} z={1.0} z1={1.08}>
      <Stage id="b11" wall="#4E5E5A" floor="#3A3030" floorY={800} light={[960, 360, 800]} />
      <rect x={300} y={150} width={720} height={330} rx={8} fill="#2C3E34" stroke="#8A6A40" strokeWidth={14} />
      <text x={660} y={330} textAnchor="middle" fontFamily="cursive" fontSize={72} fill="#EDEDE0" opacity={0.85}>
        I will bring it back
      </text>
      <Me look={BOY} x={1300} floor={800} s={1.2} yaw={-0.4} face="smug" t={t} rim="rimL" armL={{ a: 50, b: 20 }} />
      {[0, 1, 2, 3, 4].map((i) => <Pencil key={i} x={1420 + i * 6} y={650 - i * 14} s={0.8} rot={-30 + i * 14} />)}
      {[0, 1, 2].map((i) => {
        const k = clamp((t - i * 12) / 26);
        return (
          <g key={i}>
            <Me look={[BANKER_B, BANKER_A, BANKER_C][i]} x={400 + i * 260} floor={800} s={0.85} yaw={0.6} face="happy" t={t + i * 9} armR={{ a: 70, b: 10 }} />
            {k > 0 && k < 1 ? <Pencil x={lerp(560 + i * 260, 1250, k)} y={620 - Math.sin(k * Math.PI) * 120} s={0.8} rot={lerp(-10, 30, k)} /> : null}
          </g>
        );
      })}
    </Cam>
  );
};

// ---------- B12: a map with rails multiplying and red crosses appearing ----------
const CITIES: [number, number][] = [[260, 360], [520, 280], [820, 420], [1120, 300], [1420, 380], [1640, 300], [700, 640], [1020, 680], [1380, 620]];
const LINKS: [number, number][] = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [2, 6], [6, 7], [7, 8], [8, 4], [1, 6], [3, 7], [0, 6]];
export const B12: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.06}>
    <Stage id="b12" kind="paper" floorY={1000} />
    <path d="M 160 340 Q 200 200 520 190 Q 900 160 1300 210 Q 1640 200 1760 360 Q 1800 520 1700 700 Q 1500 820 1100 800 Q 800 840 520 800 Q 240 780 200 600 Q 140 480 160 340 Z" fill="#D8C79B" stroke="#8A7650" strokeWidth={6} />
    {LINKS.map(([a, b], i) => {
      const d = clamp((t - i * 4) / 12);
      const [x0, y0] = CITIES[a];
      const [x1, y1] = CITIES[b];
      return <path key={i} d={`M ${x0} ${y0} L ${x1} ${y1}`} stroke={INK} strokeWidth={7} strokeDasharray="22 10" strokeLinecap="butt" opacity={d > 0 ? 1 : 0} pathLength={1} style={{ strokeDashoffset: 0 }} />;
    })}
    {CITIES.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={14} fill="#C0392B" stroke={INK} strokeWidth={4} />)}
    {[3, 6, 8, 10].map((i, n) => {
      const [x0, y0] = CITIES[LINKS[i][0]];
      const [x1, y1] = CITIES[LINKS[i][1]];
      const k = pop(t, 34 + n * 8, 8);
      return (
        <g key={n} transform={`translate(${(x0 + x1) / 2} ${(y0 + y1) / 2}) scale(${k})`}>
          <path d="M -26 -26 L 26 26 M 26 -26 L -26 26" stroke="#C0392B" strokeWidth={16} strokeLinecap="round" />
        </g>
      );
    })}
  </Cam>
);

// ---------- B13: a messy table of arguing men; Morgan sits; they go quiet ----------
export const B13: React.FC<ShotProps> = ({ t, len }) => {
  const calm = clamp((t - 34) / 10);
  const men = [BANKER_A, BANKER_B, BANKER_C, BANKER_A];
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
      <Stage id="b13" wall="#46384F" floorY={800} light={[960, 400, 760]} />
      {men.map((l, i) => {
        const x = [420, 680, 1240, 1500][i];
        const a = (1 - calm) * (50 + Math.sin(t / 3 + i * 2) * 25);
        return (
          <g key={i}>
            <Me look={l} x={x} floor={800} s={1.0} yaw={i < 2 ? 0.45 : -0.45} face={calm > 0.5 ? 'neutral' : 'shock'} t={t + i * 7} armR={{ a: 40 + a, b: 20 }} armL={{ a: 40 + a * 0.8, b: 20 }} rim={i < 2 ? 'rimR' : 'rimL'} />
            {calm < 0.5 ? <FloatLabel x={x + (i < 2 ? 60 : -60)} y={380} t={t - 4 - i * 3} text="!!" size={64} color="#E8505B" /> : null}
          </g>
        );
      })}
      <Me look={MORGAN} x={960} floor={800} s={1.1} yaw={0} face="smug" t={t} rim="rimR" />
      <rect x={260} y={650} width={1400} height={70} fill="#6B4B42" stroke={INK} strokeWidth={4} />
      <rect x={300} y={720} width={90} height={380} fill="#4A3430" />
      <rect x={1530} y={720} width={90} height={380} fill="#4A3430" />
      {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={380 + i * 200 + (i % 2) * 20} y={632} width={110} height={16} fill="#F1E8CC" stroke={INK} strokeWidth={2} transform={`rotate(${(i - 2.5) * 6} ${430 + i * 200} 640)`} opacity={1 - calm * 0.6} />)}
    </Cam>
  );
};

// ---------- B14: a stamped paper reading REORGANIZED, with a tiny moustache doodled on it ----------
export const B14: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
    <Stage id="b14" kind="paper" floorY={1100} />
    <g transform="rotate(-3 960 540)">
      <rect x={560} y={150} width={800} height={780} fill="#FBF6E6" stroke={INK} strokeWidth={5} />
      {Array.from({ length: 10 }).map((_, i) => <rect key={i} x={620} y={220 + i * 40} width={680 - ((i * 71) % 220)} height={10} rx={4} fill="#8A8294" opacity={0.7} />)}
      <Stamp x={960} y={600} t={t - 8} text="REORGANIZED" size={92} />
      <g opacity={clamp((t - 26) / 6)} transform="translate(1180 760)">
        <path d="M 0 0 Q -34 -14 -60 8 Q -34 20 0 6 Q 34 20 60 8 Q 34 -14 0 0 Z" fill="#F4F1EA" stroke={INK} strokeWidth={4} />
      </g>
    </g>
  </Cam>
);

// ---------- B15: a brass plate going up on a door ----------
export const B15: React.FC<ShotProps> = ({ t, len }) => {
  const k = easeOut(clamp(t / 14));
  return (
    <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.12}>
      <rect x={-400} y={-400} width={2720} height={1900} fill="#3A2822" />
      {Array.from({ length: 12 }).map((_, i) => <path key={i} d={`M ${i * 180} -400 L ${i * 180 + 8} 1500`} stroke="#2A1C18" strokeWidth={5} />)}
      <rect x={560} y={80} width={800} height={960} rx={20} fill="#4A3428" stroke={INK} strokeWidth={8} />
      <rect x={620} y={140} width={680} height={400} rx={10} fill="#3A281F" stroke={INK} strokeWidth={5} />
      <g transform={`translate(960 ${lerp(-140, 340, k)})`}>
        <rect x={-260} y={-70} width={520} height={140} rx={10} fill="#C9A24A" stroke={INK} strokeWidth={6} />
        <rect x={-246} y={-56} width={492} height={112} rx={6} fill="none" stroke="#7A5A1A" strokeWidth={4} />
        <text y={-4} textAnchor="middle" fontFamily="serif" fontWeight={700} fontSize={58} fill="#4A3410">
          J.P. MORGAN
        </text>
        <text y={44} textAnchor="middle" fontFamily="serif" fontWeight={700} fontSize={36} fill="#4A3410" letterSpacing={8}>
          & CO.
        </text>
        {[[-236, -56], [236, -56], [-236, 56], [236, 56]].map(([sx, sy], i) => <circle key={i} cx={sx} cy={sy} r={7} fill="#7A5A1A" stroke={INK} strokeWidth={2} />)}
        {t > 14 ? <Sparkle x={200} y={-40} t={t - 14} s={1.2} /> : null}
      </g>
      <circle cx={1240} cy={640} r={22} fill="#C9A24A" stroke={INK} strokeWidth={5} />
    </Cam>
  );
};

// ---------- B16: two bulbs, one wearing Edison's hair, one wearing glasses, glaring ----------
export const B16: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b16" wall="#2A2438" floorY={820} light={[960, 520, 900]} />
    <Bulb x={560} y={800} s={1.8} face="mad" hair="#C8C4BC" glow={0.8} />
    <Bulb x={1360} y={800} s={1.8} face="mad" glasses glow={0.8} />
    <path d={`M 800 470 L 880 430 L 850 500 L 960 450 L 930 530 L 1050 470`} stroke="#FFE27A" strokeWidth={10} fill="none" strokeLinejoin="round" opacity={0.5 + 0.5 * Math.sin(t / 2)} />
    <Tag x={560} y={150} t={t - 6} text="EDISON" w={300} />
    <Tag x={1360} y={150} t={t - 12} text="THOMSON" w={340} />
  </Cam>
);

// ---------- B17: two plugs pulling together, a socket glowing between them ----------
export const B17: React.FC<ShotProps> = ({ t, len }) => {
  const k = easeOut(clamp(t / 28));
  return (
    <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
      <Stage id="b17" wall="#2A2438" floorY={900} light={[960, 540, 800]} />
      <Plug x={lerp(300, 770, k)} y={540} dir={1} s={1.9} />
      <Plug x={lerp(1620, 1150, k)} y={540} dir={-1} s={1.9} />
      <circle cx={960} cy={540} r={70 + 26 * k} fill="#FFE27A" opacity={0.35 * k} />
      <Glow x={960} y={540} r={360 * k} kind="warm" o={0.9 * k} />
      {k > 0.95 ? <Tag x={960} y={250} t={t - 28} text="GENERAL ELECTRIC" w={760} /> : null}
    </Cam>
  );
};

// ---------- B18: a bulb with Morgan's moustache in the filament ----------
export const B18: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.12}>
    <Stage id="b18" wall="#2A2438" floorY={900} light={[960, 440, 900]} />
    <Bulb x={960} y={840} s={2.8} face="smile" stache glow={1.1 + 0.1 * Math.sin(t / 5)} />
    <Dust t={t} seed={7} x0={600} y0={200} w={720} h={600} n={30} o={0.5} />
  </Cam>
);

// ---------- B19: a vault, gold bars dwindling on a shelf ----------
export const B19: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b19" wall="#2E3038" floorY={840} light={[960, 460, 800]} />
    <Vault x={960} y={840} s={2.0} open={1} />
    <GoldBars x={960} y={800} n={Math.max(1, Math.round(kf(t, [[0, 10], [len * 0.8, 1]], (v) => v)))} s={1.5} />
    <Tag x={960} y={150} t={t - 6} text="GOLD RESERVE" w={600} />
  </Cam>
);

// ---------- B20: a dollar bill with a tiny gold bar stapled to it; a crowd of hands reaching ----------
export const B20: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
    <Stage id="b20" kind="paper" floorY={1100} />
    <Bill x={960} y={500} s={2.6} gold rot={Math.sin(t / 12) * 2} />
    {[[560, 760, -18], [780, 820, -6], [1140, 820, 6], [1360, 760, 18], [320, 620, -40], [1600, 620, 40]].map(([hx, hy, r], i) => (
      <Hand key={i} x={hx as number} y={(hy as number) + Math.max(0, 40 - t * 4) + Math.sin(t / 6 + i) * 12} rot={180 + (r as number)} len={620} s={1.05} sleeve={['#262A36', '#3A2E3C', '#2C3A3A'][i % 3]} />
    ))}
  </Cam>
);

// ---------- B21: a calendar, a clock, a nervous man in a stovepipe hat ----------
export const B21: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
    <Stage id="b21" wall="#46384F" floorY={820} light={[960, 400, 760]} />
    <Calendar x={420} y={360} s={1.3} month="FEB" day="1895" />
    <Clock x={1500} y={300} r={110} t={t} speed={9} />
    <Me look={CLEVELAND} x={960} floor={820} s={1.1} yaw={0.15} face="worried" t={t} hat="top" armR={{ a: 120, b: 80 }} armL={{ a: 60, b: 70 }} />
    <FloatLabel x={1080} y={330} t={t - 10} text="gold?" size={60} color="#E9C46A" />
  </Cam>
);

// ---------- B22: Morgan, Belmont and the president round a table; a ship in the window ----------
export const B22: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b22" wall="#46384F" floorY={820} light={[960, 400, 760]} />
    <rect x={640} y={150} width={640} height={320} fill="#7FB0D8" stroke={INK} strokeWidth={8} />
    <rect x={640} y={380} width={640} height={90} fill="#3A6A9A" />
    <Ship x={960} y={420} s={0.55} t={t} />
    <path d="M 960 150 L 960 470 M 640 310 L 1280 310" stroke={INK} strokeWidth={6} />
    <Me look={MORGAN} x={560} floor={820} s={1.05} yaw={0.4} face="smug" t={t} rim="rimR" />
    <Me look={BANKER_C} x={960} floor={820} s={1.05} yaw={0} face="neutral" t={t + 9} hat="none" />
    <Me look={CLEVELAND} x={1360} floor={820} s={1.05} yaw={-0.4} face="worried" t={t + 17} rim="rimL" />
    <rect x={380} y={690} width={1160} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={430} y={750} width={90} height={340} fill="#4A3430" />
    <rect x={1400} y={750} width={90} height={340} fill="#4A3430" />
    <Ledger x={960} y={680} s={0.7} />
  </Cam>
);

// ---------- B23: a pen, a contract, ships carrying crates across the ocean ----------
export const B23: React.FC<ShotProps> = ({ t, len }) => {
  const sig = clamp((t - 6) / 16);
  return (
    <g>
      <rect x={-400} y={-400} width={2720} height={1900} fill="#7FB0D8" />
      <rect x={-400} y={600} width={2720} height={900} fill="#3A6A9A" />
      <path d="M -400 640 Q 100 610 560 640 T 1500 640 T 2400 640" stroke="#8FC0E8" strokeWidth={8} fill="none" />
      <g transform={`translate(${lerp(1500, 1000, easeOut(clamp(t / 40)))} 0)`}>
        <Ship x={380} y={560} s={0.9} t={t} />
        {[0, 1, 2].map((i) => <rect key={i} x={300 + i * 70} y={420} width={56} height={56} fill="#C9A24A" stroke={INK} strokeWidth={4} />)}
      </g>
      <g transform="translate(-200 0)">
        <rect x={160} y={160} width={500} height={660} fill="#FBF6E6" stroke={INK} strokeWidth={6} transform="rotate(-4 400 480)" />
        {Array.from({ length: 8 }).map((_, i) => <rect key={i} x={210} y={230 + i * 38} width={400 - ((i * 53) % 120)} height={9} fill="#8A8294" transform="rotate(-4 400 480)" />)}
        <path d="M 230 680 q 24 -50 40 -4 q 14 -34 40 4 q 30 -44 56 -6 q 22 -30 50 4 q 30 -24 70 -2" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" strokeDasharray={520} strokeDashoffset={520 * (1 - sig)} transform="rotate(-4 400 480)" />
        <g transform={`translate(${230 + sig * 330} ${660 + Math.sin(sig * 18) * 8})`}>
          <rect x={-8} y={-110} width={16} height={110} rx={6} fill="#15121C" transform="rotate(16)" />
          <path d="M -8 0 L 0 18 L 8 0 Z" fill="#E9C46A" />
        </g>
      </g>
    </g>
  );
};

// ---------- B24: newspaper headlines in two columns, cheers and boos ----------
export const B24: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.08}>
    <Stage id="b24" wall="#3A2F48" floorY={1100} light={[960, 520, 900]} />
    <Newspaper x={560} y={560} s={1.5} head="SAVED!" sub="Treasury gold secured" rot={-4 + Math.sin(t / 14)} />
    <Newspaper x={1360} y={560} s={1.5} head="SCANDAL?" sub="Banker profits from rescue" rot={5 - Math.sin(t / 14)} />
    <Tag x={560} y={120} t={t - 8} text="CHEERS" mark="check" markT={12} w={300} />
    <Tag x={1360} y={120} t={t - 14} text="BOOS" mark="x" markT={14} w={260} />
  </Cam>
);
