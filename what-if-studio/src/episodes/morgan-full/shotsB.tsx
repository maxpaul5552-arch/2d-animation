import React from 'react';
import { ShotProps, kf, clamp, lerp, easeOut, easeIn, backOut, Foreground, Glow, Dust, Tag, FloatLabel, Sparkle, walkPose, WallFrame, rnd, LEG_LEN, poseAt, Hero } from '../../engine';
import {
  Stage, Coin, Lemon, LemonadeStand, LemonTree, Bulb, Hand, Calendar, Clock, Factory, Gavel, Columns, Spines, WorldMap, Telegram, Stamp, Ledger, Snow, Cart, Portrait, INK,
} from '../../engine/props2';
import { Me, Cam, MORGAN, BANKER_A, BANKER_B, BANKER_C, ROOSEVELT, CARNEGIE, GREENE, MINER, LAWYER } from './cast';
import { FONT } from '../../engine';

// Chapters 5 to 7: steel, Roosevelt, the coal strike, the library.
const pop = (t: number, from: number, dur = 8) => backOut(clamp((t - from) / dur));

// ---------- B25: a smoky steel mill, a small Scottish man in front ----------
export const B25: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b25" kind="dusk" floorY={840} light={[1500, 640, 600]} />
    <Factory x={620} y={840} s={2.0} t={t} />
    <Factory x={1360} y={840} s={1.7} t={t + 20} />
    <Me look={CARNEGIE} x={960} floor={880} s={0.8} yaw={0.1} face="smug" t={t} armR={{ a: 40, b: 60 }} armL={{ a: 40, b: 60 }} />
    <Dust t={t} seed={5} x0={300} y0={300} w={1300} h={500} n={30} o={0.45} />
  </Cam>
);

// ---------- B26: two men shake hands over a table with no papers on it ----------
export const B26: React.FC<ShotProps> = ({ t, len }) => {
  const k = easeOut(clamp(t / 20));
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
      <Stage id="b26" wall="#46384F" floorY={820} light={[960, 400, 760]} />
      <Me look={MORGAN} x={640} floor={820} s={1.15} yaw={0.55} face="neutral" t={t} armR={{ a: 40 + 50 * k, b: 0 }} rim="rimR" />
      <Me look={CARNEGIE} x={1280} floor={820} s={1.0} yaw={-0.55} face="smug" t={t + 9} armL={{ a: 40 + 50 * k, b: 0 }} rim="rimL" />
      <rect x={380} y={700} width={1160} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
      <rect x={430} y={760} width={90} height={330} fill="#4A3430" />
      <rect x={1400} y={760} width={90} height={330} fill="#4A3430" />
      <Tag x={960} y={220} t={t - 14} text="$480,000,000" w={640} />
      {t > 24 ? <Sparkle x={960} y={600} t={t - 24} s={1.1} /> : null}
    </Cam>
  );
};

// ---------- B27: a counter ticking up toward a billion; factories joining together ----------
export const B27: React.FC<ShotProps> = ({ t, len }) => {
  const k = easeOut(clamp(t / 34));
  const v = Math.round(lerp(0, 1.4e9, easeOut(clamp(t / 40))));
  return (
    <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
      <Stage id="b27" wall="#2A2438" floorY={860} light={[960, 540, 900]} />
      <Factory x={lerp(260, 700, k)} y={860} s={1.2} t={t} />
      <Factory x={960} y={860} s={1.5} t={t + 13} />
      <Factory x={lerp(1660, 1220, k)} y={860} s={1.2} t={t + 25} />
      <text x={960} y={250} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={130} fill="#FFE27A" stroke="#1A1230" strokeWidth={8} paintOrder="stroke">
        {'$' + v.toLocaleString('en-US')}
      </text>
      <text x={960} y={320} textAnchor="middle" fontFamily={FONT.ui} fontSize={36} fill="#CFC8D8">
        THE FIRST BILLION-DOLLAR COMPANY
      </text>
    </Cam>
  );
};

// ---------- B28: a lemon tree, stands and a road, all with the same stamp ----------
export const B28: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b28" kind="paper" floorY={760} />
    <rect x={-400} y={880} width={2720} height={160} fill="#6A6070" />
    <path d="M -400 960 L 2320 960" stroke="#F4EEE0" strokeWidth={10} strokeDasharray="60 50" />
    <LemonTree x={420} y={800} s={1.5} />
    <LemonadeStand x={960} y={800} s={1.3} t={t} />
    <LemonadeStand x={1480} y={800} s={1.0} t={t + 8} sign="LEMONS" />
    <Stamp x={420} y={380} t={t - 6} text="MORGAN" size={60} />
    <Stamp x={960} y={420} t={t - 16} text="MORGAN" size={60} />
    <Stamp x={1480} y={470} t={t - 26} text="MORGAN" size={60} />
    <Stamp x={960} y={930} t={t - 36} text="MORGAN" size={60} rot={-2} />
  </Cam>
);

// ---------- B29: a president with a big stick, looking at a big map ----------
export const B29: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b29" wall="#46384F" floorY={820} light={[960, 400, 760]} />
    <WorldMap x={1000} y={170} w={720} h={420} pins={[[0.2, 0.4], [0.45, 0.36], [0.6, 0.45]]} t={t} />
    <Me look={ROOSEVELT} x={640} floor={820} s={1.15} yaw={0.45} face="smug" t={t} rim="rimR" armR={{ a: 120, b: 10 }} />
    <g transform="translate(790 560) rotate(18)">
      <rect x={-12} y={-330} width={24} height={500} rx={10} fill="#8A5A30" stroke={INK} strokeWidth={5} />
    </g>
  </Cam>
);

// ---------- B30: a playground with a single huge fence and a price tag on the swing ----------
export const B30: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
    <Stage id="b30" kind="dusk" floorY={820} light={[960, 600, 700]} />
    {/* the swing set */}
    <path d="M 640 820 L 760 330 L 880 820 M 1040 820 L 1160 330 L 1280 820 M 760 330 L 1160 330" stroke="#6A5F78" strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d="M 860 330 L 860 640 M 960 330 L 960 640 M 1000 330 L 1000 640" stroke={INK} strokeWidth={6} />
    <rect x={820} y={640} width={180} height={24} rx={8} fill="#C9940A" stroke={INK} strokeWidth={4} transform={`rotate(${Math.sin(t / 12) * 4} 910 330)`} />
    <g transform={`translate(910 700) rotate(${Math.sin(t / 12) * 4})`}>
      <rect x={-70} y={0} width={140} height={70} rx={8} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
      <text y={52} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill="#B03A3A">
        $$$
      </text>
    </g>
    {/* a slide and a seesaw */}
    <path d="M 1400 820 L 1400 480 L 1560 480 M 1400 480 L 1700 820" stroke="#E0892A" strokeWidth={22} fill="none" strokeLinecap="round" />
    <path d="M 300 820 L 380 760 M 240 760 L 520 700" stroke="#2F6E69" strokeWidth={20} fill="none" strokeLinecap="round" />
    {/* the fence goes up around everything */}
    {Array.from({ length: 22 }).map((_, i) => {
      const k = clamp((t - i * 1.6) / 6);
      return <rect key={i} x={80 + i * 80} y={820 - 230 * k} width={20} height={230 * k} fill="#3A3448" stroke={INK} strokeWidth={3} />;
    })}
    <rect x={60} y={700} width={1760} height={14} fill="#3A3448" stroke={INK} strokeWidth={3} opacity={clamp((t - 30) / 8)} />
  </Cam>
);

// ---------- B31: a courtroom, a gavel, a five-four vote shown as nine little figures ----------
export const B31: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
    <Stage id="b31" wall="#46384F" floorY={820} light={[960, 400, 760]} />
    <rect x={340} y={300} width={1240} height={180} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    {Array.from({ length: 9 }).map((_, i) => {
      const x = 440 + i * 130;
      const against = i < 5;
      const k = pop(t, 8 + i * 4, 8);
      return (
        <g key={i} transform={`translate(${x} 470) scale(${k})`}>
          <path d="M -38 0 L -44 -90 Q 0 -120 44 -90 L 38 0 Z" fill="#14101C" stroke={INK} strokeWidth={4} />
          <circle cy={-130} r={34} fill="#E0BFA8" stroke={INK} strokeWidth={4} />
          <path d="M -30 -150 Q 0 -190 30 -150 Z" fill="#8E8A84" />
          <circle cy={-60} r={14} fill={against ? '#C0392B' : '#4FB36B'} stroke={INK} strokeWidth={3} />
        </g>
      );
    })}
    <Gavel x={960} y={720 + Math.max(0, Math.sin(t / 3)) * 0} s={1.2} rot={-30 + (t > 40 ? 28 : 0)} />
    <text x={960} y={640} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={110} fill="#FFE27A" stroke="#1A1230" strokeWidth={8} paintOrder="stroke" opacity={clamp((t - 40) / 6)}>
      5 - 4
    </text>
  </Cam>
);

// ---------- B32: a snowy city, empty coal bins ----------
export const B32: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b32" kind="night" floorY={840} />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <g key={i}>
        <rect x={80 + i * 320} y={360 - (i % 2) * 70} width={250} height={480 + (i % 2) * 70} fill="#2A2438" stroke={INK} strokeWidth={4} />
        <polygon points={`${70 + i * 320},${362 - (i % 2) * 70} ${340 + i * 320},${362 - (i % 2) * 70} ${205 + i * 320},${270 - (i % 2) * 70}`} fill="#3A3448" stroke={INK} strokeWidth={4} />
        {[0, 1].map((r) => <rect key={r} x={130 + i * 320} y={430 + r * 130 - (i % 2) * 70} width={50} height={70} fill={rnd(i, r) > 0.7 ? '#FFD27A' : '#14101C'} stroke={INK} strokeWidth={3} />)}
        {[0, 1].map((r) => <rect key={`c${r}`} x={210 + i * 320} y={430 + r * 130 - (i % 2) * 70} width={50} height={70} fill="#14101C" stroke={INK} strokeWidth={3} />)}
      </g>
    ))}
    <rect x={-400} y={840} width={2720} height={400} fill="#E8EEF4" />
    <Cart x={620} y={900} s={1.6} />
    <Cart x={1340} y={920} s={1.6} />
    <Tag x={960} y={180} t={t - 6} text="NO COAL" mark="x" markT={12} w={440} />
    <Snow t={t} />
  </Cam>
);

// ---------- B33: bosses and miners at one long table ----------
export const B33: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
    <Stage id="b33" wall="#46384F" floorY={820} light={[960, 400, 760]} />
    {[BANKER_A, BANKER_C].map((l, i) => <Me key={i} look={l} x={420 + i * 250} floor={820} s={0.95} yaw={0.5} face="neutral" t={t + i * 9} hat="top" rim="rimR" />)}
    <Me look={MORGAN} x={960} floor={820} s={1.05} yaw={0} face="smug" t={t} rim="rimR" />
    {[MINER, { ...MINER, jacket: '#3A4A5A', jacketShade: '#2E3C4A' }].map((l, i) => <Me key={i} look={l} x={1480 + i * 250} floor={820} s={0.95} yaw={-0.5} face="worried" t={t + i * 13} hat="cap" rim="rimL" />)}
    <rect x={260} y={700} width={1400} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={310} y={760} width={90} height={330} fill="#4A3430" />
    <rect x={1520} y={760} width={90} height={330} fill="#4A3430" />
    <Stamp x={960} y={260} t={t - 14} text="DEAL" size={80} color="#2F6E69" rot={-4} />
  </Cam>
);

// ---------- B34: a president's door, a sign swinging from SUE to HELP ----------
export const B34: React.FC<ShotProps> = ({ t, len }) => {
  const flip = t > 22 ? 1 : 0;
  const swing = Math.sin(t / 5) * 6 * Math.exp(-Math.max(0, t - 22) / 14);
  return (
    <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
      <rect x={-400} y={-400} width={2720} height={1900} fill="#3A2F48" />
      <rect x={640} y={80} width={640} height={960} rx={14} fill="#5A3A28" stroke={INK} strokeWidth={8} />
      <rect x={700} y={140} width={520} height={360} rx={8} fill="#4A2F20" stroke={INK} strokeWidth={5} />
      <rect x={700} y={540} width={520} height={440} rx={8} fill="#4A2F20" stroke={INK} strokeWidth={5} />
      <circle cx={1170} cy={560} r={22} fill="#C9A24A" stroke={INK} strokeWidth={5} />
      <g transform={`translate(960 280) rotate(${swing})`}>
        <path d="M 0 -120 L -90 0 M 0 -120 L 90 0" stroke={INK} strokeWidth={5} />
        <rect x={-150} y={0} width={300} height={130} rx={10} fill="#F1E8CC" stroke={INK} strokeWidth={6} transform={`scale(${Math.abs(Math.cos((clamp((t - 18) / 8)) * Math.PI)) || 1} 1)`} />
        <text y={92} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={84} fill={flip ? '#2F6E69' : '#B03A3A'}>
          {flip ? 'HELP' : 'SUE'}
        </text>
      </g>
    </Cam>
  );
};

// ---------- B35: Morgan wandering a gallery, hands behind his back ----------
export const B35: React.FC<ShotProps> = ({ t, len }) => {
  const x = lerp(500, 1400, clamp(t / len));
  const p = walkPose(x, t * 0.4, 830, 1.0, { armL: { a: -20, b: 10 }, armR: { a: -20, b: 10 } }, 1);
  return (
    <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.05}>
      <Stage id="b35" wall="#4A3A4E" floorY={830} light={[960, 340, 900]} />
      <WallFrame x={300} y={190} w={260} h={340} art={0} />
      <WallFrame x={680} y={210} w={340} h={260} art={1} />
      <WallFrame x={1140} y={180} w={260} h={360} art={2} />
      <WallFrame x={1520} y={220} w={280} h={240} art={0} />
      <Glow x={960} y={240} r={900} kind="warm" o={0.25} />
      <Hero look={MORGAN} pose={p} rimId="rimR" shadow={0.5} />
    </Cam>
  );
};

// ---------- B36: a marble library: a wall of golden spines, a tiny desk in the middle ----------
export const B36: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b36" wall="#4A3828" floorY={860} light={[960, 400, 900]} />
    <Spines x={120} y={90} w={500} h={720} seed={3} rows={6} />
    <Spines x={1300} y={90} w={500} h={720} seed={9} rows={6} />
    <Spines x={640} y={90} w={640} h={380} seed={5} rows={3} />
    <rect x={820} y={640} width={280} height={30} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={840} y={670} width={30} height={190} fill="#4A3430" />
    <rect x={1050} y={670} width={30} height={190} fill="#4A3430" />
    <Me look={MORGAN} x={960} floor={860} s={0.5} yaw={0} face="smug" t={t} />
    <Glow x={960} y={200} r={600} kind="warm" o={0.4} />
    <Dust t={t} seed={5} x0={700} y0={300} w={500} h={400} n={26} o={0.55} />
  </Cam>
);

// ---------- B37: a young woman with a notebook, a world map with pins ----------
export const B37: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="b37" wall="#4A3828" floorY={830} light={[960, 400, 900]} />
    <Spines x={80} y={100} w={420} h={680} seed={4} rows={5} />
    <WorldMap x={760} y={180} w={900} h={500} pins={[[0.2, 0.35], [0.33, 0.62], [0.5, 0.32], [0.58, 0.55], [0.72, 0.38], [0.84, 0.66]]} t={t} />
    <Me look={GREENE} x={540} floor={830} s={1.1} yaw={0.4} face="happy" t={t} rim="rimR" armR={{ a: 70, b: 50 }} />
    <rect x={560} y={600} width={96} height={70} rx={6} fill="#F1E8CC" stroke={INK} strokeWidth={4} transform="rotate(-10 608 635)" />
    <Tag x={1210} y={110} t={t - 10} text="RARE BOOKS" w={440} />
  </Cam>
);

// ---------- B38: the library door, slightly open, light on the floor ----------
export const B38: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.12}>
    <rect x={-400} y={-400} width={2720} height={1900} fill="#1E1824" />
    <rect x={-400} y={800} width={2720} height={400} fill="#2A2028" />
    <rect x={700} y={180} width={520} height={640} fill="#4A3428" stroke={INK} strokeWidth={8} />
    <rect x={730} y={210} width={460} height={580} fill="#FFD27A" opacity={0.9} />
    <rect x={730} y={210} width={170} height={580} fill="#3A281F" stroke={INK} strokeWidth={5} transform="skewY(-3)" />
    <polygon points="730,790 1190,790 1500,1080 420,1080" fill="#FFD27A" opacity={0.28} />
    <Glow x={960} y={500} r={520} kind="warm" o={0.55} />
    <Dust t={t} seed={6} x0={760} y0={300} w={400} h={500} n={26} o={0.6} />
  </Cam>
);
