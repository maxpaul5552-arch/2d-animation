"""Finds the eyes and mouth of every character drawing -> cast.json, and check/cast.jpg to look at."""
import cv2, glob, json, os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FIX = json.load(open('cast_fix.json')) if os.path.exists('cast_fix.json') else {}
out, tiles = {}, []
for p in sorted(glob.glob('chars/*.png')):
    name = os.path.basename(p)[:-4]
    a = cv2.imread(p, -1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(np.uint8(a[..., 3] > 60))
    big = sorted([i for i in range(1, n) if st[i][4] > 60000], key=lambda i: st[i][1])
    head = np.uint8(lab == big[0])
    dark = np.uint8((a[..., :3].max(2) < 75) & (head > 0))
    n, l2, s2, c2 = cv2.connectedComponentsWithStats(dark)
    E = [i for i in range(1, n) if 22 < s2[i][2] < 110 and 50 < s2[i][3] < 180 and s2[i][3] > 1.3 * s2[i][2] and .7 < s2[i][4] / (s2[i][2] * s2[i][3]) < .88]
    q = None
    pairs = [(abs(c2[i][1] - c2[j][1]) + abs(int(s2[i][4]) - int(s2[j][4])) / 80, i, j) for i in E for j in E if c2[i][0] + 100 < c2[j][0]]
    if pairs:
        _, i, j = min(pairs)
        eyes = [[float(c2[k][0]), float(c2[k][1]), s2[k][2] / 2, s2[k][3] / 2] for k in (i, j)]
        mx, my = (c2[i] + c2[j]) / 2
        M = [k for k in range(1, n) if 34 < s2[k][2] < 160 and 6 < s2[k][3] < 50 and s2[k][2] > 1.9 * s2[k][3] and my + 60 < c2[k][1] < my + 280 and abs(c2[k][0] - mx) < 160]
        if M:
            k = max(M, key=lambda k: s2[k][1])
            x, y, w, h = [int(v) for v in s2[k][:4]]
            q = dict(eyes=eyes, mouth=[x + w / 2, y + h / 2, w / 2, h / 2])
    q = {**(q or {}), **FIX.get(name, {})}
    if q.get('eyes') and q.get('mouth'):
        out[name] = q
    k = a[..., 3:] / 255.
    b = np.uint8(a[..., :3] * k + 215 * (1 - k))
    for x, y, w, h in q.get('eyes', []) + ([q['mouth']] if 'mouth' in q else []):
        cv2.rectangle(b, (int(x - w), int(y - h)), (int(x + w), int(y + h)), (0, 0, 255), 6)
    b = cv2.resize(b[150:760, 350:1150], (320, 244))
    cv2.putText(b, name + ('' if name in out else ' MISSING'), (4, 16), 0, .5, (0, 0, 200), 1)
    tiles.append(b)
json.dump(out, open('cast.json', 'w'), indent=0)
while len(tiles) % 6: tiles.append(tiles[0] * 0)
cv2.imwrite('check/cast.jpg', np.vstack([np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]))
print(len(out), 'found; missing', [os.path.basename(p)[:-4] for p in glob.glob('chars/*.png') if os.path.basename(p)[:-4] not in out])
