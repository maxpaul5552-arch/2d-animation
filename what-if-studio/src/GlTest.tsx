import React from 'react';
import { AbsoluteFill, staticFile, useCurrentFrame } from 'remotion';
import { GlTransition } from './engine/gltransition';

// Proof that shader transitions render: frame k shows transition k of the list at 50%, between two generated images.
export const GL_TEST_NAMES = ['CrossWarp', 'CircleOpen', 'DirectionalWipe', 'Dreamy', 'GridFlip', 'PolkaDotsCurtain', 'Ripple', 'SimpleZoom', 'Swap', 'WindowSlices', 'CrossZoom', 'FilmBurn'];

export const GlTest: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlTransition from={staticFile('morgan-full/assets/i01.png')} to={staticFile('morgan-full/assets/i02.png')} progress={0.5} name={GL_TEST_NAMES[f % GL_TEST_NAMES.length]} />
    </AbsoluteFill>
  );
};
