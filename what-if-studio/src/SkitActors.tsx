import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Hero, basePose, poseAt, joints, LEG_LEN, type Pose, type Expr } from './engine/rig';
import { CZ, JUDGE, GUARD } from './episodes/cz-binance/cast';
import { BANKER_A, LAWYER } from './episodes/morgan-full/cast';
import { INK } from './engine/props2';

// The sentencing skit (Binance video, narration 311.9-333.5 s) acted by our rig characters. Each actor renders on its
// own transparent 800x900 canvas, feet at the bottom centre, as a PNG sequence that Blender maps onto a flat card in
// the 3D courtroom (../skit-test/build_court.py). Frame numbers are skit frames at 30 fps; the shots start at
// A 0, B 180, C 240, D 300, E 414, F 516, and the clip ends at 648.
export const SKIT_FRAMES = 648;
const X = 400;
const FLOOR = 880;
const S = 1.9;
const HIP = FLOOR - LEG_LEN * S;

type K = { f: number; p: Partial<Pose> };
const idle = (f: number, seed: number, p: Pose): Pose => ({
  ...p,
  y: p.y + Math.sin(f / 14 + seed) * 2.5,
  tilt: p.tilt + Math.sin(f / 19 + seed) * 1.3,
  headTilt: p.headTilt + Math.sin(f / 23 + seed * 2) * 2,
  blink: (f + seed * 37) % 96 < 3 ? 1 : p.blink,
});
const start: Pose = { ...basePose, x: X, y: HIP, scale: S };
const face = (f: number, keys: [number, Expr][]) => {
  let e = keys[0][1];
  let blink = 0;
  keys.forEach(([k, x], i) => {
    if (f >= k) e = x;
    if (i > 0 && f >= k - 2 && f < k + 1) blink = 1; // a face change happens through a blink
  });
  return { expr: e, blink };
};
const posed = (f: number, seed: number, keys: K[], faces: [number, Expr][]) => {
  const p = poseAt(f, keys, start);
  const fc = face(f, faces);
  return idle(f, seed, { ...p, expr: fc.expr, blink: Math.max(p.blink, fc.blink) });
};

/** Walking toward the camera: the legs step in place, the body bobs, the arms swing. */
const frontWalk = (f: number, p: Pose): Pose => {
  const ph = f * 0.42;
  const s = Math.sin(ph);
  return {
    ...p,
    y: HIP - Math.abs(Math.cos(ph)) * 8,
    legL: { a: 10 + 14 * s, b: -Math.max(0, 30 * s) },
    legR: { a: -10 + 14 * s, b: -Math.max(0, -30 * s) },
    armL: { a: 14 - 16 * s, b: -10 },
    armR: { a: 14 + 16 * s, b: -10 },
    headTilt: 3 * Math.sin(ph * 2),
  };
};

const ACTORS: Record<string, { look: any; pose: (f: number) => Pose; gavel?: boolean }> = {
  cz: {
    look: CZ,
    pose: (f) => {
      const p = posed(
        f,
        1,
        [
          { f: 0, p: { look: 0.4, yaw: 0.25, armL: { a: 12, b: -10 }, armR: { a: 12, b: -10 } } },
          { f: 186, p: { look: -0.6, yaw: -0.15, headTilt: -4 } }, // turns to the prosecutor
          { f: 246, p: { look: 0.3, yaw: 0.2, headTilt: 3 } }, // back to his lawyer
          { f: 306, p: { look: 0.5, yaw: 0.25, headTilt: -6 } }, // up at the judge
          { f: 384, p: { squash: 0 } },
          { f: 388, p: { squash: -0.08, armL: { a: 30, b: -40 }, armR: { a: 30, b: -40 } } }, // the gavel makes him jump
          { f: 400, p: { squash: 0, armL: { a: 12, b: -10 }, armR: { a: 12, b: -10 } } },
          { f: 414, p: { look: 0, yaw: 0, headTilt: -8 } }, // behind the fence, head down
          { f: 500, p: { headTilt: -8 } },
          { f: 516, p: { headTilt: 0 } },
        ],
        [[0, 'neutral'], [188, 'worried'], [250, 'neutral'], [384, 'shock'], [414, 'worried'], [560, 'happy']],
      );
      return f >= 516 ? frontWalk(f, p) : p;
    },
  },
  judge: {
    look: JUDGE,
    gavel: true,
    pose: (f) =>
      posed(
        f,
        2,
        [
          { f: 0, p: { look: 0, headTilt: 0, armR: { a: 40, b: -70 }, armL: { a: 30, b: -60 } } },
          { f: 200, p: { look: 0.6, headTilt: 5 } }, // listens to the prosecutor
          { f: 255, p: { look: -0.6, headTilt: -5 } }, // then to the defence
          { f: 330, p: { look: 0, headTilt: 0, armR: { a: 40, b: -70 } } },
          { f: 372, p: { armR: { a: 155, b: 20 }, tilt: -3 } }, // gavel up
          { f: 384, p: { armR: { a: 70, b: -10 }, tilt: 2 } }, // and down: "four months"
          { f: 396, p: { armR: { a: 75, b: -15 }, tilt: 0 } },
        ],
        [[0, 'neutral'], [330, 'smug'], [384, 'cool']],
      ),
  },
  pros: {
    look: BANKER_A,
    pose: (f) =>
      posed(
        f,
        3,
        [
          { f: 0, p: { yaw: -0.3, look: -0.5 } },
          { f: 178, p: { armL: { a: 12, b: -8 } } },
          { f: 190, p: { armL: { a: 92, b: 0 }, handL: 'point', tilt: -4, yaw: -0.4 } }, // points at CZ: three years
          { f: 236, p: { armL: { a: 88, b: -4 } } },
          { f: 256, p: { armL: { a: 12, b: -8 }, handL: 'open', tilt: 0 } },
        ],
        [[0, 'neutral'], [184, 'smug'], [270, 'neutral'], [384, 'happy']],
      ),
  },
  lawyer: {
    look: LAWYER,
    pose: (f) =>
      posed(
        f,
        4,
        [
          { f: 0, p: { yaw: 0.2, look: 0.4 } },
          { f: 238, p: { armL: { a: 12, b: -8 }, armR: { a: 12, b: -8 } } },
          { f: 252, p: { armL: { a: 75, b: -35 }, armR: { a: 75, b: -35 }, tilt: 2, headTilt: 6 } }, // no prison at all
          { f: 290, p: { armL: { a: 70, b: -40 }, armR: { a: 70, b: -40 } } },
          { f: 306, p: { armL: { a: 12, b: -8 }, armR: { a: 12, b: -8 }, tilt: 0, headTilt: 0 } },
        ],
        [[0, 'neutral'], [244, 'worried'], [384, 'oops']],
      ),
  },
  guard: {
    look: GUARD,
    pose: (f) =>
      posed(
        f,
        5,
        [
          { f: 0, p: { yaw: -0.2, look: -0.3 } },
          { f: 512, p: { armR: { a: 12, b: -8 } } },
          { f: 528, p: { armR: { a: 80, b: -20 }, yaw: 0.3, look: 0.4 } }, // waves him out
          { f: 600, p: { armR: { a: 60, b: -30 } } },
        ],
        [[0, 'neutral'], [528, 'smug']],
      ),
  },
};

/** A wooden gavel held in the right hand: the handle follows the forearm, the head sits across its end. */
const Gavel: React.FC<{ pose: Pose }> = ({ pose }) => {
  const j = joints(pose).armR;
  const ang = Math.atan2(j.end.y - j.mid.y, j.end.x - j.mid.x);
  const tip = { x: j.end.x + Math.cos(ang) * 46, y: j.end.y + Math.sin(ang) * 46 };
  const deg = (ang * 180) / Math.PI;
  return (
    <g transform={`translate(${pose.x} ${pose.y}) scale(${pose.scale})`}>
      <path d={`M ${j.end.x - Math.cos(ang) * 6} ${j.end.y - Math.sin(ang) * 6} L ${tip.x} ${tip.y}`} stroke={INK} strokeWidth={11} strokeLinecap="round" />
      <path d={`M ${j.end.x - Math.cos(ang) * 6} ${j.end.y - Math.sin(ang) * 6} L ${tip.x} ${tip.y}`} stroke="#8A5A2E" strokeWidth={6} strokeLinecap="round" />
      <g transform={`translate(${tip.x} ${tip.y}) rotate(${deg})`}>
        <rect x={-10} y={-22} width={20} height={44} rx={5} fill="#7A4A22" stroke={INK} strokeWidth={4} />
      </g>
    </g>
  );
};

export const SkitActor: React.FC<{ who: string }> = ({ who }) => {
  const f = useCurrentFrame();
  const a = ACTORS[who];
  const pose = a.pose(f);
  return (
    <AbsoluteFill>
      <svg width={800} height={900} viewBox="0 0 800 900">
        <Hero look={a.look} pose={pose} shadow={0} />
        {a.gavel ? <Gavel pose={pose} /> : null}
      </svg>
    </AbsoluteFill>
  );
};
export const SKIT_ACTORS = Object.keys(ACTORS);
