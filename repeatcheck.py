"""python repeatcheck.py nokia-2d  ->  refuses an episode that repeats pictures or has too few maps, charts and text cards. Rules: EPISODE_RULES.md"""
import collections, glob, os, sys
import cv2
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__))
ep = os.path.join(ROOT, sys.argv[1])
sys.path.insert(0, ep)
import film
P, bad = film.load()[0], []
start = {s[0]: s[1] for s in film.spans()}
shots = [(start[n] + s['t'], start[n] + s['end'], s['img']) for n in sorted(P) for s in P[n]]
mmss = lambda t: f'{int(t) // 60}:{int(t) % 60:02d}'
use = collections.defaultdict(list)
for i, (a, b, k) in enumerate(shots):
    if k not in film.SPECIAL:
        use[k].append(i)
for k, v in use.items():
    if len(v) > 3:
        bad.append(f'{k}: {len(v)} shots (3 at most)')
    back = [mmss(shots[j][0]) for i, j in zip(v, v[1:]) if shots[j][0] - shots[i][1] > 12]
    if back:
        bad.append(f'{k}: comes back at ' + ', '.join(back))


def look(f):
    g = cv2.resize(cv2.imread(f, 0), (17, 16), interpolation=cv2.INTER_AREA).astype(int)
    return (g[:, 1:] > g[:, :-1]).ravel()


old = [(f, look(f)) for f in glob.glob(ROOT + '/*/scenes/*.jpg') if os.path.realpath(os.path.dirname(os.path.dirname(f))) != os.path.realpath(ep)]
new = {k: look(f'{ep}/scenes/{k}.jpg') for k in use}
for i, (k, h) in enumerate(new.items()):
    for f, o in old:
        if (h != o).sum() < 26:
            bad.append(f'{k}: same picture as {os.path.relpath(f, ROOT)}')
    for q, o in list(new.items())[:i]:
        if (h != o).sum() < 26:
            bad.append(f'{k}: nearly the same as {q}')
g = [i for i, s in enumerate(shots) if s[2] in film.SPECIAL]
kinds = collections.Counter(shots[i][2] for i in g)
if len(g) < len(shots) / 4:
    bad.append(f'{len(g)} drawn shots (maps, charts, text cards) in {len(shots)}: at least {len(shots) // 4 + 1} needed')
if len(kinds) < 6:
    bad.append(f'only {len(kinds)} kinds of drawn shots (6 needed)')
if any(j - i == 1 and shots[i][2] == shots[j][2] for i, j in zip(g, g[1:])):
    bad.append('the same kind of drawn shot twice in a row')
ends = [0] + [shots[i][1] for i in g]
starts = [shots[i][0] for i in g] + [shots[-1][1]]
gap = max(zip((b - a for a, b in zip(ends, starts)), ends))
if gap[0] > 30:
    bad.append(f'{gap[0]:.0f} s without a map, chart or text card, from {mmss(gap[1])}')
print(f'{len(shots)} shots, {len(use)} pictures, {len(shots) / max(1, len(use)):.1f} shots per picture, {len(old)} older pictures compared')
print('\n'.join(bad) if bad else 'OK')
sys.exit(bool(bad))
