import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';
import { loadFont as loadGrotesk } from '@remotion/google-fonts/SpaceGrotesk';
import { COLOR, H, SCENE, W } from './theme';
import { Scene1 } from './Scene1';
import { Scene2 } from './Scene2';
import { Scene34 } from './Scene34';
import { Scene5 } from './Scene5';

/** Holds the first frame until both fonts are in: a fallback font is a bug. */
export const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    const inter = loadInter('normal', { weights: ['400', '500', '600', '700'], subsets: ['latin'] });
    const grotesk = loadGrotesk('normal', { weights: ['500', '700'], subsets: ['latin'] });
    Promise.all([inter.waitUntilDone(), grotesk.waitUntilDone(), document.fonts.ready])
      .catch((e) => console.error('font load failed', e))
      .finally(() => continueRender(handle));
  }, [handle]);
};

/** The 1920 x 1080 master. `audio` false renders it silent (the cutdowns reuse it). */
export const Launch: React.FC<{ audio?: boolean }> = ({ audio = true }) => {
  useFonts();
  return (
    <AbsoluteFill style={{ backgroundColor: COLOR.bg, width: W, height: H, overflow: 'hidden' }}>
      <Sequence from={SCENE.s1[0]} durationInFrames={SCENE.s1[1] - SCENE.s1[0]}><Scene1 /></Sequence>
      <Sequence from={SCENE.s2[0]} durationInFrames={SCENE.s2[1] - SCENE.s2[0]}><Scene2 /></Sequence>
      <Sequence from={SCENE.s3[0]} durationInFrames={SCENE.s5[0] + 24 - SCENE.s3[0]}><Scene34 /></Sequence>
      <Sequence from={SCENE.s5[0]} durationInFrames={SCENE.s5[1] - SCENE.s5[0]}><Scene5 /></Sequence>
      {audio ? (
        <>
          <Audio src={staticFile('music.wav')} volume={0.55} />
          <Audio src={staticFile('sfx.wav')} volume={0.9} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};

/** The same scenes, re-framed: they are positioned from the centre, so a crop of the middle keeps everything important. */
export const Reframed: React.FC<{ width: number; height: number }> = ({ width, height }) => (
  <AbsoluteFill style={{ backgroundColor: COLOR.bg }}>
    <div style={{ position: 'absolute', left: (width - W) / 2, top: (height - H) / 2, width: W, height: H, transform: 'scale(0.78)', transformOrigin: '50% 50%' }}>
      <Launch audio />
    </div>
  </AbsoluteFill>
);
