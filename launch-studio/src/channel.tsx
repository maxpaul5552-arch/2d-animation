import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { arc, enter, inOut, lerp, outSoft, prog, sway } from './motion';
import { useFonts } from './Launch';

// Channel kit for "The Money Case": profile picture (800 x 800), banner (2560 x 1440, text kept inside YouTube's 1546 x 423 safe
// area) and a 6 s animated banner / channel intro (1920 x 1080 at 30 fps). Original artwork, all drawn in code.

export const CH = {
  name: 'THE MONEY CASE',
  tagline: 'Big money stories. Explained simply.',
  navy: '#0A1126',
  navy2: '#131C3D',
  gold: '#F2B93B',
  goldDark: '#8A6212',
  cream: '#F6F0E0',
  line: '#26335F',
};
const HEAD = '"Space Grotesk", sans-serif';
const UI = '"Inter", sans-serif';

/** The mark: a gold coin under a magnifying glass (a money story under investigation). */
export const CaseMark: React.FC<{ size: number; glass?: number }> = ({ size, glass = 1 }) => (
  <svg width={size} height={size} viewBox="0 0 200 200" style={{ overflow: 'visible' }}>
    <defs>
      <linearGradient id="coinG" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#FFE08A" />
        <stop offset="100%" stopColor={CH.gold} />
      </linearGradient>
    </defs>
    <circle cx={90} cy={92} r={64} fill="url(#coinG)" stroke={CH.goldDark} strokeWidth={7} />
    <circle cx={90} cy={92} r={49} fill="none" stroke={CH.goldDark} strokeWidth={3.5} opacity={0.7} />
    <text x={90} y={116} textAnchor="middle" fontFamily={HEAD} fontWeight={700} fontSize={78} fill={CH.goldDark}>$</text>
    <g opacity={glass} transform={`translate(${(1 - glass) * 40} ${(1 - glass) * 40})`}>
      <circle cx={128} cy={128} r={36} fill="rgba(255,255,255,0.12)" stroke={CH.cream} strokeWidth={10} />
      <path d="M 154 154 L 190 190" stroke={CH.cream} strokeWidth={15} strokeLinecap="round" />
      <path d="M 108 116 Q 114 104 128 102" stroke="#fff" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.7} />
    </g>
  </svg>
);

const Backdrop: React.FC<{ w: number; h: number; shift?: number }> = ({ w, h, shift = 0 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(150deg, ${CH.navy} 0%, ${CH.navy2} 100%)` }}>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: 'absolute', inset: 0 }}>
      <defs>
        <pattern id="chGrid" width={90} height={90} patternUnits="userSpaceOnUse">
          <path d="M 90 0 L 0 0 0 90" fill="none" stroke={CH.line} strokeWidth={1.5} opacity={0.45} />
        </pattern>
        <radialGradient id="chGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={CH.gold} stopOpacity={0.2} />
          <stop offset="100%" stopColor={CH.gold} stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={w} height={h} fill="url(#chGrid)" transform={`translate(${shift * 0.4} 0)`} />
      <circle cx={w / 2 + shift} cy={h / 2} r={Math.min(w, h) * 0.62} fill="url(#chGlow)" />
    </svg>
  </AbsoluteFill>
);

export const Avatar: React.FC = () => {
  useFonts();
  return (
    <AbsoluteFill style={{ backgroundColor: CH.navy }}>
      <Backdrop w={800} h={800} />
      <div style={{ position: 'absolute', left: 130, top: 128 }}><CaseMark size={500} /></div>
    </AbsoluteFill>
  );
};

export const Banner: React.FC = () => {
  useFonts();
  return (
    <AbsoluteFill style={{ backgroundColor: CH.navy }}>
      <Backdrop w={2560} h={1440} />
      {/* scattered coins outside the safe area, so the edges are not empty on a TV */}
      {[[260, 240, 120], [2300, 1180, 150], [2250, 220, 90], [330, 1160, 100], [1280, 120, 70], [1280, 1330, 80]].map(([x, y, s], i) => (
        <div key={i} style={{ position: 'absolute', left: x - s / 2, top: y - s / 2, opacity: 0.16 }}><CaseMark size={s} glass={0} /></div>
      ))}
      {/* safe area: 1546 x 423 in the middle */}
      <div style={{ position: 'absolute', left: 507, top: 508, width: 1546, height: 423, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 56 }}>
        <CaseMark size={300} />
        <div>
          <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 124, color: CH.cream, letterSpacing: 4, lineHeight: 1 }}>THE MONEY</div>
          <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 124, color: CH.gold, letterSpacing: 4, lineHeight: 1.05 }}>CASE</div>
          <div style={{ marginTop: 16, fontFamily: UI, fontWeight: 500, fontSize: 40, color: '#B9C2E0' }}>{CH.tagline}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** 6 s animated banner / intro: the coin drops in, the magnifier arcs over it, the name types on, the tagline follows. 30 fps. */
export const ChannelIntro: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  const drop = enter(f, 6, 24);
  const [gx, gy] = arc([260, 240], [0, 0], inOut(prog(f, 28, 30)), 0.2);
  const glass = prog(f, 28, 14);
  const name = CH.name.split('');
  const zoom = lerp(1, 1.05, inOut(prog(f, 0, 180)));
  return (
    <AbsoluteFill style={{ backgroundColor: CH.navy }}>
      <Backdrop w={1920} h={1080} shift={-f * 0.3} />
      <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
        <div style={{ position: 'absolute', left: 960 - 190, top: 300 + lerp(-520, 0, drop) + sway(f, 5, 120) - 130, opacity: Math.min(1, prog(f, 6, 6)) }}>
          <svg width={380} height={380} viewBox="0 0 200 200" style={{ overflow: 'visible' }}>
            <CaseMarkInner glassX={gx} glassY={gy} glass={glass} />
          </svg>
        </div>
        <div style={{ position: 'absolute', top: 640, width: 1920, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 104, letterSpacing: 6, color: CH.cream }}>
          {name.map((c, i) => (
            <span key={i} style={{ display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, prog(f, 62 + i * 3, 6)), transform: `translateY(${(1 - enter(f, 62 + i * 3, 18)) * 40}px)`, color: i >= 4 && i < 9 ? CH.gold : CH.cream }}>{c}</span>
          ))}
        </div>
        <div style={{ position: 'absolute', top: 790, width: 1920, textAlign: 'center', fontFamily: UI, fontWeight: 500, fontSize: 44, color: '#B9C2E0', opacity: outSoft(prog(f, 110, 24)), transform: `translateY(${(1 - outSoft(prog(f, 110, 24))) * 20}px)` }}>{CH.tagline}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** The coin with the glass placed by the caller (so it can arc in). */
const CaseMarkInner: React.FC<{ glassX: number; glassY: number; glass: number }> = ({ glassX, glassY, glass }) => (
  <>
    <defs>
      <linearGradient id="coinG2" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#FFE08A" />
        <stop offset="100%" stopColor={CH.gold} />
      </linearGradient>
    </defs>
    <circle cx={90} cy={92} r={64} fill="url(#coinG2)" stroke={CH.goldDark} strokeWidth={7} />
    <circle cx={90} cy={92} r={49} fill="none" stroke={CH.goldDark} strokeWidth={3.5} opacity={0.7} />
    <text x={90} y={116} textAnchor="middle" fontFamily={HEAD} fontWeight={700} fontSize={78} fill={CH.goldDark}>$</text>
    <g opacity={glass} transform={`translate(${glassX / 3.2} ${glassY / 3.2})`}>
      <circle cx={128} cy={128} r={36} fill="rgba(255,255,255,0.12)" stroke={CH.cream} strokeWidth={10} />
      <path d="M 154 154 L 190 190" stroke={CH.cream} strokeWidth={15} strokeLinecap="round" />
    </g>
  </>
);
