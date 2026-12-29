"""python repeatcheck.py nokia-2d  ->  refuses an episode that leaves the approved Nokia / Henry Ford editing: scenes and characters carry it, few charts, quick cuts, no picture shown too often. Rules: EPISODE_RULES.md"""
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
    groups = 1 + sum(shots[j][0] - shots[i][1] > 12 for i, j in zip(v, v[1:]))
    if groups > 3:
        bad.append(f'{k}: shown at {groups} separate moments (3 at most, each time framed differently)')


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
if len(g) > len(shots) * .06:
    bad.append(f'{len(g)} drawn shots (maps, charts, text cards) in {len(shots)}: {int(len(shots) * .06)} at most')
if any(j - i == 1 for i, j in zip(g, g[1:])):
    bad.append('two drawn shots in a row')
act = sum(bool(s['act']) or s['img'] in getattr(film, 'HEADS', {}) for n in P for s in P[n])
if act < len(shots) * .2:
    bad.append(f'only {act} shots with characters: {int(len(shots) * .2)} needed')
avg = shots[-1][1] / len(shots)
if avg > 3.1:
    bad.append(f'{avg:.1f} s per shot on average (3.1 at most)')
f = f'{ep}/sfx.txt'
snd = sum(bool(l.strip()) and l.lstrip()[0] != '#' for l in open(f, encoding='utf8')) / (shots[-1][1] / 60) if os.path.exists(f) else 0
if snd < 12:
    bad.append(f'{snd:.0f} sound effects a minute (12 at least, 18 is the goal)')
print(f'{len(g)} drawn shots, {act} with characters, {avg:.2f} s per shot, ' + 'pictures that return: ' + str(sum(any(shots[j][0] - shots[i][1] > 12 for i, j in zip(v, v[1:])) for v in use.values())))
print(f'{len(shots)} shots, {len(use)} pictures, {len(shots) / max(1, len(use)):.1f} shots per picture, {len(old)} older pictures compared')
print('\n'.join(bad) if bad else 'OK')
sys.exit(bool(bad))
