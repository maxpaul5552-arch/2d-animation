import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { ShotFrame } from './engine/episode';
import { CoinRain, Dust, Sparks } from './engine/fx';

// Proof for the physics and particle layers: a picture with coins, dust and a spark burst on it. Frame f is the layers' clock.
export const FxTest: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <Img src={staticFile('morgan-full/assets/i03.png')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      <AbsoluteFill>
        <ShotFrame>
        <Dust t={f} len={400} f={f} />
        <CoinRain t={f} len={400} f={f} count={40} gap={3} />
        <Sparks t={f - 20} len={400} f={f} x={960} y={420} />
        </ShotFrame>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
