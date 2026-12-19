import React from 'react';
import { AbsoluteFill } from 'remotion';
import { COLOR, FONT, H, W } from './theme';

// Crisp vector UI pieces. Everything is positioned from the canvas centre: (cx, cy) is an offset from the middle of 1920 x 1080.

export const At: React.FC<{ cx: number; cy: number; s?: number; r?: number; o?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ cx, cy, s = 1, r = 0, o = 1, children, style }) => (
  <div style={{ position: 'absolute', left: W / 2 + cx, top: H / 2 + cy, transform: `translate(-50%, -50%) rotate(${r}deg) scale(${s})`, opacity: o, ...style }}>{children}</div>
);

/** A camera: pose (px, py) is the world point shown at the centre, z the zoom. Children are laid out around the centre like everything else. */
export const Camera: React.FC<{ px?: number; py?: number; z?: number; children: React.ReactNode }> = ({ px = 0, py = 0, z = 1, children }) => (
  <AbsoluteFill style={{ transform: `translate(${-px * z}px, ${-py * z}px) scale(${z})`, transformOrigin: '50% 50%' }}>{children}</AbsoluteFill>
);

/** Three clean 16:9 backgrounds drawn in code; `shift` is a light parallax in px. */
export const Bg: React.FC<{ v: 1 | 2 | 3; shift?: number }> = ({ v, shift = 0 }) => {
  const glow = v === 1 ? [COLOR.accent, 0.22, 560, -260] : v === 2 ? [COLOR.blue, 0.16, 300, 260] : [COLOR.accent, 0.2, -300, -200];
  return (
    <AbsoluteFill style={{ background: `linear-gradient(160deg, ${COLOR.bg} 0%, ${COLOR.bg2} 100%)` }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id={`bgGlow${v}`} cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor={glow[0] as string} stopOpacity={glow[1] as number} />
            <stop offset="100%" stopColor={glow[0] as string} stopOpacity={0} />
          </radialGradient>
          <pattern id={`bgGrid${v}`} width={80} height={80} patternUnits="userSpaceOnUse">
            <path d="M 80 0 L 0 0 0 80" fill="none" stroke={COLOR.line} strokeWidth={1} opacity={0.35} />
          </pattern>
        </defs>
        <rect width={W} height={H} fill={`url(#bgGrid${v})`} transform={`translate(${shift * 0.4} 0)`} />
        <circle cx={W / 2 + (glow[2] as number) + shift} cy={H / 2 + (glow[3] as number)} r={760} fill={`url(#bgGlow${v})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const LogoMark: React.FC<{ size?: number; draw?: number }> = ({ size = 120, draw = 1 }) => (
  <svg width={size} height={size} viewBox="0 0 120 120">
    <defs>
      <linearGradient id="lmGrad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor={COLOR.accent2} />
        <stop offset="100%" stopColor={COLOR.accent} />
      </linearGradient>
    </defs>
    <rect width={120} height={120} rx={30} fill="url(#lmGrad)" />
    <circle cx={36} cy={60} r={13} fill="#fff" />
    <circle cx={84} cy={60} r={13} fill="#fff" opacity={0.55} />
    <path d="M 36 47 Q 60 14 84 47" fill="none" stroke="#fff" strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
    <path d="M 74 38 L 85 47 L 72 52" fill="none" stroke="#fff" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={draw > 0.95 ? 1 : 0} />
  </svg>
);

export const TaskCard: React.FC<{ label: string; w?: number; h?: number; tone?: string }> = ({ label, w = 380, h = 76, tone = COLOR.accent }) => (
  <div style={{ width: w, height: h, borderRadius: 18, background: COLOR.panel2, border: `2px solid ${COLOR.line}`, boxShadow: '0 14px 30px rgba(0,0,0,0.45)', display: 'flex', alignItems: 'center', gap: 18, padding: '0 24px', boxSizing: 'border-box' }}>
    <div style={{ width: 22, height: 22, borderRadius: 7, border: `3px solid ${tone}` }} />
    <div style={{ fontFamily: FONT.ui, fontWeight: 600, fontSize: 28, color: COLOR.text }}>{label}</div>
  </div>
);

/** The open-tasks counter. `glow` 0..1 is the soft red glow around it. */
export const Counter: React.FC<{ value: number; glow: number; w?: number; zero?: boolean }> = ({ value, glow, w = 340, zero = false }) => {
  const tone = zero ? COLOR.ok : COLOR.red;
  return (
    <div style={{ width: w, borderRadius: 22, background: COLOR.panel, border: `2px solid ${zero ? COLOR.ok : COLOR.line}`, boxShadow: `0 0 ${20 + glow * 70}px ${glow * 14}px ${zero ? 'rgba(45,212,167,0.35)' : `rgba(255,77,94,${0.55 * glow})`}`, padding: '16px 28px', boxSizing: 'border-box' }}>
      <div style={{ fontFamily: FONT.ui, fontWeight: 600, fontSize: 24, color: COLOR.mute, letterSpacing: 1 }}>Open tasks</div>
      <div style={{ fontFamily: FONT.head, fontWeight: 700, fontSize: 84, lineHeight: 1.05, color: tone, fontVariantNumeric: 'tabular-nums' }}>{value}</div>
    </div>
  );
};

export const Window: React.FC<{ w: number; h: number; title: string; children?: React.ReactNode; hot?: boolean }> = ({ w, h, title, children, hot }) => (
  <div style={{ width: w, height: h, borderRadius: 22, background: COLOR.panel, border: `2px solid ${hot ? COLOR.accent : COLOR.line}`, boxShadow: '0 30px 70px rgba(0,0,0,0.5)', overflow: 'hidden' }}>
    <div style={{ height: 56, background: COLOR.panel2, display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px' }}>
      {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <div key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />)}
      <div style={{ marginLeft: 16, fontFamily: FONT.ui, fontWeight: 600, fontSize: 22, color: COLOR.mute }}>{title}</div>
    </div>
    <div style={{ position: 'relative', height: h - 56 }}>{children}</div>
  </div>
);

export const Row: React.FC<{ cells: string[]; hot?: boolean; w: number; head?: boolean; tone?: string }> = ({ cells, hot, w, head, tone }) => (
  <div style={{ height: 56, width: w, boxSizing: 'border-box', display: 'flex', alignItems: 'center', padding: '0 26px', gap: 18, borderBottom: `1px solid ${COLOR.line}`, background: hot ? 'rgba(124,92,255,0.28)' : head ? 'rgba(255,255,255,0.04)' : 'transparent' }}>
    {tone ? <div style={{ width: 12, height: 12, borderRadius: 6, background: tone }} /> : null}
    {cells.map((c, i) => (
      <div key={i} style={{ flex: i === 0 ? 1.3 : 1, fontFamily: FONT.ui, fontWeight: head ? 700 : 500, fontSize: 22, color: head ? COLOR.mute : COLOR.text, whiteSpace: 'nowrap', overflow: 'hidden' }}>{c}</div>
    ))}
  </div>
);

export const CursorArrow: React.FC<{ s?: number }> = ({ s = 1 }) => (
  <svg width={44} height={52} viewBox="0 0 44 52" style={{ transform: `scale(${s})`, transformOrigin: '4px 4px', filter: 'drop-shadow(0 4px 6px rgba(0,0,0,0.5))' }}>
    <path d="M 4 4 L 4 40 L 14 31 L 21 47 L 29 43 L 22 28 L 35 28 Z" fill="#fff" stroke="#0A0E1A" strokeWidth={3} strokeLinejoin="round" />
  </svg>
);

/** A check that draws itself. p 0..1 */
export const Check: React.FC<{ p: number; size?: number }> = ({ p, size = 44 }) => (
  <svg width={size} height={size} viewBox="0 0 44 44" style={{ transform: `scale(${0.6 + 0.4 * Math.min(1, p * 1.4)})` }}>
    <circle cx={22} cy={22} r={20} fill={COLOR.ok} opacity={Math.min(1, p * 3)} />
    <path d="M 12 23 L 19 30 L 32 15" fill="none" stroke="#06231B" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, Math.max(0, (p - 0.25) / 0.75))} />
  </svg>
);
