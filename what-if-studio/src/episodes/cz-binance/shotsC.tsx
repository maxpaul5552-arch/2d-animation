import React from 'react';
import { ShotProps, kf, clamp, lerp, easeOut, backOut, Glow, Dust, FloatLabel, Sparkle, FONT, rnd } from '../../engine';
import { Stage, Coin, Clock, Vault, Calendar, Stamp, Portrait, WorldMap, INK, Hand } from '../../engine/props2';
import { Me, Cam, CZ, SHOPPER_A, SHOPPER_B, GUARD, BANKER_A, BANKER_B, BANKER_C, MORGAN, KID_C, LAWYER, TEACHER } from './cast';
import { WhiteHouse, PaperSign, PipesVault, Padlock, Register, Sticky, Keyring, DoorLit, Chalkboard, Laptop, Token, Magnifier, StringLink, Tag } from './props';

// Chapters 9 to 11: the pardon, the hack, what the story teaches.
const pop = (t: number, from: number, dur = 8) => backOut(clamp((t - from) / dur));

// C41: the White House columns, a pen over a document
export const C41: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c41" kind="dusk" floorY={860} light={[960, 600, 700]} />
    <WhiteHouse id="c41w" x={960} y={850} w={1100} />
    <g transform={`translate(${1500 - clamp(t / 30) * 40} 600) rotate(-12)`}>
      <rect x={-200} y={-140} width={400} height={280} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
      {[0, 1, 2, 3].map((i) => <rect key={i} x={-160} y={-100 + i * 36} width={320 - i * 40} height={10} fill="#8A8294" />)}
      <path d="M -150 90 Q -100 50 -50 90 T 60 80" stroke="#2A3A6A" strokeWidth={6} fill="none" strokeDasharray={400} strokeDashoffset={400 * (1 - clamp((t - 14) / 18))} strokeLinecap="round" />
      <rect x={60} y={-210 + clamp((t - 10) / 20) * 30} width={18} height={140} rx={7} fill="#2A3A6A" stroke={INK} strokeWidth={4} transform="rotate(28)" />
    </g>
    <Tag x={960} y={120} t={t - 6} text="OCTOBER 2025" w={440} />
  </Cam>
);

// C42: a school record card with a red mark; a stamp reading PARDONED on top, the mark still faintly visible
export const C42: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.12}>
    <Stage id="c42" kind="paper" floorY={900} />
    <rect x={520} y={200} width={880} height={620} rx={14} fill="#F4EEE0" stroke={INK} strokeWidth={6} />
    <text x={960} y={290} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={60} fill={INK}>SCHOOL RECORD</text>
    {[0, 1, 2, 3].map((i) => <rect key={i} x={600} y={350 + i * 64} width={700 - (i % 3) * 120} height={12} fill="#B8AE98" />)}
    <circle cx={1180} cy={560} r={52} fill="#E8505B" stroke={INK} strokeWidth={5} opacity={clamp(1 - (t - 24) / 40 * 0.55)} />
    <Stamp x={1000} y={620} t={t - 18} text="PARDONED" size={96} rot={-9} color="#2F6E69" />
  </Cam>
);

// C43: a podium with a speech bubble labelled WHITE HOUSE SAYS
export const C43: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c43" wall="#3E3A58" floorY={830} light={[960, 400, 800]} />
    <g transform="translate(700 830)">
      <path d="M -150 0 L -120 -360 L 120 -360 L 150 0 Z" fill="#6B4B42" stroke={INK} strokeWidth={6} />
      <rect x={-150} y={-390} width={300} height={34} rx={8} fill="#8A5A30" stroke={INK} strokeWidth={5} />
      <circle cy={-250} r={50} fill="#F4EEE0" stroke={INK} strokeWidth={5} />
      <text y={-232} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={58} fill="#2A3A6A">WH</text>
    </g>
    <Me look={LAWYER} x={700} floor={830} s={0.85} yaw={0.3} face="neutral" t={t} />
    <g transform={`translate(1240 360) scale(${pop(t, 8, 10)})`}>
      <rect x={-380} y={-170} width={760} height={340} rx={50} fill="#fff" stroke={INK} strokeWidth={6} />
      <path d="M -200 160 L -300 260 L -90 165 Z" fill="#fff" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      <text y={-60} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={62} fill="#B03A3A">WHITE HOUSE SAYS:</text>
      <text y={20} textAnchor="middle" fontFamily={FONT.hand} fontSize={56} fill={INK}>"war on crypto"</text>
      <text y={92} textAnchor="middle" fontFamily={FONT.hand} fontSize={56} fill={INK}>no fraud, no victim</text>
    </g>
  </Cam>
);

// C44: two sides of a courtroom aisle, each holding a sign
export const C44: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="c44" wall="#3A2F48" floor="#2A2028" floorY={820} light={[960, 400, 800]} />
    <rect x={930} y={440} width={60} height={400} fill="#6A5F78" opacity={0.7} />
    {[0, 1, 2].map((i) => (
      <g key={i}>
        <Me look={[SHOPPER_A, BANKER_B, KID_C][i]} x={300 + i * 210} floor={860} s={0.8} yaw={0.5} face="worried" t={t + i * 6} armR={{ a: 150, b: 0 }} />
        <Me look={[BANKER_A, LAWYER, SHOPPER_B][i]} x={1620 - i * 210} floor={860} s={0.8} yaw={-0.5} face="happy" t={t + i * 6 + 3} armL={{ a: 150, b: 0 }} />
      </g>
    ))}
    <PaperSign x={470} y={330} s={1.1} text="CORRUPTION" rot={-5} color="#B03A3A" />
    <PaperSign x={1450} y={330} s={1.1} text="NO VICTIM" rot={5} color="#2F6E69" />
    <Tag x={470} y={190} t={t - 6} text="CRITICS" w={240} />
    <Tag x={1450} y={190} t={t - 10} text="WHITE HOUSE" w={320} />
  </Cam>
);

// C45: a calendar page, OCTOBER 29, 2026, a red circle around it
export const C45: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.12}>
    <Stage id="c45" kind="night" floorY={900} />
    <Calendar x={960} y={500} s={2.2} month="OCT" day="29" flip={clamp(1 - (t - 4) / 12)} />
    <ellipse cx={960} cy={560} rx={340} ry={300} fill="none" stroke="#E8505B" strokeWidth={16} strokeDasharray={2000} strokeDashoffset={2000 * (1 - clamp((t - 14) / 24))} strokeLinecap="round" transform="rotate(-6 960 560)" />
    <Tag x={960} y={100} t={t - 8} text="2026" w={200} />
  </Cam>
);

// C46: ten pipes leaving a glass vault, a clock whose hand sweeps through minutes
export const C46: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="c46" kind="night" floorY={900} />
    <PipesVault x={780} y={800} t={t} n={10} />
    <Clock x={1500} y={340} r={140} t={t} speed={14} />
    <Tag x={1480} y={560} t={t - 6} text="A MATTER OF MINUTES" />
  </Cam>
);

// C47: a basement vault with a padlock; upstairs a cash register with coins pouring out
export const C47: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={540} z={1.0} z1={1.08}>
    <Stage id="c47" wall="#3E4A5A" floor="#2A2230" floorY={520} light={[960, 300, 800]} />
    <rect x={-200} y={520} width={2400} height={700} fill="#1C1830" />
    <rect x={-200} y={514} width={2400} height={14} fill="#6A5F78" />
    <Register x={620} y={500} s={1.1} open={clamp((t - 8) / 10)} t={t} />
    <Vault x={1300} y={1000} s={1.0} open={0} />
    <Padlock x={1300} y={820} s={0.8} label="" />
    <Tag x={620} y={130} t={t - 6} text="UPSTAIRS: THE REGISTER" w={520} />
    <Tag x={1300} y={640} t={t - 12} text="BASEMENT: THE VAULT" w={500} />
  </Cam>
);

// C48: company coins sliding across a table to refill the vault, a small WITHDRAWALS PAUSED sign
export const C48: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c48" wall="#3E4A5A" floorY={830} light={[960, 400, 800]} />
    <rect x={320} y={700} width={1280} height={50} fill="#6B4B42" stroke={INK} strokeWidth={5} />
    <Vault x={1360} y={700} s={0.8} open={0.4} />
    {Array.from({ length: 14 }).map((_, i) => <Coin key={i} x={lerp(420, 1250, clamp((t - i * 3) / 30))} y={668} r={26} rot={t * 4} />)}
    <PaperSign x={560} y={400} s={1.2} text="WITHDRAWALS|PAUSED" rot={-4} color="#B03A3A" />
    <FloatLabel x={1360} y={300} t={t - 24} text="90% COVERED" size={80} />
  </Cam>
);

// C49: a janitor's keyring on a hook, a hand taking it; then three more doors lighting up
export const C49: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.08}>
    <Stage id="c49" wall="#3E3A4E" floorY={860} light={[960, 400, 800]} />
    <Keyring x={420} y={300} s={1.6} taken={clamp((t - 2) / 12)} />
    <Hand x={560 + clamp((t - 2) / 12) * 90} y={380 + clamp((t - 2) / 12) * 160} rot={190} len={260} />
    {[0, 1, 2].map((i) => <DoorLit key={i} x={1100 + i * 260} y={860} s={1.2} lit={clamp((t - 16 - i * 5) / 3)} />)}
    <Tag x={1230} y={300} t={t - 20} text="MORE WAYS IN" />
  </Cam>
);

// C50: a world map with a question mark over one country; labels for who says what
export const C50: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
    <Stage id="c50" kind="paper" floorY={900} />
    <WorldMap x={260} y={140} w={1400} h={680} t={t} pins={[[1260, 330]]} />
    <text x={1330} y={330} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={140} fill="#B03A3A" stroke={INK} strokeWidth={6} paintOrder="stroke" opacity={pop(t, 12, 10)}>?</text>
    <Tag x={320} y={900} t={t - 6} text="FBI: NORTH KOREA" />
    <Tag x={900} y={900} t={t - 10} text="ANALYSTS: IT FITS" />
    <Tag x={1500} y={900} t={t - 14} text="BINANCE: NOT CONFIRMED" />
  </Cam>
);

// C51: a clock, a sticky note reading AS OF NOV 2, 2026
export const C51: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={580} z={1.0} z1={1.1}>
    <Stage id="c51" wall="#3E4A5A" floorY={850} light={[960, 400, 800]} />
    <Clock x={640} y={470} r={220} t={t} speed={3} />
    <Sticky x={1280} y={470} s={1.5} text="AS OF|NOV 2, 2026" rot={-5} />
  </Cam>
);

// C52: a chalkboard, a hand writing numbers
export const C52: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c52" wall="#4E5E5A" floor="#3A3030" floorY={840} light={[960, 360, 800]} />
    <Chalkboard x={960} y={820} s={1.6}>
      <text y={-70} textAnchor="middle" fontFamily={FONT.hand} fontSize={78} fill="#F4EEE0" opacity={clamp((t - 6) / 8)}>$4.3B   4 months</text>
      <text y={20} textAnchor="middle" fontFamily={FONT.hand} fontSize={78} fill="#FFE27A" opacity={clamp((t - 16) / 8)}>$6.3B stolen</text>
      <text y={110} textAnchor="middle" fontFamily={FONT.hand} fontSize={78} fill="#8FD3F4" opacity={clamp((t - 24) / 8)}>rules + locks</text>
    </Chalkboard>
    <Hand x={1460} y={560 + Math.sin(t / 4) * 6} rot={140} len={320} />
  </Cam>
);

// C53: a staircase made of pieces from earlier scenes
export const C53: React.FC<ShotProps> = ({ t, len }) => {
  const climb = clamp(t / 60);
  const steps: [string, number][] = [['COUNTER', 0], ['LAPTOP', 1], ['TRADING', 2], ['EXCHANGE', 3]];
  return (
    <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
      <Stage id="c53" kind="paper" floorY={940} />
      {steps.map(([label, i]) => (
        <g key={label} transform={`translate(${300 + i * 330} ${860 - i * 150})`}>
          <rect x={0} y={0} width={330} height={150 * (i + 1)} fill={['#C9940A', '#6A7488', '#2A5A9A', '#F2B93B'][i]} stroke={INK} strokeWidth={5} />
          <text x={165} y={60} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill={INK}>{label}</text>
        </g>
      ))}
      <Me look={CZ} x={lerp(380, 1330, climb)} floor={lerp(860, 410, climb)} s={0.55} yaw={0.7} face="happy" t={t} />
      <Token x={1400} y={330} r={60} letter="B" />
    </Cam>
  );
};

// C54: a speeding car, a speed camera flash
export const C54: React.FC<ShotProps> = ({ t, len }) => {
  const cx = kf(t, [[0, -300], [len, 2300]], (v) => v);
  const flash = t > 40 && t < 46;
  return (
    <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.05}>
      <Stage id="c54" kind="dusk" floorY={760} light={[1500, 560, 600]} />
      <rect x={-200} y={760} width={2400} height={300} fill="#2A2634" />
      <path d="M -200 910 L 2200 910" stroke="#E9C46A" strokeWidth={8} strokeDasharray="60 50" />
      <g transform={`translate(${cx} 840)`}>
        <path d="M -150 0 L -130 -70 L -50 -110 L 70 -110 L 140 -60 L 170 0 Z" fill="#B03A3A" stroke={INK} strokeWidth={6} />
        <circle cx={-80} cy={6} r={30} fill="#2A2634" stroke={INK} strokeWidth={5} />
        <circle cx={90} cy={6} r={30} fill="#2A2634" stroke={INK} strokeWidth={5} />
        <path d="M -230 -40 L -330 -40 M -240 -10 L -360 -10" stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.7} />
      </g>
      <g transform="translate(1500 760)">
        <rect x={-10} y={-460} width={20} height={460} fill="#6A7488" stroke={INK} strokeWidth={4} />
        <rect x={-70} y={-530} width={140} height={90} rx={10} fill="#3A4252" stroke={INK} strokeWidth={5} />
        <circle cx={0} cy={-486} r={26} fill={flash ? '#fff' : '#8A94A8'} stroke={INK} strokeWidth={4} />
        {flash ? <Glow x={0} y={-486} r={420} kind="warm" o={1} /> : null}
      </g>
      {flash ? <rect x={-200} y={-200} width={2400} height={1400} fill="#fff" opacity={0.6} /> : null}
    </Cam>
  );
};

// C55: a vault door with two locks, one labelled RULES, one labelled SECURITY
export const C55: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c55" wall="#3E4A5A" floorY={870} light={[960, 400, 800]} />
    <Vault x={960} y={860} s={1.5} open={0} />
    <Padlock x={640} y={560} s={1.0} label="RULES" open={clamp((t - 30) / 8)} />
    <Padlock x={1280} y={560} s={1.0} label="SECURITY" open={clamp((t - 36) / 8)} />
  </Cam>
);

// C56: the nightclub again, a long line; the bouncer finally holding up a hand
export const C56: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={600} z={1.0} z1={1.1}>
    <Stage id="c56" kind="night" floorY={840} />
    <rect x={560} y={260} width={800} height={580} fill="#3A2A5A" stroke={INK} strokeWidth={6} />
    <rect x={560} y={260} width={800} height={70} fill="#E8505B" stroke={INK} strokeWidth={6} />
    <text x={960} y={312} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={50} letterSpacing={14} fill="#fff">CLUB</text>
    <rect x={860} y={520} width={200} height={320} fill="#FFC56A" stroke={INK} strokeWidth={5} />
    <Glow x={960} y={680} r={360} kind="warm" o={0.7} />
    <Me look={GUARD} x={760} floor={860} s={0.95} yaw={0.4} face="neutral" t={t} armR={{ a: lerp(30, 165, clamp((t - 10) / 10)), b: 0 }} />
    {[0, 1, 2, 3, 4].map((i) => <Me key={i} look={[SHOPPER_A, SHOPPER_B, BANKER_A, BANKER_C, KID_C][i]} x={420 - i * 150} floor={870} s={0.62} yaw={0.6} face="neutral" t={t + i * 5} />)}
    <FloatLabel x={560} y={300} t={t - 14} text="STOP" size={90} color="#FF7A7A" />
  </Cam>
);

// C57: two portraits on a wall, an old banker and a laptop, linked by a thin string
export const C57: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="c57" wall="#4A3A4E" floorY={860} light={[960, 400, 800]} />
    <Portrait x={620} y={440} s={2.0} stache="#F1EEE6" skin="#E0BFA8" hair="#F1EEE6" />
    <g transform="translate(1300 440)">
      <rect x={-140} y={-180} width={280} height={360} rx={10} fill="#8A5A30" stroke={INK} strokeWidth={6} />
      <rect x={-118} y={-158} width={236} height={316} fill="#3A3448" />
      <Laptop x={0} y={60} s={0.5} />
    </g>
    <StringLink x0={700} y0={620} x1={1220} y1={620} />
    <Tag x={620} y={180} t={t - 6} text="1907: THE BANKER" w={400} />
    <Tag x={1300} y={180} t={t - 12} text="TODAY: THE EXCHANGE" w={480} />
  </Cam>
);

// C58: a big number counter rolling up
export const C58: React.FC<ShotProps> = ({ t, len }) => {
  const v = Math.round(lerp(0, 110, easeOut(clamp(t / 40))));
  return (
    <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.08}>
      <Stage id="c58" kind="night" floorY={900} />
      <Glow x={960} y={500} r={620} kind="warm" o={0.4} />
      <text x={960} y={560} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={300} fill="#FFE27A" stroke="#1A1230" strokeWidth={14} paintOrder="stroke">${v}B</text>
      <Tag x={960} y={240} t={t - 6} text="FORBES, MARCH 2026" w={520} />
      <Tag x={960} y={760} t={t - 16} text="CZ SAYS: WAY OFF" />
    </Cam>
  );
};

// C59: a pocket with a small glowing question mark
export const C59: React.FC<ShotProps> = ({ t, len }) => (
  <Cam t={t} len={len} x={960} y={560} z={1.0} z1={1.1}>
    <Stage id="c59" wall="#2E3A5A" floorY={900} light={[960, 400, 800]} />
    <g transform="translate(960 600)">
      <path d="M -320 -300 L 320 -300 L 320 160 Q 320 260 220 280 L -220 280 Q -320 260 -320 160 Z" fill="#3A5A8A" stroke={INK} strokeWidth={7} />
      <path d="M -220 -200 L 220 -200 L 220 90 Q 220 150 150 160 L -150 160 Q -220 150 -220 90 Z" fill="#2E4A72" stroke={INK} strokeWidth={5} strokeDasharray="22 14" />
      <Glow x={0} y={-20} r={240} kind="warm" o={0.8} />
      <text y={60} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={240} fill="#FFE27A" stroke={INK} strokeWidth={8} paintOrder="stroke" opacity={0.7 + 0.3 * Math.sin(t / 6)}>?</text>
    </g>
  </Cam>
);

// C60: the end card
export const C60: React.FC<ShotProps> = ({ t }) => (
  <g>
    <Stage id="c60" kind="night" floorY={900} />
    <Glow x={960} y={500} r={760} kind="warm" o={0.4} />
    <Coin x={960} y={400} r={150} />
    <Magnifier x={1040} y={430} s={1.9} rot={0} />
    <text x={960} y={780} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={130} fill="#FFFFFF" stroke="#1A1230" strokeWidth={12} paintOrder="stroke" opacity={pop(t, 6, 12)}>THE MONEY CASE</text>
    <text x={960} y={900} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={56} fill="#FFE27A" stroke="#1A1230" strokeWidth={8} paintOrder="stroke" opacity={pop(t, 16, 12)}>NEXT CASE SOON</text>
  </g>
);
