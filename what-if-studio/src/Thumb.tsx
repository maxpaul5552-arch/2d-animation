import React from 'react';
import { AbsoluteFill } from 'remotion';
import { ShotFrame } from './engine/episode';
import { FONT } from './engine/fonts';
import { S9 } from './episodes/morgan/shots';

// YouTube thumbnail for "The Banker Who Was the Fed": the old banker at his desk (shot S9, vector so it stays sharp when
// zoomed), a dark fade on the left for the big title, and an "explained like you're 5" pill. 1920 x 1080.
export const Thumb: React.FC = () => {
  const s = 2.5; // zoom on the banker
  const bx = 960; // where he sits in the shot (his head)
  const by = 500;
  return (
    <AbsoluteFill style={{ backgroundColor: '#0E0C1E' }}>
      <AbsoluteFill style={{ transform: `translate(${1390 - bx * s}px, ${560 - by * s}px) scale(${s})`, transformOrigin: '0 0' }}>
        <ShotFrame>
          <S9 t={30} len={108} f={30} />
        </ShotFrame>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(10,8,22,0.98) 0%, rgba(10,8,22,0.96) 44%, rgba(10,8,22,0) 63%)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 72% 52%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.45) 100%)' }} />
      <div style={{ position: 'absolute', left: 70, top: 120, fontFamily: FONT.title, fontWeight: 700, lineHeight: 0.98, textTransform: 'uppercase' }}>
        {[['THE BANKER', '#FFFFFF'], ['WHO WAS', '#FFFFFF'], ['THE FED', '#FFD23F']].map(([t, c]) => (
          <div key={t} style={{ fontSize: 196, color: c, WebkitTextStroke: '10px #0B0A14', paintOrder: 'stroke fill', textShadow: '0 10px 0 rgba(0,0,0,0.5)' }}>{t}</div>
        ))}
      </div>
      <div style={{ position: 'absolute', left: 78, bottom: 96, padding: '16px 36px', borderRadius: 999, background: '#E8505B', border: '6px solid #0B0A14', fontFamily: FONT.title, fontWeight: 700, fontSize: 62, color: '#fff', letterSpacing: 2 }}>1907 · EXPLAINED LIKE YOU'RE 5</div>
    </AbsoluteFill>
  );
};
