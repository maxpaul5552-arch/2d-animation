"""Cut every long shot into 3-4 second pieces, each at a different framing, so the picture changes every 3-4 s.

python sound/plan_cams.py <slug> [--piece 3.5] [--focus sound/focus_<name>.json]     (from the studio folder; run after the narration sync)
Reads and rewrites src/episodes/<slug>/timeline.json: a segment longer than about 4.5 s becomes several segments of the same
shot (the shot's own clock keeps running). The pieces cycle: the whole shot, then a cut-in on each of the shot's focus points
(`--focus` maps a shot id to [[x, y, zoom], ...]; without it a generic set of left / right / centre cut-ins is used).
Run it on a fresh timeline (sound/sync_cz.py --reuse rebuilds one without running Whisper again).
"""
import json, pathlib, sys

slug = sys.argv[1]
piece = float(sys.argv[sys.argv.index('--piece') + 1]) if '--piece' in sys.argv else 3.5
focus = json.loads(pathlib.Path(sys.argv[sys.argv.index('--focus') + 1]).read_text(encoding='utf-8')) if '--focus' in sys.argv else {}
p = pathlib.Path('src/episodes') / slug / 'timeline.json'
tl = json.loads(p.read_text(encoding='utf-8'))
FPS = tl['fps']
GENERIC = [[640, 600, 1.55], [1290, 580, 1.45], [960, 600, 2.0], [1300, 660, 1.6], [620, 520, 1.5]]
out = []
for s in tl['segments']:
    s = {k: v for k, v in s.items() if k != 'cam'}
    ln = s['b'] - s['a']
    n = max(1, round(ln / (piece * FPS))) if ln > 4.5 * FPS else 1
    if n == 1:
        out.append(s)
        continue
    cams = [None] + [{'z': z, 'x': x, 'y': y} for x, y, z in focus.get(s['shot'], GENERIC)]
    edges = [s['a'] + round(ln * i / n) for i in range(n + 1)]
    for i in range(n):
        a, b = edges[i], edges[i + 1]
        seg = dict(s, a=a, b=b, t0=s['t0'] + (a - s['a']), t1=s['t0'] + (b - s['a']))
        cam = cams[i % len(cams)]
        if cam:
            seg['cam'] = cam
        out.append(seg)
tl['segments'] = out
p.write_text(json.dumps(tl, ensure_ascii=False), encoding='utf-8')
lens = [(s['b'] - s['a']) / FPS for s in out]
mins = tl['total'] / FPS / 60
print(f'{len(tl["segments"])} cuts ({len(tl["segments"]) / mins:.1f} a minute); longest piece {max(lens):.1f} s; over 5 s: {sum(1 for x in lens if x > 5)}')
