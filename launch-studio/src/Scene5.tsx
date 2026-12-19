import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { BRAND, COLOR, FONT } from './theme';
import { enter, inOut, outSoft, prog, sway } from './motion';
import { At, Bg, Camera, LogoMark } from './ui';

// Scene 5 · Logo + CTA, local frames 0-300. The board scales away (Scene34 plays its exit over the first 24 frames), the logo
// builds, the tagline lands word by word with an offset, the CTA pops, and everything keeps drifting to the end. Gentle push-in.

export const T5 = { logo: 20, name: 52, tagline: 96, cta: 176 };

export const Scene5: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1 + 0.05 * inOut(prog(f, 0, 300));
  const words = BRAND.tagline.split(' ');
  const line1 = words.slice(0, 5);
  const line2 = words.slice(5);
  const word = (w: string, i: number) => {
    const at = T5.tagline + i * 5;
    return <span key={i} style={{ display: 'inline-block', opacity: Math.min(1, prog(f, at, 10)), transform: `translateY(${(1 - enter(f, at, 30)) * 30}px)` }}>{w}</span>;
  };
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', inset: 0, opacity: outSoft(prog(f, 0, 24)) }}><Bg v={1} shift={-f * 0.15} /></div>
      <Camera z={z}>
        <At cx={0} cy={-190 + sway(f, 4, 200)} s={enter(f, T5.logo, 36) * (1 + 0.02 * Math.sin(prog(f, 0, 300) * Math.PI))} o={Math.min(1, prog(f, T5.logo, 8))}>
          <LogoMark size={150} draw={inOut(prog(f, T5.logo + 6, 40))} />
        </At>
        <At cx={0} cy={-45}>
          <div style={{ display: 'flex' }}>
            {BRAND.name.split('').map((c, i) => {
              const at = T5.name + i * 3;
              return <span key={i} style={{ display: 'inline-block', fontFamily: FONT.head, fontWeight: 700, fontSize: 112, color: COLOR.text, opacity: Math.min(1, prog(f, at, 8)), transform: `translateY(${(1 - enter(f, at, 30)) * 40}px)` }}>{c}</span>;
            })}
          </div>
        </At>
        <At cx={0} cy={90}>
          <div style={{ fontFamily: FONT.ui, fontWeight: 500, fontSize: 46, color: COLOR.mute, textAlign: 'center', lineHeight: 1.3 }}>
            <div style={{ display: 'flex', gap: 14, justifyContent: 'center' }}>{line1.map((w, i) => word(w, i))}</div>
            <div style={{ display: 'flex', gap: 14, justifyContent: 'center' }}>{line2.map((w, i) => word(w, i + line1.length))}</div>
          </div>
        </At>
        <At cx={0} cy={250} s={enter(f, T5.cta, 30) * (1 + 0.012 * Math.sin(f / 30))} o={Math.min(1, prog(f, T5.cta, 8))}>
          <div style={{ padding: '22px 44px', borderRadius: 999, background: COLOR.accent, fontFamily: FONT.ui, fontWeight: 700, fontSize: 38, color: '#fff', boxShadow: `0 0 ${40 + 20 * Math.sin(f / 24)}px rgba(124,92,255,0.55)` }}>{BRAND.cta}</div>
        </At>
      </Camera>
    </AbsoluteFill>
  );
};
