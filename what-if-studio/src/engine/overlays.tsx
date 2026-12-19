import React from 'react';
import { clamp, lerp, backOut, easeOut, easeInOut } from './anim';
import { FONT } from './fonts';
import { Glow } from './light';
import { MapArt, MapName } from './maps';
import { INK, Locomotive, Bulb, Vault, GoldBars, Ship, Factory, Columns, Spines, Bill, Telegram, Calendar, Clock, Newspaper, Ledger, Phone, Coin, Lemon, LemonadeStand, Hand } from './props2';
import type { LayerMap, LayerProps } from './episode';
import { CoinRain, Dust, Sparks } from './fx';

// The two layers that were missing from the first cut: full-frame INSERTS (a map with a pin, a headline, a chart, a
// number, a text card, a timeline, a profile card, an object with its label) and TEXT drawn over any picture (a place
// and date stamp, a name tag, a key phrase, a typed speech bubble, a number badge). All of it is driven by the Whisper
// word times, through timeline.json (see sound/plan_text.py), and all of it is original artwork.

const FPS = 30;
/** Characters of `text` showing at clock t: typing starts at `from` frames and runs at `cps` characters a second. */
export const typed = (text: string, t: number, from = 0, cps = 24) => text.slice(0, Math.max(0, Math.floor(((t - from) / FPS) * cps)));
const pop = (t: number, from = 0, dur = 8) => backOut(clamp((t - from) / dur));
const fadeOut = (t: number, len: number, d = 6) => clamp((len - t) / d);
const wrap = (text: string, max: number) => {
  const lines: string[] = [];
  let cur = '';
  for (const w of text.split(' ')) {
    if ((cur + ' ' + w).trim().length > max) {
      lines.push(cur.trim());
      cur = w;
    } else cur = (cur + ' ' + w).trim();
  }
  if (cur) lines.push(cur);
  return lines;
};

const Paper: React.FC<{ dark?: boolean }> = ({ dark = false }) => (
  <g>
    <rect x={-300} y={-300} width={2520} height={1680} fill={dark ? '#0B0A10' : '#EFE6D0'} />
    {dark ? null : <rect x={-300} y={-300} width={2520} height={1680} fill="url(#kitShaft)" opacity={0} />}
  </g>
);

// ================================================================= inserts
/** A map with pins that drop in at the words. props: map, pins [{place, label, at (seconds)}], route, focus. */
export const MapInsert: React.FC<LayerProps> = ({ t, len, map = 'europe', pins = [], route = false, focus }) => (
  <MapArt map={map as MapName} pins={(pins as any[]).map((p) => ({ ...p, at: Math.round((p.at ?? 0.3) * FPS) }))} t={t} len={len} route={route} focus={focus} />
);

/** A news page: address bar, typed headline, body text with the numbers. props: site, head, sub, tag. */
export const HeadlineInsert: React.FC<LayerProps> = ({ t, len, site = 'THE DAILY TIMES', head = '', sub = '', tag = '' }) => {
  const z = lerp(1, 1.08, easeInOut(clamp(t / len)));
  return (
    <g transform={`translate(960 540) scale(${z}) translate(-960 -540)`}>
      <Paper />
      <rect x={130} y={90} width={1660} height={900} rx={18} fill="#FBF8EE" stroke={INK} strokeWidth={6} />
      <rect x={130} y={90} width={1660} height={86} rx={18} fill="#C9C0AA" stroke={INK} strokeWidth={6} />
      {[0, 1, 2].map((i) => <circle key={i} cx={176 + i * 38} cy={133} r={11} fill={['#E8505B', '#E9C46A', '#4FB36B'][i]} stroke={INK} strokeWidth={2.5} />)}
      <rect x={330} y={108} width={1180} height={50} rx={25} fill="#FBF8EE" stroke={INK} strokeWidth={3} />
      <text x={360} y={142} fontFamily={FONT.hand} fontSize={30} fill="#4A4258">
        {typed('http://' + site.toLowerCase().replace(/ /g, '') + '.com/', t, 0, 40)}
      </text>
      <text x={210} y={290} fontFamily={FONT.title} fontWeight={700} fontSize={head.length > 38 ? 78 : 100} fill={INK}>
        {typed(head, t, 6, 30)}
      </text>
      {tag ? (
        <g transform={`translate(1480 215) rotate(-4)`} opacity={pop(t, 20)}>
          <rect x={-130} y={-40} width={260} height={64} rx={8} fill="#E8505B" stroke={INK} strokeWidth={3} />
          <text y={4} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={34} fill="#fff" letterSpacing={3}>
            {tag}
          </text>
        </g>
      ) : null}
      <rect x={210} y={340} width={520} height={360} fill="#9FB4C0" stroke={INK} strokeWidth={4} />
      <path d="M 250 640 L 340 520 L 420 580 L 520 430 L 640 540 L 690 470" stroke="#2F6E69" strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={900} strokeDashoffset={900 * (1 - clamp((t - 16) / 24))} />
      {wrap(sub, 38).map((l, i) => (
        <text key={i} x={780} y={400 + i * 58} fontFamily={FONT.hand} fontSize={44} fill="#2A2634">
          {typed(l, t, 22 + i * 14, 26)}
        </text>
      ))}
      {[0, 1, 2, 3, 4].map((i) => <rect key={i} x={210} y={760 + i * 36} width={1360 - ((i * 211) % 520)} height={12} rx={6} fill="#B8AE98" opacity={0.8} />)}
    </g>
  );
};

/** A titled bar chart. props: title, bars [{label, text, value (0..1), color}]. */
export const BarsInsert: React.FC<LayerProps> = ({ t, len, title = '', bars = [], dark = false, sub = '' }) => {
  const z = lerp(1, 1.05, clamp(t / len));
  const ink = dark ? '#F6EFE3' : INK;
  return (
    <g transform={`translate(960 540) scale(${z}) translate(-960 -540)`}>
      <Paper dark={dark} />
      <text x={960} y={190} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={84} fill={ink}>
        {typed(title, t, 0, 34)}
      </text>
      <path d="M 300 240 L 1620 240" stroke={ink} strokeWidth={5} strokeLinecap="round" opacity={clamp(t / 12)} />
      {sub ? (
        <text x={960} y={292} textAnchor="middle" fontFamily={FONT.ui} fontSize={32} fill={dark ? '#CFC8D8' : '#5A5266'} opacity={clamp((t - 8) / 10)}>
          {sub}
        </text>
      ) : null}
      {(bars as any[]).map((b, i) => {
        const y = 350 + i * (540 / Math.max(3, bars.length));
        const w = 1000 * (b.value ?? 0.5) * easeOut(clamp((t - 10 - i * 8) / 26));
        const inside = w > 330;
        return (
          <g key={i}>
            <text x={350} y={y + 58} textAnchor="end" fontFamily={FONT.title} fontWeight={700} fontSize={44} fill={ink}>
              {b.label}
            </text>
            {w > 0.5 ? <rect x={370} y={y} width={w} height={84} rx={Math.min(10, w / 2)} fill={b.color ?? ['#E0892A', '#3A6AB0', '#4A9A5A', '#B03A3A'][i % 4]} stroke={dark ? '#000' : INK} strokeWidth={4} /> : null}
            {t > 22 + i * 8 ? (
              <text x={inside ? 392 : 370 + w + 22} y={y + 60} fontFamily={FONT.hand} fontSize={52} fill={inside ? '#fff' : ink} stroke={inside ? INK : 'none'} strokeWidth={0.5} opacity={clamp((t - 22 - i * 8) / 8)}>
                {b.text}
              </text>
            ) : null}
          </g>
        );
      })}
    </g>
  );
};

/** A ring split into parts that sweep in. props: title, parts [{label, text, value (share, adds to 1), color}], center, centerSub, dark. */
export const DonutInsert: React.FC<LayerProps> = ({ t, len, title = '', parts = [], center = '', centerSub = '', dark = true }) => {
  const ink = dark ? '#F6EFE3' : INK;
  const R = 230, C = 2 * Math.PI * R, cx = 640, cy = 600;
  let acc = 0;
  const sweep = easeOut(clamp((t - 6) / 40));
  return (
    <g>
      <Paper dark={dark} />
      <text x={960} y={180} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={84} fill={ink}>
        {typed(title, t, 0, 34)}
      </text>
      <path d="M 300 235 L 1620 235" stroke={ink} strokeWidth={5} strokeLinecap="round" opacity={clamp(t / 12)} />
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={dark ? '#1E1B2A' : '#D9CFB8'} strokeWidth={96} />
      {(parts as any[]).map((p, i) => {
        const a = acc * C;
        const l = Math.max(0, p.value * C * sweep - 4);
        acc += p.value;
        return <circle key={i} cx={cx} cy={cy} r={R} fill="none" stroke={p.color} strokeWidth={96} strokeDasharray={`${l} ${C - l}`} transform={`rotate(${-90 + (a / C) * 360} ${cx} ${cy})`} />;
      })}
      <text x={cx} y={cy + 30} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={110} fill={ink} stroke={dark ? '#000' : INK} strokeWidth={6} paintOrder="stroke" opacity={pop(t, 14, 12)}>
        {center}
      </text>
      <text x={cx} y={cy + 84} textAnchor="middle" fontFamily={FONT.ui} fontSize={32} fill={dark ? '#CFC8D8' : '#5A5266'} opacity={clamp((t - 22) / 10)}>
        {centerSub}
      </text>
      {(parts as any[]).map((p, i) => (
        <g key={i} transform={`translate(1100 ${430 + i * 170})`} opacity={clamp((t - 18 - i * 10) / 10)}>
          <rect width={56} height={56} rx={10} fill={p.color} stroke={dark ? '#000' : INK} strokeWidth={4} />
          <text x={86} y={30} fontFamily={FONT.title} fontWeight={700} fontSize={54} fill={ink}>{p.text}</text>
          <text x={86} y={78} fontFamily={FONT.ui} fontSize={34} fill={dark ? '#CFC8D8' : '#5A5266'}>{p.label}</text>
        </g>
      ))}
    </g>
  );
};

/** A small "Source:" strip at the foot of a card. Added to every insert by withSource when the card carries `src`. */
const SourceStrip: React.FC<{ t: number; len: number; text: string }> = ({ t, len, text }) => {
  const w = Math.min(1760, 100 + (text.length + 8) * 19);
  return (
    <g opacity={clamp((t - 14) / 10) * fadeOut(t, len, 5)}>
      <rect x={960 - w / 2} y={966} width={w} height={64} rx={32} fill="#0B0A10" opacity={0.82} stroke="#F6EFE3" strokeWidth={2} />
      <text x={960} y={1008} textAnchor="middle" fontFamily={FONT.ui} fontSize={30} fill="#F6EFE3">
        <tspan fill="#E9C46A" fontWeight={700}>SOURCE  </tspan>
        {text}
      </text>
    </g>
  );
};
const withSource = (C: React.FC<LayerProps>): React.FC<LayerProps> => (p) => (
  <g>
    <C {...p} />
    {(p as any).src ? <SourceStrip t={p.t} len={p.len} text={(p as any).src} /> : null}
  </g>
);

/** One big number with a label. props: big, label, sub, color, dark. */
export const NumberInsert: React.FC<LayerProps> = ({ t, len, big = '', label = '', sub = '', color = '#E0892A', dark = false }) => {
  const k = pop(t, 0, 12);
  return (
    <g>
      <Paper dark={dark} />
      <Glow x={960} y={500} r={620} kind="warm" o={dark ? 0.35 : 0.18} />
      <g transform={`translate(960 500) scale(${k * lerp(1, 1.06, clamp(t / len))})`}>
        <text textAnchor="middle" y={40} fontFamily={FONT.title} fontWeight={700} fontSize={big.length > 12 ? 190 : 260} fill={color} stroke={dark ? '#000' : INK} strokeWidth={10} paintOrder="stroke">
          {big}
        </text>
      </g>
      <text x={960} y={720} textAnchor="middle" fontFamily={FONT.hand} fontSize={78} fill={dark ? '#F6EFE3' : INK}>
        {typed(label, t, 14, 28)}
      </text>
      {sub ? (
        <text x={960} y={800} textAnchor="middle" fontFamily={FONT.ui} fontSize={36} fill={dark ? '#CFC8D8' : '#5A5266'}>
          {typed(sub, t, 30, 40)}
        </text>
      ) : null}
    </g>
  );
};

/** White handwriting typed onto black, for the turns. props: text (use | for line breaks), size. */
export const TextCardInsert: React.FC<LayerProps> = ({ t, len, text = '', size = 110 }) => {
  const lines = String(text).split('|');
  const total = lines.join('').length;
  const cps = Math.max(10, (total / Math.max(0.5, (len / FPS) * 0.62)));
  let used = 0;
  return (
    <g>
      <Paper dark />
      {lines.map((l, i) => {
        const shown = typed(l, t, Math.round((used / cps) * FPS), cps);
        used += l.length;
        return (
          <text key={i} x={960} y={540 - ((lines.length - 1) * size * 0.6) / 2 + i * size * 1.2} textAnchor="middle" fontFamily={FONT.hand} fontSize={size} fill="#F6EFE3">
            {shown}
          </text>
        );
      })}
    </g>
  );
};

/** A row of years that light up in turn. props: items [{year, text}]. */
export const TimelineInsert: React.FC<LayerProps> = ({ t, len, items = [], title = '' }) => {
  const n = items.length;
  return (
    <g>
      <Paper />
      {title ? (
        <text x={960} y={190} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={76} fill={INK}>
          {typed(title, t, 0, 34)}
        </text>
      ) : null}
      <path d={`M 200 560 L ${200 + 1520 * clamp(t / Math.max(20, len * 0.8))} 560`} stroke={INK} strokeWidth={10} strokeLinecap="round" />
      {(items as any[]).map((it, i) => {
        const x = 260 + (n > 1 ? (1400 * i) / (n - 1) : 700);
        const k = pop(t, 8 + i * 14, 9);
        return (
          <g key={i} transform={`translate(${x} 560) scale(${k})`}>
            <circle r={26} fill="#E0892A" stroke={INK} strokeWidth={5} />
            <text y={-60} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={76} fill={INK}>
              {it.year}
            </text>
            {wrap(it.text ?? '', 18).map((l, j) => (
              <text key={j} y={90 + j * 46} textAnchor="middle" fontFamily={FONT.hand} fontSize={42} fill="#3A3448">
                {l}
              </text>
            ))}
          </g>
        );
      })}
    </g>
  );
};

/** A profile card: a name and a few career lines that appear in turn. props: name, lines [{org, years, role}]. */
export const ProfileInsert: React.FC<LayerProps> = ({ t, len, name = '', lines = [], face = '#E0BFA8' }) => (
  <g>
    <Paper />
    <rect x={260} y={120} width={1400} height={840} rx={24} fill="#FBF8EE" stroke={INK} strokeWidth={6} />
    <rect x={260} y={120} width={1400} height={230} rx={24} fill="#3A6AB0" stroke={INK} strokeWidth={6} />
    <circle cx={420} cy={235} r={84} fill={face} stroke={INK} strokeWidth={6} />
    <circle cx={392} cy={225} r={9} fill={INK} />
    <circle cx={448} cy={225} r={9} fill={INK} />
    <path d="M 392 265 Q 420 288 448 265" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
    <text x={560} y={255} fontFamily={FONT.title} fontWeight={700} fontSize={78} fill="#fff">
      {typed(name, t, 0, 30)}
    </text>
    {(lines as any[]).map((l, i) => {
      const k = pop(t, 16 + i * 16, 9);
      return (
        <g key={i} transform={`translate(330 ${440 + i * 150}) scale(${k})`} style={{ transformOrigin: '0 0' }}>
          <rect width={1260} height={118} rx={14} fill="#EFE6D0" stroke={INK} strokeWidth={4} />
          <rect x={20} y={19} width={80} height={80} rx={14} fill={['#E0892A', '#3A6AB0', '#4A9A5A', '#B03A3A'][i % 4]} stroke={INK} strokeWidth={4} />
          <text x={60} y={74} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={48} fill="#fff">
            {String(l.org ?? '?').slice(0, 1)}
          </text>
          <text x={130} y={52} fontFamily={FONT.title} fontWeight={700} fontSize={42} fill={INK}>
            {l.org}
          </text>
          <text x={130} y={96} fontFamily={FONT.hand} fontSize={38} fill="#4A4258">
            {l.role}
          </text>
          <text x={1230} y={72} textAnchor="end" fontFamily={FONT.ui} fontSize={36} fill="#4A4258">
            {l.years}
          </text>
        </g>
      );
    })}
  </g>
);

const OBJECTS: Record<string, (t: number) => React.ReactNode> = {
  locomotive: (t) => <Locomotive x={960} y={780} s={2.4} t={t} />,
  bulb: () => <Bulb x={960} y={850} s={3.2} face="smile" />,
  vault: () => (
    <g>
      <Vault x={960} y={860} s={2.2} open={1} />
      <GoldBars x={960} y={840} n={6} s={1.5} />
    </g>
  ),
  gold: () => <GoldBars x={960} y={800} n={10} s={2.6} />,
  ship: (t) => <Ship x={960} y={760} s={2.2} t={t} />,
  factory: (t) => <Factory x={960} y={820} s={3.2} t={t} />,
  bank: () => <Columns id="obj-bank" x={960} y={840} w={1000} h={680} n={6} sign="BANK" lit={1} />,
  library: () => (
    <g>
      <Spines x={360} y={180} w={1200} h={640} seed={11} rows={5} />
    </g>
  ),
  bible: () => (
    <g transform="translate(960 600)">
      <rect x={-320} y={-210} width={640} height={420} rx={14} fill="#6A3A2A" stroke={INK} strokeWidth={8} />
      <rect x={-296} y={-186} width={592} height={372} rx={8} fill="#F1E8CC" stroke={INK} strokeWidth={5} />
      <path d="M 0 -186 L 0 186" stroke={INK} strokeWidth={5} />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => (
        <g key={i}>
          <rect x={-270} y={-150 + i * 46} width={240} height={10} fill="#4A4258" opacity={0.75} />
          <rect x={30} y={-150 + i * 46} width={240} height={10} fill="#4A4258" opacity={0.75} />
        </g>
      ))}
      <rect x={-262} y={-186} width={64} height={64} fill="#B03A3A" stroke={INK} strokeWidth={4} />
    </g>
  ),
  bill: () => <Bill x={960} y={560} s={3.4} gold />,
  telegram: () => <Telegram x={960} y={560} s={2.6} text="URGENT" />,
  calendar: () => <Calendar x={960} y={560} s={2.6} />,
  clock: (t) => <Clock x={960} y={540} r={300} t={t} speed={6} />,
  newspaper: () => <Newspaper x={960} y={560} s={1.7} head="EXTRA!" sub="Banks in trouble" rot={-3} />,
  ledger: () => <Ledger x={960} y={560} s={4} />,
  phone: () => <Phone x={960} y={720} s={3.2} ring={0} />,
  coin: () => (
    <g>
      <Coin x={960} y={540} r={240} />
    </g>
  ),
  lemonade: (t) => <LemonadeStand x={960} y={820} s={2.6} t={t} />,
};

/** A big picture of one thing with its name written under it. props: prop (see OBJECTS), label, sub, dark. */
export const ObjectInsert: React.FC<LayerProps> = ({ t, len, prop = 'coin', label = '', sub = '', dark = false }) => {
  const draw = OBJECTS[prop] ?? OBJECTS.coin;
  const z = lerp(1, 1.07, easeInOut(clamp(t / len)));
  return (
    <g>
      <Paper dark={dark} />
      <g transform={`translate(960 480) scale(${z}) translate(-960 -480)`}>{draw(t)}</g>
      <text x={960} y={990} textAnchor="middle" fontFamily={FONT.hand} fontSize={88} fill={dark ? '#F6EFE3' : INK} stroke={dark ? '#000' : '#EFE6D0'} strokeWidth={0} opacity={pop(t, 6, 8)}>
        {typed(label, t, 8, 30)}
      </text>
      {sub ? (
        <text x={960} y={1050} textAnchor="middle" fontFamily={FONT.ui} fontSize={34} fill={dark ? '#CFC8D8' : '#5A5266'}>
          {sub}
        </text>
      ) : null}
    </g>
  );
};

export const INSERTS: LayerMap = {
  map: withSource(MapInsert),
  headline: withSource(HeadlineInsert),
  bars: withSource(BarsInsert),
  donut: withSource(DonutInsert),
  number: withSource(NumberInsert),
  textcard: withSource(TextCardInsert),
  timeline: withSource(TimelineInsert),
  profile: withSource(ProfileInsert),
  object: withSource(ObjectInsert),
};

// ================================================================= text over pictures
/** Handwritten place and date in a corner: "1837, Hartford". props: text, corner (tr, tl, br, bl). */
export const StampText: React.FC<LayerProps> = ({ t, len, text = '', corner = 'tr' }) => {
  const right = corner.endsWith('r');
  const top = corner.startsWith('t');
  const x = right ? 1860 : 60;
  const y = top ? 96 : 1000;
  return (
    <g opacity={fadeOut(t, len) * clamp(t / 4)}>
      <text x={x} y={y} textAnchor={right ? 'end' : 'start'} fontFamily={FONT.hand} fontStyle="italic" fontSize={74} fill="#FFFFFF" stroke="#14101C" strokeWidth={9} paintOrder="stroke">
        {typed(text, t, 0, 30)}
      </text>
    </g>
  );
};

/** A name tag in a pill. props: text, x, y. */
export const NameTag: React.FC<LayerProps> = ({ t, len, text = '', x = 360, y = 930 }) => {
  const k = pop(t, 0, 8) * fadeOut(t, len);
  const w = text.length * 24 + 80;
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`}>
      <rect x={-w / 2} y={-40} width={w} height={80} rx={40} fill="#14101C" opacity={0.86} />
      <rect x={-w / 2} y={-40} width={w} height={80} rx={40} fill="none" stroke="#F6EFE3" strokeWidth={4} />
      <text y={14} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={44} letterSpacing={3} fill="#F6EFE3">
        {text}
      </text>
    </g>
  );
};

/** A key phrase written across the picture, like the line the story turns on. props: text, pos (top, bottom, mid), color. */
export const CaptionText: React.FC<LayerProps> = ({ t, len, text = '', pos = 'bottom', color = '#FFFFFF' }) => {
  const y = pos === 'top' ? 150 : pos === 'mid' ? 560 : 960;
  const lines = wrap(text, 34);
  return (
    <g opacity={fadeOut(t, len, 8)}>
      {lines.map((l, i) => (
        <text key={i} x={960} y={y + i * 92 - ((lines.length - 1) * 92) / (pos === 'bottom' ? 1 : 2)} textAnchor="middle" fontFamily={FONT.hand} fontSize={86} fill={color} stroke="#14101C" strokeWidth={11} paintOrder="stroke">
          {typed(l, t, 3 + i * 18, 32)}
        </text>
      ))}
    </g>
  );
};

/** A speech bubble that types out as the line is spoken. props: text, x, y, w, tail (left/right/down). */
export const BubbleText: React.FC<LayerProps> = ({ t, len, text = '', x = 960, y = 200, w = 760, tail = 'down', tx }) => {
  const lines = wrap(text, Math.floor(w / 30));
  const h = 40 + lines.length * 74;
  const k = pop(t, 0, 7) * fadeOut(t, len, 5);
  const bx = tx ?? (tail === 'left' ? x - w / 2 + 90 : tail === 'right' ? x + w / 2 - 90 : x);
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`}>
      <path d={`M ${bx - x - 34} ${h / 2 - 4} L ${bx - x} ${h / 2 + 70} L ${bx - x + 40} ${h / 2 - 4} Z`} fill="#fff" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={44} fill="#fff" stroke={INK} strokeWidth={5} />
      <rect x={bx - x - 30} y={h / 2 - 12} width={66} height={16} fill="#fff" />
      {lines.map((l, i) => (
        <text key={i} x={-w / 2 + 40} y={-h / 2 + 76 + i * 74 - 10} fontFamily={FONT.hand} fontSize={62} fill={INK}>
          {typed(l, t, 3 + (i ? lines.slice(0, i).join('').length : 0) * 0.8, 26)}
        </text>
      ))}
    </g>
  );
};

/** A number badge that pops in a corner: "$480 MILLION". props: text, sub, x, y. */
export const NumberBadge: React.FC<LayerProps> = ({ t, len, text = '', sub = '', x = 1560, y = 200 }) => {
  const k = pop(t, 0, 9) * fadeOut(t, len);
  const w = Math.max(360, text.length * 52 + 80);
  return (
    <g transform={`translate(${x} ${y}) scale(${k}) rotate(-3)`}>
      <rect x={-w / 2} y={-70} width={w} height={sub ? 168 : 120} rx={24} fill="#FFE27A" stroke={INK} strokeWidth={6} />
      <text y={26} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={78} fill={INK}>
        {text}
      </text>
      {sub ? (
        <text y={78} textAnchor="middle" fontFamily={FONT.hand} fontSize={44} fill="#4A4258">
          {sub}
        </text>
      ) : null}
    </g>
  );
};

/** A label with an arrow to a point on the picture. props: text, x, y (label), ax, ay (arrow tip). */
export const LabelArrow: React.FC<LayerProps> = ({ t, len, text = '', x = 400, y = 200, ax = 600, ay = 500 }) => {
  const k = clamp(t / 10);
  return (
    <g opacity={fadeOut(t, len) * k}>
      <path d={`M ${x} ${y + 36} Q ${(x + ax) / 2 - 60} ${(y + ay) / 2} ${ax} ${ay}`} stroke="#FFE27A" strokeWidth={8} fill="none" strokeLinecap="round" />
      <circle cx={ax} cy={ay} r={13} fill="#FFE27A" stroke="#14101C" strokeWidth={4} />
      <text x={x} y={y} textAnchor="middle" fontFamily={FONT.hand} fontSize={72} fill="#FFFFFF" stroke="#14101C" strokeWidth={10} paintOrder="stroke">
        {typed(text, t, 2, 30)}
      </text>
    </g>
  );
};

export const TEXTS: LayerMap = {
  stamp: StampText,
  nametag: NameTag,
  caption: CaptionText,
  bubble: BubbleText,
  number: NumberBadge,
  label: LabelArrow,
  coins: CoinRain,
  dust: Dust,
  sparks: Sparks,
};
