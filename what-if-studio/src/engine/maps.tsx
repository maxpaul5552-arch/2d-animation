import React from 'react';
import { clamp, lerp, backOut, easeInOut } from './anim';
import { FONT } from './fonts';
import { INK } from './props2';

// Hand-drawn style maps, all in code: rough land shapes in a 1000 x 600 box, a few named places, pins that drop in.
// The shapes are deliberately loose doodles, enough to read "that is the UK, that is Switzerland" and nothing more.

type Pt = [number, number];
const path = (pts: Pt[]) => 'M ' + pts.map(([x, y]) => `${x} ${y}`).join(' L ') + ' Z';

export type MapName = 'europe' | 'usa' | 'atlantic';

const LAND = '#E4D5A8';
const LAND2 = '#D8C792';
const SEA = '#BCD3DC';

/** Named places by map: x, y in the 1000 x 600 box. */
export const PLACES: Record<MapName, Record<string, Pt>> = {
  europe: {
    london: [272, 262], belfast: [208, 196], paris: [338, 318], switzerland: [452, 360], germany: [470, 270], rome: [500, 462],
    gottingen: [470, 244], vevey: [432, 370], hartford: [60, 330],
  },
  usa: {
    newyork: [815, 175], hartford: [840, 165], washington: [790, 235], georgia: [770, 362], tennessee: [690, 300], pittsburgh: [735, 195],
    chicago: [630, 175], butte: [260, 105], sanfrancisco: [75, 235], jekyll: [790, 380],
  },
  atlantic: {
    newyork: [330, 220], london: [640, 168], belfast: [590, 150], rome: [700, 250], hartford: [345, 215], southampton: [625, 190],
  },
};

const EUROPE: { name: string; pts: Pt[]; fill: string }[] = [
  { name: 'mainland', fill: LAND, pts: [[300, 300], [350, 270], [390, 215], [450, 190], [520, 195], [580, 170], [660, 190], [720, 250], [700, 330], [650, 400], [600, 440], [560, 520], [520, 540], [490, 500], [470, 440], [430, 410], [380, 430], [330, 410], [290, 370], [296, 330]] },
  { name: 'britain', fill: LAND2, pts: [[255, 175], [290, 150], [305, 185], [292, 222], [318, 248], [305, 292], [272, 312], [236, 296], [252, 258], [236, 220]] },
  { name: 'ireland', fill: LAND, pts: [[190, 200], [220, 182], [232, 215], [215, 245], [186, 236]] },
  { name: 'france', fill: LAND2, pts: [[300, 300], [352, 280], [402, 296], [432, 340], [420, 392], [376, 420], [326, 410], [290, 370], [296, 330]] },
  { name: 'germany', fill: LAND, pts: [[402, 232], [458, 208], [512, 220], [532, 270], [520, 320], [478, 338], [432, 332], [408, 292], [392, 262]] },
  { name: 'switzerland', fill: '#E8B9A5', pts: [[428, 348], [466, 338], [492, 354], [474, 376], [440, 374]] },
  { name: 'italy', fill: LAND2, pts: [[470, 390], [510, 376], [530, 420], [552, 470], [560, 520], [532, 524], [506, 480], [486, 440]] },
];

const USA: Pt[] = [[40, 150], [80, 125], [150, 120], [250, 112], [350, 110], [450, 112], [560, 120], [640, 160], [700, 150], [770, 130], [830, 120], [880, 135], [880, 170], [850, 210], [830, 260], [815, 320], [810, 380], [790, 440], [760, 430], [740, 380], [690, 390], [640, 410], [590, 440], [520, 470], [460, 480], [400, 440], [300, 450], [200, 440], [140, 400], [95, 340], [60, 260]];

const ATLANTIC: { pts: Pt[]; fill: string }[] = [
  { fill: LAND, pts: [[40, 120], [120, 90], [230, 100], [310, 150], [350, 215], [330, 290], [290, 350], [210, 400], [130, 360], [70, 280], [30, 200]] },
  { fill: LAND2, pts: [[580, 120], [640, 105], [690, 135], [730, 190], [750, 270], [720, 360], [670, 420], [610, 380], [600, 310], [570, 240], [560, 170]] },
  { fill: LAND, pts: [[600, 430], [680, 410], [740, 450], [730, 540], [660, 580], [610, 520]] },
];

/** The map itself, with pins. `pins` are { place, label, at } (at in frames from t = 0); `t` is the insert clock. */
export const MapArt: React.FC<{ map: MapName; pins: { place: string; label: string; at: number; color?: string }[]; t: number; len: number; route?: boolean; focus?: string }> = ({ map, pins, t, len, route = false, focus }) => {
  const P = PLACES[map];
  const last = pins[pins.length - 1];
  const fp = P[focus ?? last?.place] ?? [500, 300];
  const z = lerp(1.0, 1.28, easeInOut(clamp(t / len)));
  const cx = lerp(500, fp[0], 0.35 * easeInOut(clamp(t / len)));
  const cy = lerp(300, fp[1], 0.35 * easeInOut(clamp(t / len)));
  return (
    <g>
      <rect x={-300} y={-300} width={2520} height={1680} fill="#EADFC3" />
      <g transform={`translate(960 540) scale(${1.62 * z}) translate(${-cx} ${-cy})`}>
        <rect x={-200} y={-200} width={1400} height={1000} fill={SEA} />
        {Array.from({ length: 10 }).map((_, i) => <path key={i} d={`M ${-100 + i * 140} -200 L ${-100 + i * 140 + 40} 800`} stroke="#A9C4CF" strokeWidth={1.5} opacity={0.6} />)}
        {map === 'europe' ? EUROPE.map((c) => <path key={c.name} d={path(c.pts)} fill={c.fill} stroke={INK} strokeWidth={3} strokeLinejoin="round" />) : null}
        {map === 'usa' ? <path d={path(USA)} fill={LAND} stroke={INK} strokeWidth={3} strokeLinejoin="round" /> : null}
        {map === 'atlantic' ? ATLANTIC.map((c, i) => <path key={i} d={path(c.pts)} fill={c.fill} stroke={INK} strokeWidth={3} strokeLinejoin="round" />) : null}
        {map === 'europe'
          ? [['BRITAIN', 272, 232], ['FRANCE', 358, 372], ['GERMANY', 468, 300], ['ITALY', 518, 500]].map(([n, x, y]) => (
              <text key={n as string} x={x as number} y={y as number} textAnchor="middle" fontFamily={FONT.ui} fontSize={15} fill="#6A5F78" letterSpacing={3} opacity={0.8}>
                {n}
              </text>
            ))
          : null}
        {route && pins.length > 1
          ? (() => {
              const a = P[pins[0].place];
              const b = P[pins[pins.length - 1].place];
              const k = clamp((t - pins[1].at) / 30);
              return (
                <path d={`M ${a[0]} ${a[1]} Q ${(a[0] + b[0]) / 2} ${Math.min(a[1], b[1]) - 90} ${b[0]} ${b[1]}`} stroke="#C0392B" strokeWidth={5} fill="none" strokeDasharray="14 10" pathLength={1} strokeDashoffset={0} opacity={k} />
              );
            })()
          : null}
        {pins.map((p, i) => {
          const pt = P[p.place];
          if (!pt) return null;
          const k = backOut(clamp((t - p.at) / 9));
          const drop = (1 - clamp((t - p.at) / 9)) * -40;
          return (
            <g key={i} transform={`translate(${pt[0]} ${pt[1] + drop}) scale(${k})`}>
              <ellipse cx={0} cy={2} rx={12} ry={4} fill="#000" opacity={0.25} />
              <path d="M 0 0 L -13 -34 A 18 18 0 1 1 13 -34 Z" fill={p.color ?? '#C0392B'} stroke={INK} strokeWidth={3} />
              <circle cy={-40} r={6} fill="#fff" />
              <g transform={`translate(0 18)`}>
                <rect x={-p.label.length * 8.5 - 10} y={-4} width={p.label.length * 17 + 20} height={30} rx={8} fill="#FBF6E6" stroke={INK} strokeWidth={2.5} />
                <text y={18} textAnchor="middle" fontFamily={FONT.title} fontWeight={700} fontSize={20} letterSpacing={2} fill={INK}>
                  {p.label}
                </text>
              </g>
            </g>
          );
        })}
      </g>
      <rect x={30} y={30} width={1860} height={1020} rx={14} fill="none" stroke={INK} strokeWidth={6} opacity={0.7} />
    </g>
  );
};
