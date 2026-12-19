import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ShotFrame } from './engine/episode';
import { TEXTS } from './engine/overlays';

// The effect frames for the whole episode on a transparent background (sound/plan_fx.py writes the list). Frame i is one frame
// of one effect, at that effect's own clock t.
export type FxFrame = { kind: string; t: number; len: number; props: Record<string, unknown> };
export type FxOverlayProps = { frames: FxFrame[] };

export const FxOverlay: React.FC<FxOverlayProps> = ({ frames }) => {
  const f = useCurrentFrame();
  const c = frames[Math.min(f, frames.length - 1)];
  const L = c ? TEXTS[c.kind] : undefined;
  return (
    <AbsoluteFill>
      <ShotFrame>{c && L ? <L t={c.t} len={c.len} f={c.t} {...c.props} /> : null}</ShotFrame>
    </AbsoluteFill>
  );
};
