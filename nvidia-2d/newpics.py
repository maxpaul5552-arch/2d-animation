"""Puts the full-scene pictures (one drawing, characters included) on the timed shots.   python newpics.py DIR_WITH_JPG PREFIX   ->  scenes/, scenes/faces.json, shots.txt (from shots_v1.txt + remap.txt)
remap.txt: one word per shot, in order.  = keeps a drawn card;  12w wide;  12f biggest face;  12L / 12R left / right face;  12@x,y*z a point;  12W two-shot or close-up while somebody speaks."""
import glob, json, os, re, sys
import cv2, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SW, SH = 2048, 1152
src, P = sys.argv[1], sys.argv[2]


def eyes_of(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    n, lab, st, ce = cv2.connectedComponentsWithStats(np.uint8(g < 62), connectivity=4)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (4 <= w <= 40 and 5 <= h <= 66 and .8 <= h / w <= 3 and .6 <= a / (w * h) <= .95):
            continue
        p = max(4, w // 2)
        if x < p or y < p or x + w + p >= SW or y + h + p >= SH:
            continue
        ring = np.array([im[y + h // 2, x - p], im[y + h // 2, x + w + p], im[y - p, x + w // 2], im[y + h + p, x + w // 2]], int)
        med = np.median(ring, 0)
        if med[2] < 95 or med[2] < med[0] + 6 or np.sort(np.abs(ring - med).max(1))[2] > 30:
            continue
        out.append((ce[i][0], ce[i][1], w / 2, h / 2, med.tolist()))
    return out


F = {}
for f in sorted(glob.glob(f'{src}/*.jpg')):
    n = os.path.basename(f)[:-4]
    im = cv2.resize(cv2.imread(f), (SW, SH), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -.35, 0)
    cv2.imwrite(f'scenes/{n}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    E, cand = sorted(eyes_of(im)), []
    for i, a in enumerate(E):
        for j in range(i + 1, len(E)):
            b = E[j]
            d, h = b[0] - a[0], (a[3] + b[3]) / 2
            if 2 * h < d < 9 * h and abs(a[1] - b[1]) < .8 * h and .6 < a[3] / b[3] < 1.65 and np.abs(np.array(a[4]) - b[4]).max() < 25:
                cand.append((abs(d / h - 5) + abs(a[1] - b[1]) / h, i, j))
    used, faces = set(), []
    for _, i, j in sorted(cand):
        if i in used or j in used:
            continue
        used |= {i, j}
        a, b = E[i], E[j]
        faces.append(dict(eyes=[[round(float(v), 1) for v in e[:4]] for e in (a, b)], skin=[int(v) for v in np.median([a[4], b[4]], 0)], h=round((a[3] + b[3]) / 2, 1), d=round(b[0] - a[0], 1)))
    F[n] = sorted(faces, key=lambda q: -q['d'])[:14]
json.dump(F, open('scenes/faces.json', 'w'))
H = {l.split()[0]: [tuple(map(float, x.split(','))) for x in l.split()[1:]] for l in open('heads.txt') if l.strip() and l[0] != '#'}      # x, y, half width
MO = {l.split()[0] for l in open('mouths.txt') if l.strip() and l[0] != '#'}
M = [w for l in open('remap.txt') if l.strip() and l[0] != '#' for w in l.split()]
out, k, miss, seen = [], 0, [], {}
for l in open('shots_v1.txt', encoding='utf8').read().split('\n'):
    if not l.strip() or l[0] in '#=':
        out.append(l); continue
    if k >= len(M):
        sys.exit(f'remap too short at {l}')
    f, w = [x.strip() for x in l.split('|')], M[k]
    k += 1
    if f[1].isupper() and not re.fullmatch(r'[A-Z]\d+', f[1]):
        assert w == '=', (k, w, l); out.append(l); continue
    m = re.fullmatch(r'(\d+)(w|W|f|L|R|@([\d.]+),([\d.]+)\*([\d.]+))', w)
    assert m, (k, w, l)
    n, caps = f'{P}{int(m[1]):03d}', f[5]
    sp = [int(x) for x in re.findall(r'::s(\d)', caps)]
    lr = H.get(n, [])
    caps = caps.replace('>:', 'v:').replace('>+:', 'v+:').replace('<:', 'v:')
    if n in ('T051', 'T094', 'T096'):
        caps = caps.replace('B^:', 'Bv:')
    up = '^:' in caps or '^+:' in caps or re.search(r'::[a-zA-Z]+v?>?:', caps) is None
    i = seen[n] = seen.get(n, 0) + 1
    spk = ''
    if sp:
        a = re.findall(r'(\w+)@([\d.]+)\*(\d+)', f[3])[sp[0]]
        side = m[2] if m[2] in 'LR' else 'L' if len(lr) < 2 or float(a[1]) < .5 else 'R'
        if n + side in MO:
            q = lr[0] if side == 'L' else lr[-1]
            spk, caps = f'talk@{n}{side}', re.sub(r'::s\d', '::s0', caps)
            cam = 'w*1' if m[2] == 'W' else f'{q[0] + (.1 if side == 'L' else -.1):.3f},{q[1] + .05:.3f}*1.55'
        else:
            miss.append((n + side, 'mouth'))
    if not spk:
        if m[2] in 'fLR' and not lr:
            miss.append((n, w)); m2 = 'w'
        else:
            m2 = m[2][0]
        if m2 in 'wW':
            cam = ('w*1.0>w*1.1', 'w*1.14>w*1.02')[i % 2 == 0]
        elif m2 == '@':
            x, y, z = map(float, m.groups()[2:])
            cam = f'{x},{y}*{z * .92:.2f}>{x},{y}*{z * 1.08:.2f}' if i % 2 else f'{x},{y}*{z * 1.08:.2f}>{x},{y}*{z * .92:.2f}'
        else:
            q = max(lr, key=lambda q: q[2]) if m2 == 'f' else lr[0] if m2 == 'L' else lr[-1]
            z = min(2.3, max(1.25, .15 / q[2]))
            y = q[1] + (-.13 if up else .16) / z
            cam = f"{q[0]:.3f},{max(0, y):.3f}*{z * .94:.2f}>{q[0]:.3f},{max(0, y):.3f}*{z * 1.08:.2f}"
    fx = ','.join(x for x in f[4].split(',') if x.strip() and not (x.strip() == 'snow' and n in ('T110', 'T113', 'T094', 'T112')))
    out.append(f'{f[0]} | {n} | {cam} | {spk} | {fx} | {caps}')
assert k == len(M), (k, len(M))
open('shots.txt', 'w', encoding='utf8', newline='\n').write('\n'.join(out))
print(k, 'shots;', len(seen), 'pictures used; most used', sorted(seen.items(), key=lambda x: -x[1])[:6], '; unused', [n for n in F if n not in seen], '; no face found', miss)
