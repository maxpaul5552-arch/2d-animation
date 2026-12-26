"""Brings the full-scene pictures (one drawing, characters included) into the episode.   python newpics.py DIR_WITH_JPG PREFIX   ->  scenes/, scenes/faces.json
The cutting is done by ../henry-ford-3d/recut.py."""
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
print(len(F), 'pictures')
