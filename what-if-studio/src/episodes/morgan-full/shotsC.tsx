import React from 'react';
import { ShotProps, kf, clamp, lerp, easeOut, easeIn, backOut, Foreground, Glow, Dust, Tag, FloatLabel, Sparkle, rnd, Study, STUDY, Desk, FONT, DrawOn, SchLabel, Schematic } from '../../engine';
import {
  Stage, Coin, LemonadeStand, Locomotive, Bulb, Vault, GoldBars, Hand, Calendar, Clock, Ship, Factory, Gavel, Columns, Spines, Telegram, Stamp, Ledger, Graph, Dominoes, Jar, Ticket,
  Web, Portrait, Flag, Tower, Bill, Smoke, INK,
} from '../../engine/props2';
import { Street, Person } from '../../engine/sets/street';
import { Me, Cam, MORGAN, BANKER_A, BANKER_B, BANKER_C, ROOSEVELT, GREENE, LAWYER, TEACHER, KID_B, KID_C, BOY, CLEVELAND } from './cast';

// Chapters 8 to 12: the panic, the Titanic detour, the hearings, the Federal Reserve, the ending.
const pop = (t: number, from: number, dur = 8) => backOut(clamp((t - from) / dur));

// ---------- B39: the same Wall Street dusk, a slow drift ----------
export const B39: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={1100} y={540} z={1.0} z1={1.08} dx={-120}>
    <Street t={t + 60} id="b39" queue={14} />
  </Cam>
);

// ---------- B40: a pile of copper coins, a hand grabbing at them ----------
export const B40: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="b40" wall="#46384F" floorY={820} light={[960, 500, 800]} />
    {Array.from({ length: 28 }).map((_, i) => <Coin key={i} x={760 + (i % 7) * 60 + rnd(1, i) * 20 - Math.floor(i / 7) * 10} y={780 - Math.floor(i / 7) * 36} r={34} c="#C97A3A" rot={rnd(2, i) * 60} />)}
    <rect x={760} y={190} width={420} height={110} rx={8} fill="#F1E8CC" stroke={INK} strokeWidth={5} />
    <text x={970} y={260} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={52} fill={INK}>
      UNITED COPPER
    </text>
    <Hand x={lerp(420, 880, easeOut(clamp(t / 22)))} y={lerp(300, 700, easeOut(clamp(t / 22)))} rot={-55} len={520} s={1.1} />
    <Hand x={lerp(1500, 1050, easeOut(clamp((t - 6) / 22)))} y={lerp(300, 700, easeOut(clamp((t - 6) / 22)))} rot={55} len={520} s={1.1} sleeve="#3A2E3C" />
  </Cam>
);

// ---------- B41: a falling graph, a banker's face going white ----------
export const B41: React.FC<ShotProps> = ({ t, len }) => {
  const pale = clamp((t - 10) / 22);
  const look = { ...BANKER_B, skin: `rgb(${Math.round(lerp(143, 240, pale))},${Math.round(lerp(106, 236, pale))},${Math.round(lerp(80, 228, pale))})` };
  return (
    <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
      <Stage id="b41" wall="#2A2438" floorY={840} light={[960, 500, 800]} />
      <Graph x={420} y={260} w={640} h={420} t={t} dur={28} />
      <Me look={look} x={1400} floor={840} s={1.3} yaw={-0.3} face={pale > 0.4 ? 'shock' : 'worried'} t={t} rim="rimL" />
      <FloatLabel x={1560} y={300} t={t - 18} text="uh oh" size={60} color="#E8505B" />
    </Cam>
  );
};

// ---------- B42: a classroom, hands shooting up, one teacher with a tiny cash box ----------
export const B42: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
    <Stage id="b42" wall="#4E5E5A" floor="#3A3030" floorY={820} light={[960, 360, 800]} />
    <rect x={560} y={140} width={800} height={300} rx={8} fill="#2C3E34" stroke="#8A6A40" strokeWidth={14} />
    <text x={960} y={300} textAnchor="middle" fontFamily="cursive" fontSize={80} fill="#EDEDE0" opacity={0.85}>
      LUNCH MONEY
    </text>
    <Me look={TEACHER} x={1560} floor={820} s={1.1} yaw={-0.4} face="shock" t={t} rim="rimL" armL={{ a: 70, b: 40 }} />
    <g transform="translate(1440 580)">
      <rect x={-50} y={-20} width={100} height={50} rx={6} fill="#C9940A" stroke={INK} strokeWidth={5} />
      <rect x={-12} y={-4} width={24} height={14} fill="#6E4E16" />
    </g>
    {[BANKER_A, KID_B, KID_C, BANKER_C, BOY].map((l, i) => (
      <Me key={i} look={l} x={260 + i * 240} floor={840 + (i % 2) * 40} s={0.85} yaw={0.5} face="happy" t={t + i * 6} rim="rimR" armR={{ a: 150 + Math.sin(t / 3 + i) * 12, b: 6 }} />
    ))}
  </Cam>
);

// ---------- B43: two vaults side by side: a big full one, a small half-empty one with a cheerful sign ----------
export const B43: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b43" wall="#2E3038" floorY={880} light={[960, 500, 900]} />
    <Vault x={560} y={880} s={1.5} open={1} />
    <GoldBars x={560} y={870} n={10} s={1.0} />
    <Vault x={1400} y={880} s={0.9} open={1} />
    <GoldBars x={1400} y={870} n={2} s={0.7} />
    <g transform={`translate(1400 330) rotate(${Math.sin(t / 10) * 3})`}>
      <rect x={-210} y={-50} width={420} height={100} rx={12} fill="#FFF3A0" stroke={INK} strokeWidth={5} />
      <text y={14} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={42} fill="#B03A3A">
        HIGHER INTEREST!
      </text>
    </g>
    <Tag x={560} y={130} t={t - 6} text="BANKS" w={300} />
    <Tag x={1400} y={130} t={t - 14} text="TRUSTS" w={320} />
  </Cam>
);

// ---------- B44: a shuttered bank, a crowd standing in the street ----------
export const B44: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={1200} y={600} z={1.1} z1={1.2}>
    <Street t={t + 40} id="b44" queue={12} shutter={clamp(t / 20)} sign="TRUST CO." lit={0.4} />
  </Cam>
);

// ---------- B45: dominoes, a hand stopping the chain ----------
export const B45: React.FC<ShotProps> = ({ t, len }) => {
  const k = clamp((t - 26) / 14);
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
      <Stage id="b45" wall="#2A2438" floorY={820} light={[960, 500, 900]} />
      <Dominoes x={260} y={820} n={9} t={t} stopAt={6} gap={150} />
      <Hand x={1010} y={lerp(240, 590, easeOut(k))} rot={0} len={700} s={1.5} />
      <Tag x={960} y={150} t={t - 30} text="STOP" mark="check" markT={6} w={260} />
    </Cam>
  );
};

// ---------- B47: a trading floor, a city hall clock, stacks of money moving ----------
export const B47: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
    <Stage id="b47" wall="#46384F" floorY={840} light={[960, 400, 900]} />
    <Clock x={960} y={260} r={130} t={t} speed={5} />
    {[0, 1, 2, 3, 4, 5, 6].map((i) => (
      <Me key={i} look={[BANKER_A, BANKER_B, BANKER_C][i % 3]} x={200 + i * 240} floor={860 + (i % 2) * 40} s={0.8} yaw={i < 3 ? 0.3 : -0.3} face={i % 2 ? 'shock' : 'happy'} t={t + i * 5} armR={{ a: 140 + Math.sin(t / 3 + i) * 18, b: 8 }} armL={{ a: 130 + Math.cos(t / 3 + i) * 18, b: 8 }} rim={i < 3 ? 'rimR' : 'rimL'} />
    ))}
    {[0, 1, 2, 3].map((i) => {
      const k = ((t / 40 + i / 4) % 1);
      return <Bill key={i} x={lerp(200, 1700, k)} y={520 - Math.sin(k * Math.PI) * 90} s={0.5} rot={Math.sin(k * 8) * 12} />;
    })}
  </Cam>
);

// ---------- B50: a long table of frowning bankers, each one looking at the clock; Morgan with solitaire ----------
export const B50: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Study t={t + 90} id="b50" veil={0.3} />
    <Clock x={1200} y={240} r={70} t={t} speed={7} />
    {[0, 1, 2, 3].map((i) => (
      <Me key={i} look={[BANKER_A, BANKER_B, BANKER_C, BANKER_A][i]} x={[480, 680, 1280, 1480][i]} floor={900} s={0.95} yaw={i < 2 ? 0.45 : -0.45} face="worried" t={t + i * 8} rim={i < 2 ? 'rimR' : 'rimL'} armR={{ a: 20, b: 80 }} />
    ))}
    <Me look={MORGAN} x={980} floor={870} s={1.0} yaw={0.1} face="smug" t={t} />
    <Desk x0={560} x1={1360} y={700} laptop={false} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={800 + i * 44} y={668} width={34} height={48} rx={4} fill={i % 2 ? '#7A2A38' : '#E8DFC8'} stroke={INK} strokeWidth={2} transform={`rotate(${(i - 1.5) * 3} ${817 + i * 44} 692)`} />)}
  </Cam>
);

// ---------- B52: a telegram, a president's desk, a stamped APPROVED ----------
export const B52: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b52" wall="#46384F" floorY={860} light={[960, 400, 800]} />
    <Flag x={420} y={860} s={1.3} t={t} />
    <Me look={ROOSEVELT} x={1000} floor={850} s={1.15} yaw={-0.1} face="smug" t={t} />
    <rect x={500} y={700} width={1000} height={70} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={540} y={770} width={90} height={320} fill="#4A3430" />
    <rect x={1370} y={770} width={90} height={320} fill="#4A3430" />
    <Telegram x={700} y={620} s={0.8} text="BUY TC&I?" rot={-5} />
    <Stamp x={1180} y={640} t={t - 14} text="APPROVED" size={64} color="#2F6E69" rot={-8} />
  </Cam>
);

// ---------- B54: Morgan huge, standing over a tiny city ----------
export const B54: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.06}>
    <Stage id="b54" kind="dusk" floorY={900} light={[960, 700, 900]} />
    {Array.from({ length: 22 }).map((_, i) => {
      const h = 100 + rnd(2, i) * 170;
      const w = 54 + rnd(3, i) * 40;
      return (
        <g key={i}>
          <rect x={80 + i * 80} y={900 - h} width={w} height={h} fill="#2A2438" stroke={INK} strokeWidth={3} />
          {[0, 1, 2, 3].map((r) => <rect key={r} x={90 + i * 80} y={910 - h + r * 36} width={12} height={16} fill={rnd(i, r) > 0.5 ? '#FFD27A' : '#14101C'} />)}
        </g>
      );
    })}
    <Me look={MORGAN} x={960} floor={1500} s={3.0} yaw={0} face="smug" t={t} idle={0.3} shadow={0} armR={{ a: 40, b: 60 }} armL={{ a: 40, b: 60 }} />
  </Cam>
);

// ---------- B55: a fireman with a moustache, a hose, and a SOLD sign on the building next door ----------
export const B55: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b55" kind="dusk" floorY={860} light={[1300, 700, 800]} />
    <rect x={1060} y={260} width={380} height={600} fill="#4A3A4E" stroke={INK} strokeWidth={5} />
    {[0, 1, 2].map((r) => [0, 1].map((c) => <rect key={`${r}${c}`} x={1100 + c * 160} y={320 + r * 160} width={100} height={110} fill={rnd(r, c) > 0.4 ? '#FF8A3D' : '#14101C'} stroke={INK} strokeWidth={3} />))}
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M ${1130 + i * 80} 270 q ${-20 + Math.sin(t / 3 + i) * 14} -60 ${10 + Math.sin(t / 4 + i) * 10} -120 q 40 40 20 120 Z`} fill="#FF8A3D" stroke={INK} strokeWidth={3} />)}
    <rect x={1460} y={420} width={420} height={440} fill="#3A3448" stroke={INK} strokeWidth={5} />
    <g transform={`translate(1670 520) rotate(${Math.sin(t / 10) * 4})`}>
      <rect x={-120} y={-44} width={240} height={88} rx={6} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
      <text y={20} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={64} fill="#B03A3A">
        SOLD
      </text>
    </g>
    <Me look={MORGAN} x={500} floor={870} s={1.15} yaw={0.6} face="smug" t={t} hat="fire" armR={{ a: 100, b: 10 }} />
    <path d="M 640 590 Q 760 540 900 470" stroke="#8FC0E8" strokeWidth={22} fill="none" strokeLinecap="round" strokeDasharray="30 14" strokeDashoffset={-t * 6} />
  </Cam>
);

// ---------- B56: a ship's bow, a champagne bottle, a crowd ----------
export const B56: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b56" kind="dusk" floorY={860} light={[700, 700, 800]} />
    <Ship x={1180} y={780} s={1.7} t={t} />
    {[0, 1, 2, 3, 4, 5, 6].map((i) => <Person key={i} x={120 + i * 130} y={900 + (i % 2) * 24} s={1.1} seed={i + 4} t={t} hat={(['top', 'bowler', 'flat', 'bonnet'] as const)[i % 4]} coat="#2A2438" wave={i % 3 === 0 ? 0.6 : 0} />)}
    <g transform={`translate(${lerp(640, 800, clamp(t / 20))} ${lerp(560, 520, clamp(t / 20))}) rotate(${-40 + clamp(t / 20) * 30})`}>
      <rect x={-12} y={-70} width={24} height={110} rx={8} fill="#2E6A3A" stroke={INK} strokeWidth={4} />
      <rect x={-6} y={-96} width={12} height={34} fill="#2E6A3A" stroke={INK} strokeWidth={4} />
    </g>
    {t > 24 ? <Sparkle x={820} y={520} t={t - 24} s={1.4} /> : null}
  </Cam>
);

// ---------- B57: an org chart: Morgan, IMM, White Star, a ship, each arrow a little smaller ----------
export const B57: React.FC<ShotProps> = ({ t, len }) => {
  const box = (x: number, label: string, i: number) => (
    <g transform={`translate(${x} 540) scale(${pop(t, i * 10, 9)})`}>
      <rect x={-140} y={-70} width={280} height={140} rx={14} fill="#1B2A44" stroke="#F6EFE3" strokeWidth={5} />
      <text y={14} textAnchor="middle" fontFamily={FONT.ui} fontSize={36} fill="#F6EFE3">
        {label}
      </text>
    </g>
  );
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.05]])}) translate(-960 -540)`}>
      <Schematic t={t} id="sch57" />
      {box(300, 'J.P. MORGAN', 0)}
      {box(740, 'IMM', 1)}
      {box(1180, 'WHITE STAR', 2)}
      <g transform={`translate(1640 540) scale(${pop(t, 30, 9)})`}>
        <Ship x={0} y={30} s={0.4} t={t} />
      </g>
      <DrawOn d="M 450 540 L 590 540" t={t - 6} dur={8} width={6} />
      <DrawOn d="M 890 540 L 1030 540" t={t - 16} dur={8} width={5} />
      <DrawOn d="M 1330 540 L 1450 540" t={t - 26} dur={8} width={4} />
      <SchLabel x={960} y={820} t={t - 34} text="OWNED BY OWNED BY OWNED BY" size={34} color="#7E8DA6" anchor="middle" />
    </g>
  );
};

// ---------- B58: a ticket, an envelope marked CANCELLED, a station clock ----------
export const B58: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
    <Stage id="b58" wall="#46384F" floorY={900} light={[960, 460, 800]} />
    <Clock x={1480} y={280} r={150} t={t} speed={8} />
    <rect x={300} y={620} width={1320} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <Ticket x={620} y={560} s={1.5} rot={-6} />
    <g transform="translate(1080 540) rotate(5)">
      <rect x={-170} y={-100} width={340} height={200} fill="#F1E8CC" stroke={INK} strokeWidth={5} />
      <path d="M -170 -100 L 0 20 L 170 -100" stroke={INK} strokeWidth={5} fill="none" />
    </g>
    <Stamp x={1090} y={560} t={t - 14} text="CANCELLED" size={60} rot={-12} />
  </Cam>
);

// ---------- B59: Morgan at the edge of a crowd, looking away ----------
export const B59: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={900} y={600} z={1.0} z1={1.08}>
    <Stage id="b59" kind="dusk" floorY={880} light={[700, 700, 800]} />
    {[0, 1, 2, 3, 4, 5].map((i) => <Person key={i} x={180 + i * 150} y={930 + (i % 2) * 26} s={1.2} seed={i + 12} t={t} hat={(['top', 'bowler', 'flat'] as const)[i % 3]} coat={['#2A2438', '#3A2E3C', '#262B3C'][i % 3]} wave={i % 2 ? 0.5 : 0} />)}
    <Me look={MORGAN} x={1400} floor={900} s={1.2} yaw={-0.9} face="neutral" t={t} rim="rimL" />
  </Cam>
);

// ---------- B60: a congressional chamber, a calendar page flipping to 1908 ----------
const Chamber: React.FC<{ id: string; t: number; lamps?: boolean }> = ({ id, t, lamps = false }) => (
  <g>
    <Stage id={id} wall="#3A2F48" floorY={760} light={[960, 300, 900]} />
    <rect x={200} y={180} width={1520} height={240} fill="#4A3A4E" stroke={INK} strokeWidth={5} />
    {Array.from({ length: 8 }).map((_, i) => <rect key={i} x={240 + i * 180} y={200} width={26} height={200} fill="#6A5F78" stroke={INK} strokeWidth={3} />)}
    {[0, 1, 2].map((r) => Array.from({ length: 8 }).map((__, c) => (
      <g key={`${r}${c}`}>
        <rect x={200 + c * 190 + r * 24} y={560 + r * 100} width={150} height={44} fill="#6B4B42" stroke={INK} strokeWidth={4} />
        <circle cx={275 + c * 190 + r * 24} cy={528 + r * 100} r={22} fill={['#CDB394', '#8F6A50', '#E6CDB4'][(c + r) % 3]} stroke={INK} strokeWidth={3} />
      </g>
    )))}
    {lamps ? [0, 1, 2, 3].map((i) => <Glow key={i} x={420 + i * 360} y={420} r={300} kind="warm" o={0.6 + 0.1 * Math.sin(t / 6 + i)} />) : null}
  </g>
);
export const B60: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.06}>
    <Chamber id="b60" t={t} />
    <Calendar x={960} y={440} s={1.3} month="YEAR" day={t > 22 ? '1908' : '1907'} flip={t > 18 && t < 24 ? (t - 18) / 6 : 0} />
  </Cam>
);

// ---------- B61: a train at night, men in hunting coats carrying no guns ----------
export const B61: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b61" kind="night" floorY={860} />
    <Locomotive x={lerp(300, 700, clamp(t / len))} y={840} s={0.9} t={t} color="#4A2A3A" />
    <rect x={-400} y={840} width={2720} height={400} fill="#1A1624" />
    {[0, 1, 2, 3].map((i) => (
      <Me key={i} look={{ ...BANKERS_COAT[i % 3] }} x={1000 + i * 220} floor={940} s={0.9} yaw={-0.4} face="smug" t={t + i * 7} hat="bowler" rim="rimL" />
    ))}
    <Tag x={1400} y={250} t={t - 8} text="GUNS" mark="x" markT={10} w={240} />
    <Tag x={1000} y={250} t={t - 16} text="DUCK HUNT?" w={400} />
  </Cam>
);
const BANKERS_COAT = [
  { ...BANKER_A, jacket: '#6A5A3A', jacketShade: '#54482E' },
  { ...BANKER_B, jacket: '#5A4A3A', jacketShade: '#483A2E' },
  { ...BANKER_C, jacket: '#4A5A4A', jacketShade: '#3A483A' },
];

// ---------- B62: a draft marked PLAN, then a red NO ----------
export const B62: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
    <Stage id="b62" kind="paper" floorY={1100} />
    <g transform="rotate(-2 960 540)">
      <rect x={560} y={140} width={800} height={800} fill="#FBF6E6" stroke={INK} strokeWidth={5} />
      <text x={960} y={260} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={64} fill={INK}>
        THE ALDRICH PLAN
      </text>
      {Array.from({ length: 10 }).map((_, i) => <rect key={i} x={620} y={320 + i * 44} width={680 - ((i * 71) % 220)} height={10} rx={4} fill="#8A8294" opacity={0.7} />)}
      <Stamp x={960} y={540} t={t - 6} text="PLAN" size={110} color="#2F6E69" rot={-6} />
      <Stamp x={960} y={760} t={t - 28} text="NO" size={190} color="#C0392B" rot={-10} />
    </g>
  </Cam>
);

// ---------- B63: an old man in a big chair, a row of congressmen in front ----------
export const B63: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
    <Stage id="b63" wall="#3A2F48" floorY={840} light={[960, 300, 900]} />
    <rect x={280} y={280} width={1360} height={170} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    {[0, 1, 2, 3, 4].map((i) => (
      <Me key={i} look={[BANKER_A, BANKER_B, BANKER_C, LAWYER, BANKER_A][i]} x={400 + i * 280} floor={450} s={0.55} yaw={0} face={i === 2 ? 'worried' : 'neutral'} t={t + i * 6} />
    ))}
    <Me look={LAWYER} x={420} floor={880} s={1.0} yaw={0.5} face="smug" t={t} rim="rimR" armR={{ a: 110, b: 10 }} pose={{ handR: 'point' }} />
    <rect x={1060} y={720} width={420} height={50} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <Me look={MORGAN} x={1270} floor={880} s={1.0} yaw={-0.2} face="neutral" t={t} rim="rimL" tilt={-3} />
    <rect x={1060} y={770} width={420} height={110} fill="#4A3430" />
  </Cam>
);

// ---------- B64: a gold bar on a table, a spotlight ----------
export const B64: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.15}>
    <rect x={-400} y={-400} width={2720} height={1900} fill="#0E0C16" />
    <polygon points="760,-200 1160,-200 1500,900 420,900" fill="#FFE9B0" opacity={0.2} />
    <ellipse cx={960} cy={860} rx={460} ry={50} fill="#FFE9B0" opacity={0.25} />
    <rect x={460} y={800} width={1000} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <GoldBars x={960} y={790} n={1} s={3.6} />
    <Sparkle x={1120} y={600} t={t} s={1.3} />
  </Cam>
);

// ---------- B65: a web of threads between portraits, all joined at one point ----------
export const B65: React.FC<ShotProps> = ({ t, len }) => {
  const ps: [number, number][] = [[260, 220], [620, 160], [1300, 160], [1660, 220], [220, 720], [560, 820], [1360, 820], [1700, 720]];
  return (
    <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.06}>
      <Stage id="b65" wall="#2A2438" floorY={1100} light={[960, 520, 900]} />
      <Web cx={960} cy={500} pts={ps} t={t} />
      {ps.map(([x, y], i) => <Portrait key={i} x={x} y={y} s={1.0 + 0.1 * Math.sin(t / 9 + i)} hair={['#2A1C18', '#8E8A84', '#4A3426', '#1A1416'][i % 4]} skin={['#E0BFA8', '#CDB394', '#8F6A50', '#E6CDB4'][i % 4]} stache={i % 3 === 0 ? '#2A1C18' : undefined} />)}
      <Tag x={960} y={540} t={t - 20} text="MORGAN" w={300} />
    </Cam>
  );
};

// ---------- B66: a train of mourners, flags at half-staff, the exchange quiet ----------
export const B66: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.06}>
    <Stage id="b66" kind="dusk" floorY={860} light={[960, 700, 900]} />
    <Columns id="b66" x={960} y={860} w={900} h={620} n={6} sign="STOCK EXCHANGE" />
    <Flag x={300} y={860} s={1.3} t={t} />
    <Flag x={1620} y={860} s={1.3} t={t + 9} />
    {Array.from({ length: 10 }).map((_, i) => <Person key={i} x={lerp(-100, 2000, ((t / 200 + i / 10) % 1))} y={960 + (i % 2) * 20} s={1.0} seed={i + 40} t={t} hat={(['top', 'bowler'] as const)[i % 2]} coat="#14101C" />)}
  </Cam>
);

// ---------- B67: a quick montage: railroad, bulb, steel mill, vault, library, each in a card ----------
export const B67: React.FC<ShotProps> = ({ t, len }) => {
  const cards: [string, React.ReactNode][] = [
    ['RAILROADS', <Locomotive key="a" x={0} y={110} s={0.4} t={t} />],
    ['LIGHTS', <Bulb key="b" x={0} y={110} s={0.6} face="smile" />],
    ['STEEL', <Factory key="c" x={0} y={130} s={0.6} t={t} />],
    ['GOLD', <Vault key="d" x={0} y={140} s={0.5} open={1} />],
    ['BOOKS', <Spines key="e" x={-110} y={-40} w={220} h={190} seed={7} rows={3} />],
  ];
  return (
    <g>
      <Stage id="b67" wall="#2A2438" floorY={1100} light={[960, 540, 900]} />
      {cards.map(([label, icon], i) => (
        <g key={label} transform={`translate(${210 + i * 375} 540) scale(${pop(t, i * 8, 9)})`}>
          <rect x={-170} y={-260} width={340} height={520} rx={18} fill="#F4EEE0" stroke={INK} strokeWidth={6} />
          <g transform="translate(0 20)">{icon}</g>
          <text y={-190} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={42} fill={INK}>
            {label}
          </text>
        </g>
      ))}
    </g>
  );
};

// ---------- B68: a Congress chamber, lamps lit ----------
export const B68: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
    <Chamber id="b68" t={t} lamps />
  </Cam>
);

// ---------- B69: two lawmakers at a desk, a map of the country with twelve dots ----------
export const B69: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
    <Stage id="b69" wall="#46384F" floorY={840} light={[960, 400, 800]} />
    <path d="M 1000 250 Q 1180 210 1400 240 Q 1640 230 1760 330 Q 1790 450 1700 540 Q 1520 600 1340 580 Q 1180 640 1040 590 Q 940 460 1000 250 Z" fill="#D8C79B" stroke="#8A7650" strokeWidth={6} />
    {Array.from({ length: 12 }).map((_, i) => {
      const x = 1060 + (i % 4) * 190 + (Math.floor(i / 4) % 2) * 40;
      const y = 320 + Math.floor(i / 4) * 100;
      return <circle key={i} cx={x} cy={y} r={14 * pop(t, 6 + i * 3, 7)} fill="#C0392B" stroke={INK} strokeWidth={4} />;
    })}
    <Me look={LAWYER} x={440} floor={850} s={1.1} yaw={0.4} face="happy" t={t} rim="rimR" />
    <Me look={BANKER_C} x={760} floor={850} s={1.1} yaw={0.2} face="neutral" t={t + 8} rim="rimR" />
    <rect x={300} y={720} width={620} height={60} fill="#6B4B42" stroke={INK} strokeWidth={4} />
    <rect x={340} y={780} width={80} height={300} fill="#4A3430" />
    <rect x={800} y={780} width={80} height={300} fill="#4A3430" />
    <Ledger x={610} y={715} s={0.7} />
    <Tag x={620} y={140} t={t - 6} text="GLASS + OWEN" w={500} />
  </Cam>
);

// ---------- B72: a cafeteria; a big glass jar labelled EMERGENCY; a kid takes a coin and writes it down ----------
export const B72: React.FC<ShotProps> = ({ t, len }) => {
  const k = clamp((t - 8) / 22);
  return (
    <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
      <Stage id="b72" kind="paper" floorY={820} />
      <rect x={-400} y={680} width={2720} height={50} fill="#9AA4B6" stroke={INK} strokeWidth={4} />
      <Jar x={700} y={680} s={2.0} coins={16} label="EMERGENCY" />
      <Me look={BOY} x={1280} floor={820} s={1.0} yaw={-0.6} face="happy" t={t} armL={{ a: 90, b: 20 }} rim="rimL" />
      {k > 0 && k < 1 ? <Coin x={lerp(760, 1180, k)} y={400 - Math.sin(k * Math.PI) * 130} r={30} /> : null}
      <Ledger x={1600} y={660} s={1.0} rot={-4} />
      <path d={`M 1540 640 L ${1540 + 120 * clamp((t - 30) / 10)} 640`} stroke="#B03A3A" strokeWidth={6} strokeLinecap="round" />
    </Cam>
  );
};

// ---------- B73: the lit window of a columned building, a quiet street in front ----------
export const B73: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="b73" kind="dusk" floorY={860} light={[960, 700, 900]} />
    <Columns id="b73" x={960} y={860} w={1000} h={640} n={7} lit={1} />
    <Person x={420} y={960} s={1.2} seed={61} t={t} hat="top" coat="#2A2438" />
    <Person x={1520} y={980} s={1.3} seed={62} t={t} hat="bowler" coat="#3A2E3C" />
  </Cam>
);

// ---------- B74: Morgan's desk, the pendant light turning off ----------
export const B74: React.FC<ShotProps> = ({ t, len }) => {
  const dark = clamp((t - 18) / 14);
  return (
    <Cam t={t} len={len} x={980} y={560} z={1.0} z1={1.1}>
      <Study t={t + 40} id="b74" veil={0.3 + 0.4 * dark} />
      <Me look={MORGAN} x={960} floor={850} s={1.0} yaw={0.3} face="neutral" t={t} />
      <Desk x0={560} x1={1360} y={700} laptop={false} />
      <rect x={-400} y={-400} width={2720} height={1900} fill="#06050A" opacity={0.7 * dark} />
    </Cam>
  );
};

// ---------- B75: the library doors, a sign reading OPEN TO THE PUBLIC ----------
export const B75: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="b75" kind="dusk" floorY={860} light={[960, 700, 900]} />
    <Columns id="b75" x={960} y={860} w={760} h={560} n={4} lit={1} />
    <g transform={`translate(1340 760) rotate(${Math.sin(t / 12) * 2})`}>
      <rect x={-6} y={-10} width={12} height={110} fill="#6B4B42" stroke={INK} strokeWidth={4} />
      <rect x={-170} y={-130} width={340} height={130} rx={10} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
      <text y={-80} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={40} fill="#2F6E69">
        OPEN TO
      </text>
      <text y={-34} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={40} fill="#2F6E69">
        THE PUBLIC
      </text>
    </g>
    {[0, 1, 2, 3].map((i) => <Person key={i} x={lerp(100 + i * 160, 700 + i * 60, clamp(t / len))} y={940 + (i % 2) * 22} s={1.1} seed={i + 70} t={t} hat={(['bowler', 'bonnet', 'flat', 'top'] as const)[i]} coat={['#3A2E3C', '#262B3C', '#2A2438', '#42323A'][i]} />)}
  </Cam>
);

// ---------- B76: a lemonade stand, a coin, a question mark ----------
export const B76: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.12}>
    <Stage id="b76" kind="paper" floorY={800} />
    <LemonadeStand x={960} y={800} s={1.7} t={t} />
    <Coin x={960} y={190 + Math.sin(t / 10) * 14} r={60} />
    <text x={1400} y={500} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={380} fill="#B03A3A" stroke={INK} strokeWidth={8} paintOrder="stroke" transform={`rotate(${Math.sin(t / 14) * 5} 1400 400) scale(${pop(t, 6, 10)})`} style={{ transformOrigin: '1400px 400px' }}>
      ?
    </text>
  </Cam>
);
