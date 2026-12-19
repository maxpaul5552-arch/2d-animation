import React from 'react';
import { ShotProps, kf, clamp, lerp, easeOut, backOut, Glow, Dust, FloatLabel, Sparkle, FONT, rnd } from '../../engine';
import { Stage, Coin, Calendar, Ledger, Columns, Stamp, Flag, Portrait, LemonadeStand, INK, Bill } from '../../engine/props2';
import { Me, Cam, CZ, CZ_KID, SHOPPER_A, SHOPPER_B, GUARD, THIEF, BANKER_A, BANKER_B, BANKER_C, TENG, KID_C } from './cast';
import { Token, RaceBars, Mall, Magnifier, Eyes, Courthouse, PrisonGate, Seesaw, PaperSign, Skyline, Tag } from './props';

// Chapters 4 to 8: the arcade token, growth, the missing guards, FTX, the plea, the sentence.
const pop = (t: number, from: number, dur = 8) => backOut(clamp((t - from) / dur));

// C21: an arcade, a kid holding a handful of tokens, a "20% OFF" sign
export const C21: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={590} z={1.0} z1={1.1}>
    <Stage id="c21" wall="#2E2448" floor="#1E1830" floorY={820} light={[960, 380, 900]} />
    {[300, 560, 1360, 1620].map((x, i) => (
      <g key={x} transform={`translate(${x} 820)`}>
        <rect x={-90} y={-420} width={180} height={420} rx={14} fill={['#B03A3A', '#2F6E69', '#6A4A9A', '#C9940A'][i]} stroke={INK} strokeWidth={5} />
        <rect x={-66} y={-380} width={132} height={150} fill="#14203A" stroke={INK} strokeWidth={4} />
        <circle cx={-30} cy={-200} r={16} fill="#E9C46A" stroke={INK} strokeWidth={3} />
        <circle cx={30} cy={-200} r={16} fill="#8FD3F4" stroke={INK} strokeWidth={3} />
        <Glow x={0} y={-300} r={170} kind="warm" o={0.35} />
      </g>
    ))}
    <Me look={KID_C} x={900} floor={860} s={0.9} yaw={0.3} face="happy" t={t} armR={{ a: 70, b: 0 }} />
    {[0, 1, 2, 3, 4].map((i) => <Token key={i} x={1010 + (i % 3) * 34} y={640 - Math.floor(i / 3) * 36} r={24} />)}
    <PaperSign x={1300} y={330} s={1.1} text="20% OFF|WITH TOKENS" rot={-3} color="#B03A3A" />
  </Cam>
);

// C22: a bar chart, one small bar races past all the others
export const C22: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={1000} y={560} z={1.0} z1={1.1}>
    <Stage id="c22" kind="paper" floorY={900} />
    <RaceBars x={480} y={820} t={t} />
    <FloatLabel x={1100} y={300} t={t - 40} text="#1" size={120} />
    <Tag x={930} y={190} t={t - 8} text="BIGGEST BY VOLUME" w={520} />
  </Cam>
);

// C23: a line of people with phones, queuing at a glowing booth
export const C23: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={590} z={1.0} z1={1.1}>
    <Stage id="c23" kind="night" floorY={820} />
    <rect x={1280} y={430} width={420} height={390} fill="#F2B93B" stroke={INK} strokeWidth={6} />
    <rect x={1260} y={400} width={460} height={44} fill="#B03A3A" stroke={INK} strokeWidth={6} />
    <Token x={1490} y={560} r={80} letter="B" />
    <Glow x={1490} y={560} r={420} kind="warm" o={0.7} />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <g key={i}>
        <Me look={[SHOPPER_A, SHOPPER_B, BANKER_A, BANKER_B, BANKER_C, KID_C][i]} x={1160 - i * 190} floor={860} s={0.7} yaw={0.6} face="happy" t={t + i * 6} armR={{ a: 70, b: 30 }} />
        <rect x={1160 - i * 190 + 28} y={690 - (i % 2) * 8} width={24} height={40} rx={4} fill="#8FD3F4" stroke={INK} strokeWidth={3} />
      </g>
    ))}
  </Cam>
);

// C24: a nightclub with a long line, a bouncer with a clipboard, a second door with no bouncer
export const C24: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c24" kind="night" floorY={840} />
    <rect x={560} y={260} width={800} height={580} fill="#3A2A5A" stroke={INK} strokeWidth={6} />
    <rect x={560} y={260} width={800} height={70} fill="#E8505B" stroke={INK} strokeWidth={6} />
    <text x={960} y={312} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={50} letterSpacing={14} fill="#fff">CLUB</text>
    <rect x={620} y={520} width={160} height={320} fill="#FFC56A" stroke={INK} strokeWidth={5} />
    <rect x={1140} y={520} width={160} height={320} fill="#FFC56A" stroke={INK} strokeWidth={5} />
    <Glow x={700} y={680} r={300} kind="warm" o={0.6} />
    <Glow x={1220} y={680} r={300} kind="warm" o={0.6} />
    <Me look={GUARD} x={470} floor={860} s={0.85} yaw={0.4} face="neutral" t={t} />
    <rect x={500} y={650} width={50} height={64} fill="#F4EEE0" stroke={INK} strokeWidth={4} />
    {[0, 1, 2, 3, 4].map((i) => <Me key={i} look={[SHOPPER_A, SHOPPER_B, BANKER_A, BANKER_C, KID_C][i]} x={380 - i * 90} floor={860} s={0.6} yaw={0.6} face="neutral" t={t + i * 5} />)}
    {[0, 1, 2].map((i) => <Me key={`r${i}`} look={[SHOPPER_B, BANKER_B, KID_C][i]} x={1480 + i * 110} floor={860} s={0.6} yaw={-0.6} face="happy" t={t + i * 7} />)}
    <Tag x={700} y={180} t={t - 6} text="CHECK ID" w={260} />
    <Tag x={1220} y={180} t={t - 12} text="NO ONE HERE" w={320} />
  </Cam>
);

// C25: a magnifying glass over a ledger, a red flag on one transaction
export const C25: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.15}>
    <Stage id="c25" kind="paper" floorY={900} />
    <Ledger x={960} y={640} s={3.6} rot={0} />
    <g transform="translate(1080 520)">
      <rect x={-130} y={-14} width={250} height={28} fill="#E8505B" opacity={0.35} />
      <path d="M 150 -12 L 150 -90 L 220 -70 L 150 -50" fill="#E8505B" stroke={INK} strokeWidth={4} />
    </g>
    <Magnifier x={lerp(820, 1040, clamp(t / 30))} y={560} s={1.4} rot={-8} />
  </Cam>
);

// C26: two storefronts side by side, one with a small flag
export const C26: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c26" kind="dusk" floorY={840} light={[960, 600, 700]} />
    {[0, 1].map((i) => (
      <g key={i} transform={`translate(${520 + i * 880} 840)`}>
        <rect x={-300} y={-440} width={600} height={440} fill={i ? '#5A6A8A' : '#5A5068'} stroke={INK} strokeWidth={6} />
        <rect x={-320} y={-470} width={640} height={44} fill="#3E3650" stroke={INK} strokeWidth={5} />
        <Token x={0} y={-340} r={56} letter="B" />
        <rect x={-70} y={-220} width={140} height={220} fill="#FFC56A" stroke={INK} strokeWidth={5} />
        {i ? <text y={-400} x={150} fontFamily={FONT.title} fontWeight={700} fontSize={56} fill="#fff" stroke={INK} strokeWidth={5} paintOrder="stroke">.US</text> : null}
      </g>
    ))}
    <Flag x={1380} y={380} s={0.9} t={t} />
  </Cam>
);

// C27: a courtroom stamp reading ADMITTED on a stack of papers
export const C27: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.12}>
    <Stage id="c27" wall="#3A2F48" floorY={800} light={[960, 400, 800]} />
    {[0, 1, 2, 3, 4].map((i) => <rect key={i} x={620 + (i % 2) * 8} y={560 - i * 24} width={680} height={380 - i * 20} fill="#F4EEE0" stroke={INK} strokeWidth={4} transform={`rotate(${(i - 2) * 1.6} 960 700)`} />)}
    {[0, 1, 2, 3, 4, 5].map((i) => <rect key={`l${i}`} x={680} y={420 + i * 42} width={420 - (i % 3) * 70} height={10} fill="#8A8294" />)}
    <Stamp x={1000} y={520} t={t - 14} text="ADMITTED" size={96} rot={-10} />
  </Cam>
);

// C28: a glass tower with a crack running up its side
export const C28: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.1}>
    <Stage id="c28" kind="dusk" floorY={900} light={[960, 700, 700]} />
    <rect x={720} y={100} width={480} height={800} fill="#BFE3F2" stroke={INK} strokeWidth={6} opacity={0.8} />
    {Array.from({ length: 8 }).map((_, r) => [0, 1, 2].map((c) => <rect key={`${r}${c}`} x={750 + c * 150} y={130 + r * 96} width={130} height={76} fill="#8FB8D6" stroke={INK} strokeWidth={3} opacity={0.75} />))}
    <path d="M 860 900 L 900 780 L 850 700 L 930 600 L 890 480 L 960 380 L 930 260" stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={900} strokeDashoffset={900 * (1 - clamp((t - 6) / 24))} />
    <Tag x={960} y={60} t={t - 4} text="NOVEMBER 2022" w={400} />
  </Cam>
);

// C29: two buildings joined by a bridge, a pile of tokens in the second building
export const C29: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c29" kind="dusk" floorY={880} light={[960, 700, 700]} />
    <rect x={380} y={300} width={400} height={580} fill="#5A6A8A" stroke={INK} strokeWidth={6} />
    <rect x={1140} y={400} width={400} height={480} fill="#6A5A7A" stroke={INK} strokeWidth={6} />
    <rect x={780} y={560} width={360} height={46} fill="#8A94A8" stroke={INK} strokeWidth={5} />
    <text x={580} y={420} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={54} fill="#fff">FTX</text>
    <text x={1340} y={520} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill="#fff">SISTER FIRM</text>
    {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => <Token key={i} x={1220 + (i % 5) * 62 + (Math.floor(i / 5) ? 30 : 0)} y={840 - Math.floor(i / 5) * 56} r={28} letter="F" c="#8A6AD8" />)}
  </Cam>
);

// C30: a queue outside a glass tower, hands reaching for coins; a tiny portrait on the wall
export const C30: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c30" kind="dusk" floorY={860} light={[1400, 700, 700]} />
    <rect x={1060} y={160} width={560} height={700} fill="#BFE3F2" stroke={INK} strokeWidth={6} opacity={0.8} />
    <path d="M 1200 860 L 1240 740 L 1190 660 L 1270 560" stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" />
    <Portrait x={300} y={300} s={0.7} stache="#F1EEE6" skin="#E0BFA8" hair="#F1EEE6" />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <g key={i}>
        <Me look={[SHOPPER_A, SHOPPER_B, BANKER_A, BANKER_B, BANKER_C, KID_C][i]} x={960 - i * 130} floor={880} s={0.7} yaw={0.7} face="worried" t={t + i * 5} armR={{ a: 100, b: 10 }} />
        <Coin x={1000 - i * 130 + (t % 24) * 0} y={560 - Math.sin(t / 6 + i) * 10} r={22} />
      </g>
    ))}
  </Cam>
);

// C31: a pile of paper labelled ALLEGATION with a question mark, a scale tilted
export const C31: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c31" wall="#3A2F48" floorY={820} light={[960, 400, 800]} />
    {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={380 + (i % 3) * 8} y={760 - i * 26} width={440} height={30} fill="#F4EEE0" stroke={INK} strokeWidth={4} transform={`rotate(${(i - 3) * 2} 600 760)`} />)}
    <text x={600} y={500} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={64} fill="#B03A3A" transform="rotate(-6 600 500)">ALLEGATION</text>
    <text x={620} y={420} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={150} fill="#E9C46A" stroke={INK} strokeWidth={6} paintOrder="stroke" opacity={pop(t, 12, 10)}>?</text>
    <g transform="translate(1320 820)">
      <rect x={-10} y={-420} width={20} height={420} fill="#8A94A8" stroke={INK} strokeWidth={4} />
      <rect x={-120} y={0} width={240} height={26} rx={8} fill="#6A7488" stroke={INK} strokeWidth={5} />
      <g transform="translate(0 -420) rotate(-9)">
        <rect x={-300} y={-10} width={600} height={20} rx={8} fill="#C9940A" stroke={INK} strokeWidth={4} />
        <path d="M -300 10 L -340 120 L -260 120 Z M 300 10 L 260 120 L 340 120 Z" fill="none" stroke={INK} strokeWidth={4} />
        <ellipse cx={-300} cy={125} rx={70} ry={14} fill="#CFC8D8" stroke={INK} strokeWidth={4} />
        <ellipse cx={300} cy={125} rx={70} ry={14} fill="#CFC8D8" stroke={INK} strokeWidth={4} />
      </g>
    </g>
  </Cam>
);

// C32: a pair of giant eyes turning toward the Binance storefront
export const C32: React.FC<ShotProps> = ({ t, len }) => {
  const look = kf(t, [[0, -0.6], [len, 0.9]], easeOut);
  return (
    <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
      <Stage id="c32" kind="night" floorY={880} />
      <Eyes x={760} y={300} s={1.5} look={look} />
      <g transform="translate(1340 880)">
        <rect x={-260} y={-360} width={520} height={360} fill="#5A5068" stroke={INK} strokeWidth={6} />
        <rect x={-280} y={-390} width={560} height={44} fill="#3E3650" stroke={INK} strokeWidth={5} />
        <Token x={0} y={-290} r={52} letter="B" />
        <rect x={-60} y={-200} width={120} height={200} fill="#FFC56A" stroke={INK} strokeWidth={5} />
      </g>
      <Tag x={960} y={650} t={t - 8} text="REGULATORS" w={360} />
    </Cam>
  );
};

// C33: a calendar page, NOV 21, a courthouse behind it
export const C33: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c33" kind="dusk" floorY={830} light={[1500, 560, 600]} />
    <Courthouse id="c33c" x={1060} y={820} w={900} h={620} lit={1} />
    <Calendar x={500} y={480} s={1.7} month="NOV" day="21" flip={clamp(1 - (t - 4) / 12)} />
    <Tag x={500} y={150} t={t - 8} text="2023" w={200} />
  </Cam>
);

// C34: a mountain of lemonade stands made of gold coins
export const C34: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={620} z={1.0} z1={1.1}>
    <Stage id="c34" kind="paper" floorY={900} />
    {Array.from({ length: 36 }).map((_, i) => {
      const row = Math.floor((Math.sqrt(8 * i + 1) - 1) / 2);
      const col = i - (row * (row + 1)) / 2;
      return <Coin key={i} x={960 + (col - row / 2) * 96} y={860 - (7 - row) * 52 + 0} r={44} rot={rnd(2, i) * 40} />;
    }).reverse()}
    <g transform={`translate(960 ${300 - pop(t, 6, 14) * 0})`}><LemonadeStand x={0} y={440} s={1.0} t={t} /></g>
    <FloatLabel x={1400} y={420} t={t - 18} text="$4.3 BILLION" size={80} />
  </Cam>
);

// C35: a clean sheet with one line highlighted
export const C35: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.14}>
    <Stage id="c35" wall="#3A2F48" floorY={820} light={[960, 400, 800]} />
    <rect x={540} y={160} width={840} height={700} fill="#F4EEE0" stroke={INK} strokeWidth={6} />
    {Array.from({ length: 10 }).map((_, i) => <rect key={i} x={600} y={240 + i * 54} width={720 - (i % 4) * 90} height={12} fill="#B8AE98" />)}
    <rect x={590} y={402} width={740 * clamp((t - 6) / 14)} height={56} fill="#FFE27A" opacity={0.7} />
    <Tag x={960} y={110} t={t - 10} text="ONE CHARGE" w={360} />
  </Cam>
);

// C36: a giant mall, three tiny guards, a few shadowy figures slipping past
export const C36: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c36" kind="dusk" floorY={860} light={[1500, 640, 600]} />
    <Mall x={960} y={860} w={1400} />
    {[0, 1, 2].map((i) => <Me key={i} look={GUARD} x={600 + i * 360} floor={900} s={0.32} yaw={0} face="neutral" t={t + i * 9} />)}
    {[0, 1, 2, 3].map((i) => <Me key={`t${i}`} look={THIEF} x={lerp(300 + i * 400, 560 + i * 400, clamp((t - i * 6) / 40))} floor={900} s={0.3} yaw={0.8} face="smug" t={t + i * 4} />)}
    <Tag x={960} y={150} t={t - 8} text="NOT ENOUGH GUARDS" w={560} />
  </Cam>
);

// C37: a nameplate sliding off a desk, a new one being screwed on
export const C37: React.FC<ShotProps> = ({ t, len }) => {
  const out = clamp((t - 4) / 10);
  return (
    <Cam t={t} len={len} x={960} y={620} z={1.0} z1={1.12}>
      <Stage id="c37" wall="#3E4A5A" floorY={830} light={[960, 400, 800]} />
      <rect x={420} y={680} width={1080} height={60} fill="#6B4B42" stroke={INK} strokeWidth={5} />
      <g transform={`translate(${760 + out * 600} ${660 + out * 220}) rotate(${out * 40})`} opacity={1 - out}>
        <rect x={-150} y={-60} width={300} height={70} rx={6} fill="#C9940A" stroke={INK} strokeWidth={5} />
        <text y={-10} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} letterSpacing={8} fill={INK}>CEO</text>
      </g>
      <g transform={`translate(1000 ${660 - (1 - clamp((t - 14) / 10)) * 200})`}>
        <rect x={-190} y={-60} width={380} height={70} rx={6} fill="#2F6E69" stroke={INK} strokeWidth={5} />
        <text y={-10} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} letterSpacing={6} fill="#fff">NEW CEO</text>
      </g>
      <Me look={TENG} x={1300} floor={680} s={0.7} yaw={-0.3} face="neutral" t={t} />
    </Cam>
  );
};

// C38: a courthouse, a calendar page flipping to APRIL 30
export const C38: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c38" kind="dusk" floorY={830} light={[1500, 560, 600]} />
    <Courthouse id="c38c" x={1080} y={820} w={900} h={620} lit={1} />
    <Calendar x={480} y={480} s={1.7} month="APR" day="30" flip={clamp(1 - (t - 4) / 12)} />
    <Tag x={480} y={150} t={t - 8} text="2024" w={200} />
  </Cam>
);

// C39: a seesaw with "3 YEARS" on one side and "NO PRISON" on the other, balanced at four months
export const C39: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c39" kind="paper" floorY={900} />
    <Seesaw x={960} y={860} s={1.1} tilt={lerp(-12, 2, easeOut(clamp(t / 40)))} left="3 YEARS" right="NO PRISON" />
    <FloatLabel x={960} y={420} t={t - 22} text="4 MONTHS" size={100} />
  </Cam>
);

// C40: a small prison gate, four months crossed off a calendar, an open door
export const C40: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c40" kind="dusk" floorY={860} light={[1500, 640, 600]} />
    <PrisonGate x={1100} y={860} s={1.1} open={clamp((t - 22) / 18)} />
    <Calendar x={420} y={470} s={1.3} month="MONTHS" day="4" />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M ${300 + i * 60} 400 l 40 40 m 0 -40 l -40 40`} stroke="#B03A3A" strokeWidth={8} opacity={clamp((t - 4 - i * 5) / 4)} />)}
    <Me look={CZ} x={1100} floor={880} s={0.55} yaw={0.2} face="neutral" t={t} />
  </Cam>
);
