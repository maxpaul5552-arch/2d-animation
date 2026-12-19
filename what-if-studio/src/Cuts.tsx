import React from 'react';
import { AbsoluteFill, staticFile, useCurrentFrame } from 'remotion';
import { GlTransition } from './engine/gltransition';

// The transition frames for every cut of an episode, back to back (sound/plan_cuts.py writes the list; sound/plan_cuts.py splice
// puts them over the base render). Frame i of this composition is one frame of one transition.
export type CutFrame = { from: string; to: string; p: number; name: string };
export type CutsProps = { frames: CutFrame[] };

export const Cuts: React.FC<CutsProps> = ({ frames }) => {
  const f = useCurrentFrame();
  const c = frames[Math.min(f, frames.length - 1)];
  if (!c) return null;
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlTransition from={staticFile(c.from)} to={staticFile(c.to)} progress={c.p} name={c.name} />
    </AbsoluteFill>
  );
};
