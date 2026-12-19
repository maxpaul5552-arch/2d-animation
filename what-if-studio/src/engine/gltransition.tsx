import React, { useEffect, useRef, useState } from 'react';
import { continueRender, delayRender } from 'remotion';
// @ts-ignore (the package ships plain JS, no types)
import GL_TRANSITIONS from 'gl-transitions';

// A shader transition between two pictures (the gl-transitions collection, 125 of them), drawn on a WebGL canvas.
// Render with `--gl=angle` so headless Chrome has WebGL. `from` and `to` are image URLs (staticFile(...)); `progress`
// is 0..1 and should come from the frame number, so the result is the same on every render.

type Def = { name: string; glsl: string; defaultParams: Record<string, any>; paramsTypes: Record<string, string> };
export const TRANSITIONS: Def[] = GL_TRANSITIONS as Def[];
export const transitionByName = (name: string) => {
  const t = TRANSITIONS.find((x) => x.name.toLowerCase() === name.toLowerCase());
  if (!t) throw new Error(`unknown gl transition "${name}"`);
  return t;
};

const VERT = 'attribute vec2 p; varying vec2 _uv; void main(){ _uv = vec2(0.5 * (p.x + 1.0), 0.5 * (p.y + 1.0)); gl_Position = vec4(p, 0.0, 1.0); }';
const frag = (glsl: string) => `precision highp float; varying vec2 _uv; uniform sampler2D from, to; uniform float progress, ratio;
vec4 getFromColor(vec2 uv){ return texture2D(from, uv); }
vec4 getToColor(vec2 uv){ return texture2D(to, uv); }
${glsl}
void main(){ gl_FragColor = transition(_uv); }`;

const load = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const im = new Image();
    im.crossOrigin = 'anonymous';
    im.onload = () => res(im);
    im.onerror = () => rej(new Error('image failed: ' + src));
    im.src = src;
  });

/** Compile a transition on a scratch canvas; returns the shader log when it does not build (a few use GLSL 3 only). */
export const compileError = (gl: WebGLRenderingContext, d: Def): string | null => {
  const sh = gl.createShader(gl.FRAGMENT_SHADER)!;
  gl.shaderSource(sh, frag(d.glsl));
  gl.compileShader(sh);
  const ok = gl.getShaderParameter(sh, gl.COMPILE_STATUS);
  const log = ok ? null : gl.getShaderInfoLog(sh) ?? 'unknown';
  gl.deleteShader(sh);
  return log;
};

export const GlTransition: React.FC<{ from: string; to: string; progress: number; name: string; width?: number; height?: number }> = ({ from, to, progress, name, width = 1920, height = 1080 }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [imgs, setImgs] = useState<[HTMLImageElement, HTMLImageElement] | null>(null);
  const [h] = useState(() => delayRender('gl-transition images'));

  useEffect(() => {
    let live = true;
    Promise.all([load(from), load(to)])
      .then((r) => live && setImgs(r))
      .catch((e) => {
        console.error(e);
        continueRender(h);
      });
    return () => {
      live = false;
    };
  }, [from, to, h]);

  useEffect(() => {
    if (!imgs || !ref.current) return;
    const gl = ref.current.getContext('webgl', { preserveDrawingBuffer: true });
    if (!gl) {
      console.error('no WebGL: render with --gl=angle');
      continueRender(h);
      return;
    }
    const d = transitionByName(name);
    const mk = (type: number, src: string) => {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(name, gl.getShaderInfoLog(s));
      return s;
    };
    const prog = gl.createProgram()!;
    gl.attachShader(prog, mk(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, mk(gl.FRAGMENT_SHADER, frag(d.glsl)));
    gl.linkProgram(prog);
    gl.useProgram(prog);
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    [imgs[0], imgs[1]].forEach((im, i) => {
      gl.activeTexture(gl.TEXTURE0 + i);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.uniform1i(gl.getUniformLocation(prog, i ? 'to' : 'from'), i);
    });
    gl.uniform1f(gl.getUniformLocation(prog, 'ratio'), width / height);
    gl.uniform1f(gl.getUniformLocation(prog, 'progress'), progress);
    for (const [k, v] of Object.entries(d.defaultParams ?? {})) {
      const u = gl.getUniformLocation(prog, k);
      if (!u) continue;
      const ty = d.paramsTypes[k];
      if (ty === 'float') gl.uniform1f(u, v);
      else if (ty === 'int' || ty === 'bool') gl.uniform1i(u, +v);
      else if (ty === 'vec2') gl.uniform2fv(u, v);
      else if (ty === 'vec3') gl.uniform3fv(u, v);
      else if (ty === 'vec4') gl.uniform4fv(u, v);
    }
    gl.viewport(0, 0, width, height);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    continueRender(h);
  }, [imgs, name, progress, width, height, h]);

  return <canvas ref={ref} width={width} height={height} style={{ width: '100%', height: '100%', display: 'block' }} />;
};
