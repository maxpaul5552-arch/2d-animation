"""Put the Flow clips and images on their beats as extra scenes: the Remotion shot plays first, then the generated scene cuts in,
then the Remotion shot returns if the beat is long enough. Nothing built in Remotion is replaced.

python sound/plan_media.py   (from the studio folder; run after plan.py / sync_all.py, it rewrites timeline.json inserts)
"""
import json, pathlib

ROOT = pathlib.Path('.')
TL = ROOT / 'src/episodes/morgan-full/timeline.json'
tl = json.loads(TL.read_text(encoding='utf-8'))
man = json.loads((ROOT / 'gen/manifest.json').read_text(encoding='utf-8'))['converted']
BUILT = {2: 'S2', 4: 'S3', 5: 'S1', 46: 'S4', 48: 'S5', 49: 'S6', 51: 'S9', 53: 'S10', 70: 'S11', 71: 'S12'}
FPS = tl['fps']
segs = tl['segments']

# beat n -> (first frame, end frame): the run of segments from its shot to the next beat's shot
starts = {}
cursor = 0
for n in range(1, 77):
    sid = BUILT.get(n, f'B{n:02d}')
    for i in range(cursor, len(segs)):
        if segs[i]['shot'] == sid:
            starts[n] = (i, segs[i]['a'])
            cursor = i + 1
            break
span = {}
for n, (i, a) in starts.items():
    nxt = starts.get(n + 1)
    span[n] = (a, nxt[1] if nxt else tl['total'])

by_beat = {}
for m in man:
    by_beat.setdefault(m['beat'], []).append(m)
inserts = []
skipped = []
for n, items in sorted(by_beat.items()):
    if n not in span:
        skipped.append(n)
        continue
    a, b = span[n]
    L = b - a
    if L < 75:
        skipped.append(n)
        continue
    items.sort(key=lambda m: m['kind'] != 'clip')
    head = int(L * 0.22)
    room = L - head - (int(L * 0.12) if L > 240 else 0)
    cur = a + head
    each = room // len(items)
    for m in items:
        cap = 7 * FPS if m['kind'] == 'clip' else int(3.6 * FPS)
        d = min(each, cap)
        if d < 45:
            continue
        inserts.append({'a': cur, 'b': cur + d, 'kind': m['kind'], 'props': {'src': m['file'], 'zoom': 1.07 if m['kind'] == 'image' else 1.0}})
        cur += d
tl['inserts'] = sorted(inserts, key=lambda x: x['a'])
TL.write_text(json.dumps(tl, ensure_ascii=False), encoding='utf-8')
cov = sum(i['b'] - i['a'] for i in inserts)
print(len(inserts), 'extra scenes placed;', round(cov / FPS), 's of', round(tl['total'] / FPS), 's; skipped beats', skipped)
