import Matter from 'matter-js';

// Deterministic 2D physics for shots: Matter.js is stepped a fixed amount per frame from frame 0, once per config, and
// every frame's positions are kept, so a layer can ask "where is everything at frame t" in any order (Remotion renders
// frames out of order and in parallel) and always gets the same answer.

export type DropConfig = {
  count: number; // objects dropped
  x0: number; // spawn range, left and right
  x1: number;
  y: number; // spawn height (above the picture so they fall in)
  gap: number; // frames between two drops
  floorY: number; // the floor's top surface
  left?: number; // side walls (default: the spawn range widened a little)
  right?: number;
  size: [number, number]; // radius range for coins, half-height range for bills
  shape: 'coin' | 'bill';
  seed: number;
  bounce?: number;
  len: number; // frames to simulate
};
export type Piece = { x: number; y: number; a: number; r: number; on: boolean };

const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

const cache = new Map<string, Piece[][]>();

export const simulateDrop = (c: DropConfig): Piece[][] => {
  const key = JSON.stringify(c);
  const hit = cache.get(key);
  if (hit) return hit;
  const rand = rng(c.seed);
  const engine = Matter.Engine.create({ gravity: { x: 0, y: 1.2, scale: 0.001 } });
  const L = c.left ?? c.x0 - 120;
  const R = c.right ?? c.x1 + 120;
  Matter.Composite.add(engine.world, [
    Matter.Bodies.rectangle((L + R) / 2, c.floorY + 200, R - L + 800, 400, { isStatic: true, restitution: 0.3 }),
    Matter.Bodies.rectangle(L - 200, c.floorY - 400, 400, 1600, { isStatic: true }),
    Matter.Bodies.rectangle(R + 200, c.floorY - 400, 400, 1600, { isStatic: true }),
  ]);
  const bodies: Matter.Body[] = [];
  const radii: number[] = [];
  for (let i = 0; i < c.count; i++) {
    const r = c.size[0] + rand() * (c.size[1] - c.size[0]);
    const x = c.x0 + rand() * (c.x1 - c.x0);
    const opts = { restitution: c.bounce ?? 0.35, friction: 0.5, frictionAir: 0.004, angle: rand() * Math.PI * 2 };
    const b = c.shape === 'coin' ? Matter.Bodies.circle(x, c.y, r, opts) : Matter.Bodies.rectangle(x, c.y, r * 3.2, r * 1.6, opts);
    Matter.Body.setAngularVelocity(b, (rand() - 0.5) * 0.25);
    bodies.push(b);
    radii.push(r);
  }
  const frames: Piece[][] = [];
  for (let f = 0; f < c.len; f++) {
    bodies.forEach((b, i) => {
      if (f === i * c.gap) Matter.Composite.add(engine.world, b);
    });
    Matter.Engine.update(engine, 1000 / 60);
    Matter.Engine.update(engine, 1000 / 60);
    frames.push(bodies.map((b, i) => ({ x: b.position.x, y: b.position.y, a: b.angle, r: radii[i], on: f >= i * c.gap })));
  }
  cache.set(key, frames);
  return frames;
};
