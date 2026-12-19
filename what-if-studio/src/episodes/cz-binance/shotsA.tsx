import React from 'react';
import { ShotProps, kf, clamp, lerp, easeOut, backOut, Glow, Dust, FloatLabel, Sparkle, FONT, Snow, rnd } from '../../engine';
import { Stage, Coin, Calendar, Clock, Ledger, Gavel, Columns, Jar, Hand, LemonadeStand, Tower, Phone, INK, Bill, Graph } from '../../engine/props2';
import { Me, Cam, CZ, CZ_KID, SHOPPER_A, SHOPPER_B, GUARD, JUDGE, BANKER_A, BANKER_C, TENG } from './cast';
import { Laptop, Candles, Skyline, Mountains, Courthouse, PrisonGate, PaperSign, Bubble, Register, Token, Chalkboard, Tag } from './props';

// Chapters 0 to 4: the cold open, a kid from Jiangsu, the trading years, meeting bitcoin, Binance is born.
const pop = (t: number, from: number, dur = 8) => backOut(clamp((t - from) / dur));

// C01: a courthouse at dusk, a small figure with a backpack walking up the steps
export const C01: React.FC<ShotProps> = ({ t, len }) => {
  const go = kf(t, [[0, 0], [len, 220]], (v) => v);
  return (
    <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.12}>
      <Stage id="c01" kind="dusk" floorY={830} light={[1500, 560, 600]} />
      <Courthouse id="c01c" x={1100} y={820} w={920} h={640} lit={1} />
      <Me look={CZ} x={420 + go} floor={880} s={0.36} yaw={0.6} face="neutral" t={t} />
      <g transform={`translate(${380 + go} 790)`}>
        <rect x={-26} y={-60} width={46} height={64} rx={10} fill="#5A3A20" stroke={INK} strokeWidth={4} />
      </g>
      <Dust t={t} seed={3} x0={300} y0={300} w={1300} h={500} n={26} o={0.4} />
    </Cam>
  );
};

// C02: a courtroom, an empty witness chair, a gavel, a speech bubble with one word
export const C02: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="c02" wall="#3A2F48" floor="#2A2028" floorY={790} light={[960, 360, 800]} />
    <rect x={560} y={400} width={800} height={160} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    <rect x={520} y={560} width={880} height={230} fill="#5A3E38" stroke={INK} strokeWidth={5} />
    <Me look={JUDGE} x={960} floor={560} s={0.6} yaw={0} face="neutral" t={t} />
    <Gavel x={1180} y={420} s={0.55} rot={-24 + (t % 40 < 4 ? 18 : 0)} />
    <rect x={260} y={560} width={150} height={230} fill="#4A3430" stroke={INK} strokeWidth={5} />
    <rect x={230} y={520} width={210} height={60} fill="#5A3E38" stroke={INK} strokeWidth={5} />
    <path d="M 270 720 L 270 790 M 400 720 L 400 790" stroke={INK} strokeWidth={8} />
    <Bubble x={1560} y={300} t={t} text="GUILTY" size={90} from={12} />
    <Me look={CZ} x={1560} floor={800} s={0.7} yaw={-0.4} face="worried" t={t} />
    <Glow x={960} y={300} r={520} kind="warm" o={0.45} />
  </Cam>
);

// C03: a calendar flipping, a prison door, a pile of coins, a pen signing
export const C03: React.FC<ShotProps> = ({ t }) => (
  <g>
    <Stage id="c03" kind="paper" floorY={900} />
    <Calendar x={420} y={400} s={1.2} month="NOV 2023" day="21" flip={clamp((t - 6) / 14)} />
    <PrisonGate x={1000} y={820} s={0.7} open={clamp((t - 20) / 20)} />
    {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <Coin key={i} x={1500 + (i % 4) * 56 + rnd(2, i) * 10} y={800 - Math.floor(i / 4) * 44 - pop(t, 10 + i * 2, 8) * 20} r={30} rot={rnd(3, i) * 40} />)}
    <g transform="translate(1400 330)">
      <rect x={-160} y={-110} width={320} height={220} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
      <path d={`M -110 40 Q -60 -20 -10 30 T 90 20`} stroke="#2A3A6A" strokeWidth={6} fill="none" strokeDasharray={400} strokeDashoffset={400 * (1 - clamp((t - 22) / 18))} strokeLinecap="round" />
      <rect x={-10 + clamp((t - 22) / 18) * 100} y={-70} width={16} height={110} rx={6} fill="#2A3A6A" stroke={INK} strokeWidth={3} transform="rotate(24)" />
    </g>
  </g>
);

// C04: the title card
export const C04: React.FC<ShotProps> = ({ t }) => (
  <g>
    <Stage id="c04" kind="night" floorY={900} />
    <Glow x={960} y={500} r={720} kind="warm" o={0.4} />
    <Token x={960} y={330} r={120} letter="B" />
    <text x={960} y={620} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={150} fill="#FFE27A" stroke="#1A1230" strokeWidth={12} paintOrder="stroke" opacity={pop(t, 4, 12)}>THE MAN WHO</text>
    <text x={960} y={790} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={150} fill="#FFFFFF" stroke="#1A1230" strokeWidth={12} paintOrder="stroke" opacity={pop(t, 12, 12)}>BUILT BINANCE</text>
    <Sparkle x={540} y={420} t={(t - 16) % 60} s={1.2} />
    <Sparkle x={1400} y={500} t={(t - 28) % 60} s={1} />
  </g>
);

// C05: a small town by a river, a boy with a school bag
export const C05: React.FC<ShotProps> = ({ t, len }) => {
  const go = kf(t, [[0, 0], [len, 160]], (v) => v);
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
      <Stage id="c05" kind="dusk" floorY={780} light={[1500, 600, 600]} />
      {[0, 1, 2, 3].map((i) => (
        <g key={i} transform={`translate(${300 + i * 260} 780)`}>
          <rect x={-90} y={-170 - (i % 2) * 40} width={180} height={170 + (i % 2) * 40} fill={['#8A4A3A', '#6A5A7A', '#A8683A', '#5A6A7A'][i]} stroke={INK} strokeWidth={5} />
          <polygon points={`-110,${-170 - (i % 2) * 40} 110,${-170 - (i % 2) * 40} 0,${-250 - (i % 2) * 40}`} fill="#3A2A3A" stroke={INK} strokeWidth={5} />
          <rect x={-30} y={-110} width={50} height={64} fill="#FFD27A" stroke={INK} strokeWidth={4} />
        </g>
      ))}
      <path d="M -200 880 Q 400 820 960 880 T 2100 860 L 2100 1100 L -200 1100 Z" fill="#4A7A9A" stroke={INK} strokeWidth={5} opacity={0.9} />
      <Me look={CZ_KID} x={800 + go} floor={800} s={0.62} yaw={0.7} face="neutral" t={t} />
      <rect x={760 + go} y={650} width={50} height={70} rx={10} fill="#B03A3A" stroke={INK} strokeWidth={4} />
      <Tag x={960} y={250} t={t - 6} text="JIANGSU, CHINA" w={360} />
    </Cam>
  );
};

// C06: an airplane over the Pacific, a rainy Vancouver street with mountains behind it
export const C06: React.FC<ShotProps> = ({ t, len }) => {
  const px = kf(t, [[0, 200], [len, 1500]], (v) => v);
  return (
    <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
      <Stage id="c06" wall="#5A6A8A" floor="#3A4258" floorY={840} />
      <rect x={-200} y={-200} width={2400} height={640} fill="#7A8AAA" opacity={0.9} />
      <Mountains x={300} y={700} w={1500} />
      <g transform={`translate(${px} ${260 + Math.sin(t / 18) * 8}) rotate(-6)`}>
        <ellipse rx={150} ry={34} fill="#F4F0F8" stroke={INK} strokeWidth={5} />
        <path d="M -20 0 L -100 -90 L -50 -90 L 40 0 Z" fill="#CFC8D8" stroke={INK} strokeWidth={4} />
        <path d="M -20 0 L -100 90 L -50 90 L 40 0 Z" fill="#B8AEC8" stroke={INK} strokeWidth={4} />
        <path d="M 120 0 L 160 -50 L 138 -50 L 100 0 Z" fill="#CFC8D8" stroke={INK} strokeWidth={4} />
      </g>
      {Array.from({ length: 50 }).map((_, i) => {
        const k = (t / 14 + rnd(2, i)) % 1;
        return <path key={i} d={`M ${rnd(3, i) * 2000 - 100 - k * 40} ${k * 1000} l -16 40`} stroke="#CFE3F5" strokeWidth={3} opacity={0.6} />;
      })}
      <Me look={CZ_KID} x={1300} floor={880} s={0.62} yaw={-0.3} face="neutral" t={t} />
      <Tag x={960} y={150} t={t - 4} text="VANCOUVER, CANADA" w={420} />
    </Cam>
  );
};

// C07: a boy in a paper hat at a fast-food counter, a gas pump, a small piggy bank
export const C07: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={570} z={1.0} z1={1.1}>
    <Stage id="c07" wall="#5E4A3A" floor="#3A2A28" floorY={800} light={[800, 400, 800]} />
    <rect x={340} y={640} width={820} height={160} fill="#C9940A" stroke={INK} strokeWidth={5} />
    <rect x={340} y={620} width={820} height={30} fill="#E8505B" stroke={INK} strokeWidth={5} />
    <Me look={CZ_KID} x={750} floor={640} s={0.7} yaw={0} face="happy" t={t} />
    <path d="M 690 360 L 810 360 L 800 336 L 700 336 Z" fill="#fff" stroke={INK} strokeWidth={4} />
    <g transform="translate(1400 800)">
      <rect x={-60} y={-360} width={120} height={360} rx={14} fill="#B03A3A" stroke={INK} strokeWidth={5} />
      <rect x={-44} y={-320} width={88} height={90} fill="#F4EEE0" stroke={INK} strokeWidth={4} />
      <path d="M 60 -260 L 140 -240 L 140 -150" stroke={INK} strokeWidth={10} fill="none" strokeLinecap="round" />
    </g>
    <Jar x={1680} y={800} s={0.7} coins={8} label="SAVINGS" />
    <Tag x={750} y={260} t={t - 6} text="AT 14: BURGERS" w={360} />
  </Cam>
);

// C08: a snowy campus, a laptop covered in stickers
export const C08: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.12}>
    <Stage id="c08" kind="night" floorY={800} />
    <rect x={-200} y={800} width={2400} height={500} fill="#E8EEF8" />
    <Courthouse id="c08c" x={700} y={800} w={800} h={560} lit={1} sign="CAMPUS" />
    <Snow t={t} n={80} />
    <Laptop x={1420} y={820} s={1.0} stickers>
      <rect x={-150} y={-90} width={300} height={180} fill="#14203A" />
      <text y={14} textAnchor="middle" fontFamily={FONT.hand} fontSize={44} fill="#8FD3F4">print("hello")</text>
    </Laptop>
    <Tag x={960} y={200} t={t - 6} text="MCGILL: COMPUTER SCIENCE" w={560} />
  </Cam>
);

// C09: a stock ticker racing across the screen, a tiny stopwatch
export const C09: React.FC<ShotProps> = ({ t, len }) => {
  const off = (t * 26) % 1200;
  return (
    <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.08}>
      <Stage id="c09" kind="night" floorY={900} />
      <rect x={-100} y={420} width={2120} height={170} fill="#0E1426" stroke={INK} strokeWidth={6} />
      {Array.from({ length: 10 }).map((_, i) => {
        const x = ((i * 300 - off) % 3000) + 100;
        const up = rnd(4, i) > 0.45;
        return (
          <g key={i} transform={`translate(${x} 520)`}>
            <text fontFamily={FONT.title} fontWeight={700} fontSize={64} fill="#EFE6C8">{['AAA', 'BTC', 'XYZ', 'FUT', 'OIL'][i % 5]}</text>
            <text x={140} fontFamily={FONT.title} fontWeight={700} fontSize={64} fill={up ? '#4FB36B' : '#E8505B'}>{up ? '+' : '-'}{(rnd(5, i) * 4).toFixed(1)}</text>
          </g>
        );
      })}
      <Clock x={960} y={250} r={100} t={t} speed={14} />
      <Candles x={560} y={640} w={800} h={240} t={t} seed={5} trend={-0.2} n={22} />
    </Cam>
  );
};

// C10: a lemonade stand with buyers on the left, sellers on the right, a robot arm pairing them
export const C10: React.FC<ShotProps> = ({ t, len }) => {
  const k = clamp((t % 50) / 30);
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.08}>
      <Stage id="c10" kind="paper" floorY={820} />
      <LemonadeStand x={960} y={820} s={1.5} t={t} sign="MATCH" />
      <Me look={SHOPPER_A} x={400} floor={820} s={0.8} yaw={0.5} face="happy" t={t} armR={{ a: 70, b: 0 }} />
      <Me look={SHOPPER_B} x={620} floor={820} s={0.8} yaw={0.5} face="happy" t={t + 10} />
      <Me look={BANKER_A} x={1500} floor={820} s={0.8} yaw={-0.5} face="smug" t={t} />
      <Me look={BANKER_C} x={1320} floor={820} s={0.8} yaw={-0.5} face="smug" t={t + 14} />
      <g transform={`translate(960 260)`}>
        <rect x={-30} y={-80} width={60} height={80} fill="#9AA4B6" stroke={INK} strokeWidth={5} />
        <path d={`M 0 0 L ${lerp(-300, 300, k)} 120`} stroke="#6A7488" strokeWidth={18} strokeLinecap="round" />
        <circle cx={lerp(-300, 300, k)} cy={120} r={24} fill="#E9C46A" stroke={INK} strokeWidth={5} />
      </g>
      <Tag x={500} y={330} t={t - 6} text="BUY" w={140} />
      <Tag x={1420} y={330} t={t - 10} text="SELL" w={140} />
    </Cam>
  );
};

// C11: an office tower, a desk with three monitors, a calendar with four years crossed off
export const C11: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={570} z={1.0} z1={1.1}>
    <Stage id="c11" kind="night" floorY={820} />
    <Skyline x={-100} y={820} w={900} seed={9} lit={0.5} h={520} />
    <rect x={820} y={640} width={820} height={50} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    {[0, 1, 2].map((i) => (
      <g key={i} transform={`translate(${940 + i * 250} 640)`}>
        <rect x={-100} y={-200} width={200} height={140} rx={10} fill="#14203A" stroke={INK} strokeWidth={5} />
        <Candles x={-84} y={-186} w={168} h={100} t={t - i * 4} seed={i + 2} n={8} trend={0.2 * i} />
        <rect x={-14} y={-60} width={28} height={60} fill="#3A4252" stroke={INK} strokeWidth={4} />
      </g>
    ))}
    <Me look={CZ} x={1240} floor={880} s={0.8} yaw={0.2} face="neutral" t={t} />
    <Calendar x={400} y={380} s={0.9} month="YEAR" day="4" />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M ${330 + i * 36} 300 L ${360 + i * 36} 470 M ${360 + i * 36} 300 L ${330 + i * 36} 470`} stroke="#B03A3A" strokeWidth={8} opacity={clamp((t - 8 - i * 4) / 4)} />)}
    <Tag x={1240} y={260} t={t - 6} text="BLOOMBERG TRADEBOOK" w={520} />
  </Cam>
);

// C12: a Shanghai skyline at night, a small office with a sign that reads FUSION
export const C12: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="c12" kind="night" floorY={840} />
    <Skyline x={-80} y={840} w={2200} seed={4} lit={0.6} h={460} />
    <g transform="translate(1250 840)">
      <rect x={-8} y={-640} width={16} height={640} fill="#6A7488" stroke={INK} strokeWidth={4} />
      <circle cy={-420} r={60} fill="#E8505B" stroke={INK} strokeWidth={5} />
      <circle cy={-250} r={44} fill="#E8505B" stroke={INK} strokeWidth={5} />
      <Glow x={0} y={-420} r={200} kind="warm" o={0.4} />
    </g>
    <rect x={380} y={640} width={420} height={200} fill="#4A4258" stroke={INK} strokeWidth={5} />
    <rect x={420} y={690} width={140} height={150} fill="#FFD27A" stroke={INK} strokeWidth={4} />
    <PaperSign x={590} y={600} text="FUSION" rot={-3} />
    <Tag x={960} y={150} t={t - 6} text="SHANGHAI, 2005" w={400} />
  </Cam>
);

// C13: a blank storefront with a "coming soon" paper sign
export const C13: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
    <Stage id="c13" kind="dusk" floorY={820} light={[1500, 600, 600]} />
    <rect x={560} y={330} width={800} height={490} fill="#5A5068" stroke={INK} strokeWidth={6} />
    <rect x={540} y={300} width={840} height={44} fill="#3E3650" stroke={INK} strokeWidth={5} />
    <rect x={600} y={400} width={420} height={330} fill="#BFE3F2" opacity={0.25} stroke={INK} strokeWidth={5} />
    <rect x={1060} y={400} width={240} height={420} fill="#2A2236" stroke={INK} strokeWidth={5} />
    <PaperSign x={810} y={560} s={1.1} text="COMING|SOON" rot={-4} />
    <Me look={CZ} x={420} floor={860} s={0.8} yaw={0.5} face="neutral" t={t} />
    <Glow x={960} y={560} r={500} kind="warm" o={0.3} />
  </Cam>
);

// C14: kids around a giant shared notebook, each holding a copy; coins glowing in the middle
export const C14: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c14" kind="paper" floorY={820} />
    <Ledger x={960} y={700} s={2.6} rot={0} />
    <Glow x={960} y={600} r={380} kind="warm" o={0.6} />
    {[0, 1, 2].map((i) => <Coin key={i} x={880 + i * 80} y={600 - Math.sin(t / 8 + i) * 14} r={34} rot={t * 3} />)}
    {[[420, SHOPPER_A], [640, SHOPPER_B], [1280, CZ_KID], [1500, SHOPPER_A]].map(([x, look], i) => (
      <g key={i}>
        <Me look={look as typeof SHOPPER_A} x={x as number} floor={850} s={0.8} yaw={i < 2 ? 0.5 : -0.5} face="happy" t={t + i * 9} />
        <Ledger x={(x as number) + (i < 2 ? 90 : -90)} y={650} s={0.45} rot={i < 2 ? -8 : 8} />
      </g>
    ))}
  </Cam>
);

// C15: an airport currency booth, one side showing a bitcoin symbol, the other dollars
export const C15: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
    <Stage id="c15" wall="#4E5E7A" floor="#3A3A4A" floorY={820} light={[960, 360, 900]} />
    <rect x={460} y={420} width={1000} height={400} fill="#E9C46A" stroke={INK} strokeWidth={6} />
    <rect x={440} y={380} width={1040} height={54} fill="#B03A3A" stroke={INK} strokeWidth={6} />
    <text x={960} y={422} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={42} letterSpacing={10} fill="#fff">CURRENCY EXCHANGE</text>
    <rect x={500} y={470} width={420} height={220} fill="#14203A" stroke={INK} strokeWidth={5} />
    <rect x={1000} y={470} width={420} height={220} fill="#14203A" stroke={INK} strokeWidth={5} />
    <Token x={710} y={580} r={70} letter="B" c="#F2A93B" />
    <text x={1210} y={620} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={150} fill="#7BD88F">$</text>
    <Me look={CZ} x={300} floor={860} s={0.8} yaw={0.4} face="happy" t={t} />
    <Me look={SHOPPER_A} x={1640} floor={860} s={0.8} yaw={-0.4} face="neutral" t={t + 7} />
  </Cam>
);

// C16: a tiny three-person team around a table
export const C16: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.12}>
    <Stage id="c16" wall="#463A55" floorY={820} light={[960, 400, 800]} />
    <rect x={540} y={640} width={840} height={50} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    <rect x={620} y={690} width={80} height={200} fill="#4A3430" />
    <rect x={1220} y={690} width={80} height={200} fill="#4A3430" />
    {[[640, CZ], [960, BANKER_A], [1280, SHOPPER_B]].map(([x, look], i) => (
      <g key={i}>
        <Me look={look as typeof CZ} x={x as number} floor={640} s={0.8} yaw={i === 1 ? 0 : i === 0 ? 0.4 : -0.4} face={i === 0 ? 'happy' : 'neutral'} t={t + i * 8} />
        <Laptop x={(x as number) + (i === 0 ? 90 : i === 2 ? -90 : 0)} y={650} s={0.32} />
      </g>
    ))}
    <Tag x={960} y={230} t={t - 6} text="BLOCKCHAIN.INFO" w={440} />
  </Cam>
);

// C17: a desk with a nameplate reading CTO, a calendar with a year torn off
export const C17: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c17" wall="#3E4A5A" floorY={820} light={[960, 400, 800]} />
    <rect x={420} y={660} width={1080} height={60} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    <rect x={460} y={720} width={90} height={160} fill="#4A3430" />
    <rect x={1370} y={720} width={90} height={160} fill="#4A3430" />
    <g transform="translate(900 640)">
      <rect x={-150} y={-60} width={300} height={70} rx={6} fill="#C9940A" stroke={INK} strokeWidth={5} />
      <text y={-10} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} letterSpacing={8} fill={INK}>CTO</text>
    </g>
    <Calendar x={1380} y={430} s={1.0} month="OKCOIN" day="<1Y" flip={clamp((t - 10) / 14)} />
    <Me look={CZ} x={560} floor={660} s={0.7} yaw={0.3} face="neutral" t={t} />
  </Cam>
);

// C18: a blueprint unrolling on a desk
export const C18: React.FC<ShotProps> = ({ t, len }) => {
  const u = easeOut(clamp(t / 28));
  return (
    <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.12}>
      <Stage id="c18" wall="#3A3A4E" floorY={820} light={[960, 400, 800]} />
      <rect x={360} y={660} width={1200} height={60} fill="#6B4B42" stroke={INK} strokeWidth={5} />
      <g transform="translate(960 660)">
        <path d={`M ${-420 * u} -300 L ${420 * u} -300 L ${480 * u} 0 L ${-480 * u} 0 Z`} fill="#2A5A9A" stroke={INK} strokeWidth={5} />
        {u > 0.5 ? (
          <g opacity={clamp((u - 0.5) * 2)} stroke="#BFE3F2" strokeWidth={3} fill="none">
            <rect x={-300} y={-240} width={260} height={160} />
            <rect x={20} y={-240} width={260} height={160} />
            <path d="M -300 -50 L 280 -50 M -150 -240 L -150 -80" />
            <circle cx={150} cy={-160} r={40} />
          </g>
        ) : null}
        <circle cx={-440 * u} cy={-150} r={22} fill="#CFC8D8" stroke={INK} strokeWidth={4} />
      </g>
      <Me look={CZ} x={420} floor={860} s={0.8} yaw={0.4} face="smug" t={t} />
    </Cam>
  );
};

// C19: a storefront opening its doors, a ribbon being cut
export const C19: React.FC<ShotProps> = ({ t, len }) => {
  const cut = clamp((t - 24) / 6);
  return (
    <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
      <Stage id="c19" kind="dusk" floorY={820} light={[1500, 600, 600]} />
      <rect x={560} y={330} width={800} height={490} fill="#5A5068" stroke={INK} strokeWidth={6} />
      <rect x={540} y={300} width={840} height={44} fill="#3E3650" stroke={INK} strokeWidth={5} />
      <Token x={960} y={400} r={60} letter="B" />
      <rect x={880} y={470} width={160} height={350} fill={cut ? '#FFC56A' : '#2A2236'} stroke={INK} strokeWidth={5} />
      {cut ? <Glow x={960} y={650} r={420} kind="warm" o={0.8} /> : null}
      <path d={`M 540 760 L ${cut ? 700 : 1380} 760`} stroke="#E8505B" strokeWidth={16} strokeLinecap="round" />
      {cut ? <path d="M 1220 760 L 1380 770" stroke="#E8505B" strokeWidth={16} strokeLinecap="round" /> : null}
      <Sparkle x={1000} y={740} t={t - 24} s={1.4} />
      <Me look={CZ} x={420} floor={860} s={0.8} yaw={0.4} face="happy" t={t} armR={{ a: 60, b: 20 }} />
    </Cam>
  );
};

// C20: a calendar with eleven days crossed off, a cash register opening
export const C20: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
    <Stage id="c20" kind="paper" floorY={820} />
    <Calendar x={620} y={440} s={1.5} month="JULY" day="11" />
    {Array.from({ length: 11 }).map((_, i) => (
      <path key={i} d={`M ${460 + (i % 6) * 60} ${360 + Math.floor(i / 6) * 70} l 40 40 m 0 -40 l -40 40`} stroke="#B03A3A" strokeWidth={7} opacity={clamp((t - 4 - i * 2) / 3)} />
    ))}
    <Register x={1360} y={820} s={1.5} open={clamp((t - 26) / 10)} t={t} />
    <FloatLabel x={1360} y={420} t={t - 30} text="OPEN!" size={80} />
  </Cam>
);
