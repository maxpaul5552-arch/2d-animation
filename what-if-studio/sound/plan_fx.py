"""Place the physics and particle effects (coins, bills, sparks, dust) on beats of the finished video, without a full re-render.

python sound/plan_fx.py plan                 effect list -> out/fx/plan.json
  (then)  npx remotion render src/index.ts FxOverlay out/fx/fx.webm --props=out/fx/plan.json --codec=vp8 --pixel-format=yuva420p --image-format=png ...
python sound/plan_fx.py splice IN.mp4 OUT.mp4  lay the transparent effect clips over IN at their frames, keep the audio

Each effect is rendered alone on a transparent background (frame i of FxOverlay = one frame of one effect) and overlaid on the video
at its start frame. Run from the studio folder.
"""
import json, pathlib, subprocess, sys

FPS = 30
root = pathlib.Path('.')
(root / 'out/fx').mkdir(parents=True, exist_ok=True)

# (first frame, frames, kind, props) -- frame numbers are the beats' starts in timeline.json (see the beat list in plan_media.py)
FX = [
    (130, 130, 'coins', {'shape': 'bill', 'count': 26, 'gap': 3, 'seed': 11}),   # beat 2: crowds grab their cash
    (4420, 70, 'sparks', {'x': 960, 'y': 470, 'n': 34, 'seed': 2}),               # beat 16: electricity
    (5560, 250, 'coins', {'count': 36, 'gap': 3, 'seed': 21}),                    # beat 20: the dollar is an IOU for gold
    (7450, 210, 'coins', {'count': 30, 'gap': 3, 'seed': 31}),                    # beat 24: Morgan and partners profit
    (15360, 210, 'coins', {'count': 30, 'gap': 3, 'seed': 41}),                   # beat 47: bankers put money into the market
    (18300, 230, 'coins', {'count': 32, 'gap': 3, 'seed': 51}),                   # beat 55: the rescue was also good for Morgan
    (23040, 60, 'sparks', {'x': 960, 'y': 520, 'n': 40, 'seed': 6, 'color': '#FFF2B0'}),  # beat 70: Wilson signs the Federal Reserve Act
]
# slow dust on the long held beats: (beat start, beat length)
for a, n in [(2402, 676), (11606, 590), (12196, 534), (15746, 498), (16244, 759), (18120, 674), (23529, 583)]:
    FX.append((a, n, 'dust', {'n': 34, 'seed': a % 17}))


def plan():
    frames = []
    for a, n, kind, props in FX:
        for t in range(n):
            frames.append({'kind': kind, 't': t, 'len': n, 'props': props})
    (root / 'out/fx/plan.json').write_text(json.dumps({'items': [{'a': a, 'n': n, 'kind': k} for a, n, k, _ in FX], 'frames': frames}), encoding='utf-8')
    print(len(FX), 'effects,', len(frames), 'frames')


def splice(src, out):
    p = json.loads((root / 'out/fx/plan.json').read_text(encoding='utf-8'))
    parts, last, off, cmd = [], '[0:v]', 0, ['ffmpeg', '-v', 'error', '-y', '-i', src]
    for k, it in enumerate(p['items']):
        # every effect is its own input (seeked and cut to length), so ffmpeg never buffers the whole transparent clip
        cmd += ['-c:v', 'libvpx', '-ss', f'{off / FPS:.5f}', '-t', f"{it['n'] / FPS:.5f}", '-i', 'out/fx/fx.webm']
        parts.append(f"[{k + 1}:v]setpts=PTS-STARTPTS+{it['a']}/{FPS}/TB[e{k}]")
        parts.append(f"{last}[e{k}]overlay=eof_action=pass:format=auto[o{k}]")
        last = f'[o{k}]'
        off += it['n']
    parts.append(f'{last}format=yuv420p[v]')
    (root / 'out/fx/graph.txt').write_text(';\n'.join(parts), encoding='utf-8')
    cmd += ['-/filter_complex', 'out/fx/graph.txt', '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'copy', out]
    subprocess.run(cmd, check=True)
    print('written', out)


if sys.argv[1] == 'plan':
    plan()
elif sys.argv[1] == 'splice':
    splice(sys.argv[2], sys.argv[3])
