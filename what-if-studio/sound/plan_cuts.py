"""Shader transitions on the cuts between our shots and the generated scenes (the 48 inserts in timeline.json).

python sound/plan_cuts.py plan [limit_frames]   cut list -> out/cuts/plan.json (limit_frames: only cuts before it, for a sample)
python sound/plan_cuts.py extract               pull the frames the transitions need out of the base render -> public/cuts/
  (then)  npx remotion render src/index.ts Cuts out/cuts/trans.mp4 --props=out/cuts/plan.json --gl=angle ...
python sound/plan_cuts.py splice OUT.mp4        replace the frames around every cut with the transition frames, keep the audio

Each cut gets a window of T frames centred on it. In the window the outgoing picture keeps playing until the cut and
then holds its last frame, the incoming one holds its first frame until the cut and then plays, so the picture never
jumps and the video keeps its length (the audio stays in sync, untouched). Run from the studio folder.
"""
import json, pathlib, subprocess, sys

FPS = 30
T = 12  # frames in a transition (0.4 s)
H = T // 2
BASE = 'out/morgan-full/morgan-full-v2-extra-scenes.mp4'
NAMES = ['CrossWarp', 'Dreamy', 'SimpleZoom', 'DirectionalWipe', 'CircleOpen', 'WindowSlices', 'CrossZoom', 'Ripple']
root = pathlib.Path('.')
(root / 'out/cuts').mkdir(parents=True, exist_ok=True)


def ease(x):
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def plan(limit=None):
    tl = json.loads((root / 'src/episodes/morgan-full/timeline.json').read_text(encoding='utf-8'))
    cuts = sorted({c for i in tl['inserts'] for c in (i['a'], i['b'])})
    cuts = [c for c in cuts if c - H >= 0 and c + H <= tl['total'] and (limit is None or c + H <= limit)]
    for a, b in zip(cuts, cuts[1:]):
        assert b - a >= T, f'cuts {a} and {b} are closer than a transition'
    need = sorted({f for c in cuts for f in range(c - H, c + H)})
    idx = {f: n + 1 for n, f in enumerate(need)}
    frames = []
    for k, c in enumerate(cuts):
        name = NAMES[k % len(NAMES)]
        for j in range(T):
            pos = c - H + j
            frames.append({'from': f'cuts/f{idx[min(pos, c - 1)]:05d}.jpg', 'to': f'cuts/f{idx[max(pos, c)]:05d}.jpg', 'p': round(ease((j + 0.5) / T), 4), 'name': name})
    out = {'T': T, 'H': H, 'limit': limit, 'cuts': cuts, 'need': need, 'frames': frames}
    (root / 'out/cuts/plan.json').write_text(json.dumps(out), encoding='utf-8')
    print(len(cuts), 'cuts,', len(frames), 'transition frames,', len(need), 'source frames')


def extract():
    p = json.loads((root / 'out/cuts/plan.json').read_text(encoding='utf-8'))
    d = root / 'public/cuts'
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('f*.jpg'):
        f.unlink()
    spans = []
    for f in p['need']:
        if spans and spans[-1][1] == f - 1:
            spans[-1][1] = f
        else:
            spans.append([f, f])
    expr = '+'.join(f'between(n,{a},{b})' for a, b in spans)
    (root / 'out/cuts/select.txt').write_text(f"select='{expr}'", encoding='utf-8')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', BASE, '-t', str((p['need'][-1] + 2) / FPS), '-filter_script:v', 'out/cuts/select.txt', '-fps_mode', 'passthrough', '-q:v', '2', 'public/cuts/f%05d.jpg'], check=True)
    print(len(list(d.glob('f*.jpg'))), 'frames extracted (expected', len(p['need']), ')')


def splice(out, tail=60):
    p = json.loads((root / 'out/cuts/plan.json').read_text(encoding='utf-8'))
    cuts = p['cuts']
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', BASE]).decode().strip())
    total = round(dur * FPS)
    end = total if p['limit'] is None else min(total, cuts[-1] + H + tail)
    parts, labels, pos = [], [], 0
    for k, c in enumerate(cuts):
        parts.append(f'[b{k}]trim=start_frame={pos}:end_frame={c - H},setpts=PTS-STARTPTS[m{k}]')
        parts.append(f'[1:v]trim=start_frame={k * T}:end_frame={(k + 1) * T},setpts=PTS-STARTPTS[t{k}]')
        labels += [f'[m{k}]', f'[t{k}]']
        pos = c + H
    parts.append(f'[b{len(cuts)}]trim=start_frame={pos}:end_frame={end},setpts=PTS-STARTPTS[m{len(cuts)}]')
    labels.append(f'[m{len(cuts)}]')
    split = f'[0:v]split={len(cuts) + 1}' + ''.join(f'[b{k}]' for k in range(len(cuts) + 1))
    graph = ';\n'.join([split] + parts + [''.join(labels) + f'concat=n={len(labels)}:v=1:a=0[v]'])
    (root / 'out/cuts/graph.txt').write_text(graph, encoding='utf-8')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', BASE, '-i', 'out/cuts/trans.mp4', '-/filter_complex', 'out/cuts/graph.txt', '-map', '[v]', '-map', '0:a', '-t', str(end / FPS), '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], check=True)
    print('written', out)


cmd = sys.argv[1]
if cmd == 'plan':
    plan(int(sys.argv[2]) if len(sys.argv) > 2 else None)
elif cmd == 'extract':
    extract()
elif cmd == 'splice':
    splice(sys.argv[2])
