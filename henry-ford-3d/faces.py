"""Find every drawn face (a pair of black oval eyes on skin) in the scene pictures -> scenes/faces.json: eyes, skin colour, head size."""
import glob, json, os
import cv2, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes'))


def eyes_of(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    n, lab, st, ce = cv2.connectedComponentsWithStats(np.uint8(g < 75), connectivity=4)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (5 <= w <= 40 and 9 <= h <= 66 and 1.15 <= h / w <= 3 and 0.66 <= a / (w * h) <= 0.92):
            continue
        p = max(3, w // 3)
        if x < p or y < p or x + w + p >= im.shape[1] or y + h + p >= im.shape[0]:
            continue
        ring = np.array([im[y + h // 2, x - p], im[y + h // 2, x + w + p], im[y + h + p, x + w // 2]], int)
        med = np.median(ring, 0)
        if med.sum() < 300 or np.abs(ring - med).max() > 45 or med[2] < 120 or med[2] < med[0] - 5:
            continue
        out.append((ce[i][0], ce[i][1], w / 2, h / 2, med.tolist()))
    return out


F = {}
for f in sorted(glob.glob('*.jpg')):
    im = cv2.imread(f)
    E = sorted(eyes_of(im))
    cand = []
    for i, a in enumerate(E):
        for j in range(i + 1, len(E)):
            b = E[j]
            d, h = b[0] - a[0], (a[3] + b[3]) / 2
            if 1.6 * h < d < 6.0 * h and abs(a[1] - b[1]) < 0.7 * h and 0.6 < a[3] / b[3] < 1.65:
                cand.append((abs(d / h - 3.6) + abs(a[1] - b[1]) / h, i, j))
    used, faces = set(), []
    for _, i, j in sorted(cand):
        if i in used or j in used:
            continue
        used |= {i, j}
        a, b = E[i], E[j]
        faces.append(dict(eyes=[[round(v, 1) for v in e[:4]] for e in (a, b)], skin=[int(v) for v in np.median([a[4], b[4]], 0)], h=round((a[3] + b[3]) / 2, 1)))
    faces.sort(key=lambda q: -q['h'])
    F[f[:-4]] = faces[:14]
json.dump(F, open('faces.json', 'w'))
print({k: len(v) for k, v in F.items()})
