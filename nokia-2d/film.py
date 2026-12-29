"""Nokia film from shots.txt.  python film.py check | sheet | render | sound | join     (END = seconds of part 2 used by the test)"""
import json, math, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, '..', 'henry-ford-3d'))      # last: that folder has a film.py too
import cv2
import numpy as np
import engine as e
from engine import W, H, SW, SH, FPS, YEL, CREAM, RED, INK
os.chdir(HERE)
from puppet import Puppet, over
import textpack
textpack.use(e)                             # drawn captions instead of the Windows font, when the font is missing
VO = dict(enumerate((42.9975, 81.632625, 55.562438, 61.309375, 80.848938, 60.760813, 96.130563, 75.807313, 76.2775, 83.800813, 112.195875, 59.088938, 44.930563, 100.519125, 51.800813, 72.124063), 1))
DUR = {**VO, 16: VO[16] + 2.5}          # the last picture holds a little, then fades
nrm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
SPECIAL = ('TEN', 'EARTH', 'FIN', 'NAME', 'MERGE', 'PANEL', 'BARS')
_pic, _pup = {}, {}


def picture(n):
    if n not in _pic:
        _pic[n] = cv2.resize(cv2.imread(f'scenes/{n}.jpg'), (SW, SH))
    return _pic[n]


def puppet(n, flip):
    return _pup.setdefault((n, flip), Puppet(n, flip)) if (n, flip) in _pup else _pup.setdefault((n, flip), Puppet(n, flip))


def load():
    P, bad, part, wd, last = {}, [], 0, [], -1
    for ln, l in enumerate(open('shots.txt', encoding='utf8'), 1):
        l = l.strip()
        if not l or l[0] == '#':
            continue
        if l.startswith('=='):
            part, last = int(l[2:]), -1
            P[part], wd = [], [(nrm(a), s) for a, s, _ in json.load(open(f'audio/words_{part:02d}.json', encoding='utf8'))]
            continue
        f = [x.strip() for x in l.split('|')]

        def when(w, after):
            if re.fullmatch(r'0|\d+\.\d+', w):
                return float(w)
            r = [s for a, s in wd if s >= after and a == nrm(w)]
            if not r:
                bad.append(f'line {ln}: "{w}" is not said after {after:.1f}')
            return r[0] if r else after

        t = when(f[0], last + .2)
        if t <= last:
            bad.append(f'line {ln}: starts before the shot above')
        a, _, b = f[2].partition('>') if f[1] != 'BARS' else ('', '', '')
        bars = [x.strip() for x in f[2].split(';')] if f[1] == 'BARS' else []
        bars = bars and (bars[0], [(float(q[0]), q[1], q[2], float(q[3])) for q in (x.split(',') for x in bars[1:])])
        act = [(m[1], float(m[2]) * W, float(m[3]), float(m[4]), bool(m[5])) for m in re.finditer(r'(\w+)@([\d.]+)\*(\d+)~(\d+)(<?)', f[3])]
        if act and b:
            bad.append(f'line {ln}: the camera moves while characters move')
        if f[1] not in SPECIAL and not os.path.exists(f'scenes/{f[1]}.jpg'):
            bad.append(f'line {ln}: no picture {f[1]}')
        caps = []
        for c in filter(None, (x.strip() for x in f[5].split(' & '))):
            w, _, r = c.partition('::')
            st, _, tx = r.partition(':')
            caps.append((when(w, t - .05), st, tx.replace('\\n', '\n')))
        P[part].append(dict(t=t, img=f[1], a=a or 'w*1', b=b or a or 'w*1', act=act, fx=set(filter(None, (x.strip() for x in f[4].split(',')))), caps=caps, ln=ln, bars=bars))
        last = t
    i = 0
    for n, S in P.items():
        for j, s in enumerate(S):
            s['end'] = S[j + 1]['t'] if j + 1 < len(S) else DUR[n]
            s['whip'] = (0, 1, 0, -1, 0)[i % 5] if not s['act'] else 0
            i += 1
            for c in s['caps']:
                if not s['t'] - .06 <= c[0] < s['end'] - .3:
                    bad.append(f"line {s['ln']}: caption {c[2]!r} at {c[0]:.2f} is outside {s['t']:.2f}-{s['end']:.2f}")
    return P, bad


CUES = {n: [(float(a), b) for a, b in (l.split() for l in open(f'audio/cues_{n:02d}.tsv') if l.strip())] for n in DUR}


_loud = {}


def voiced(part, t):
    """Is the narrator making a sound right now? Closes the mouth in the short pauses the mouth cues miss."""
    if part not in _loud:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/vo_{part:02d}.mp3', '-f', 'f32le', '-ac', '1', '-ar', '8000', '-'], capture_output=True).stdout
        v = np.abs(np.frombuffer(r, np.float32))
        _loud[part] = v[:len(v) // 80 * 80].reshape(-1, 80).max(1) > .03          # one value per hundredth of a second
    i = int(t * 100)
    return bool(_loud[part][max(0, i - 3):i + 6].any())


def viseme(part, t):
    if not voiced(part, t):
        return 'A'
    r = [b for a, b in CUES[part] if a - .03 <= t]
    return r[-1] if r and r[-1] != 'X' else None


# ------------------------------------------------------------ drawings made in code
def phone(i, grey=False):
    """One phone cut out of the coloured row."""
    k = ('ph', i, grey)
    if k not in _pic:
        x = (12, 300, 590, 880, 1168, 1455, 1743)[i]
        a = picture('s05_covers')[238:898, x:x + 292].copy()
        m = np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8)
        for p in ((0, 0), (a.shape[1] - 1, 0), (0, a.shape[0] - 1), (a.shape[1] - 1, a.shape[0] - 1)):
            cv2.floodFill(a.copy(), m, p, 0, (9,) * 3, (9,) * 3, 8 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
        al = cv2.GaussianBlur(cv2.erode(np.uint8(m[1:-1, 1:-1] == 0) * 255, np.ones((3, 3), np.uint8)), (3, 3), 0)
        if grey:
            a = np.uint8(cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR) * .45 + 25)
        _pic[k] = (a, al)
    return _pic[k]


def stick(im, spr, cx, cy, h, ang=0):
    a, al = spr
    s = h / a.shape[0]
    if s <= .01:
        return
    small = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.resize(al, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    M = cv2.getRotationMatrix2D((small[0].shape[1] / 2, small[0].shape[0] / 2), ang, 1)
    M[:, 2] += (cx - small[0].shape[1] / 2, cy - small[0].shape[0] / 2)
    over(im, cv2.warpAffine(small[0], M, (W, H), borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(small[1], M, (W, H)))


bounce = lambda v, d=.25: 0 if v <= 0 else min(1, v / d) * (1 + .22 * math.sin(min(1, v / d) * math.pi))


def ten(t, s):
    im = e.motes(e.panel(), t)
    on = s['caps'][0][0]
    for i in range(10):
        k = bounce(t - s['t'] - i * .05)
        lit = t > on + i * .16 and i < 4
        z = 1 + (.18 * math.sin(min(1, (t - on - i * .16) / .3) * math.pi) if lit else 0)
        stick(im, phone(5 if lit else 0, not lit), 195 + 170 * i, 590 + (6 * math.sin(t * 3 + i) if lit else 0), 390 * k * z)
    return im


def earth(t, s):
    im = e.motes(e.panel(), t)
    c, r = (960, 600), 300
    for i in range(9):
        a = i * math.tau / 9 + t * .6
        if math.sin(a) < 0:
            stick(im, phone(i % 7), 960 + math.cos(a) * 640, 600 + math.sin(a) * 210, 210, 12 * math.sin(t * 2 + i))
    if 'globe' not in _pic:                 # the Earth drawn in the Moon picture
        p = picture('s16_moon')[:520, :760]
        m = np.uint8(p.max(2) > 60) * 255
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        x, y, w, h = st[1 + int(np.argmax(st[1:, 4] * (st[1:, 1] + st[1:, 3] < 515)))][:4]
        q = cv2.resize(p[y:y + h, x:x + w], (2 * r, 2 * r), interpolation=cv2.INTER_CUBIC)
        m = np.zeros((2 * r, 2 * r), np.uint8)
        cv2.circle(m, (r, r), r - 5, 255, -1, cv2.LINE_AA)
        _pic['globe'] = (q, m)
    e.ell(im, c, (r + 9, r + 9), INK)
    stick(im, _pic['globe'], *c, 2 * r, 10 * math.sin(t * 1.5))
    for i in range(9):
        a = i * math.tau / 9 + t * .6
        if math.sin(a) >= 0:
            stick(im, phone(i % 7), 960 + math.cos(a) * 640, 600 + math.sin(a) * 210, 250, 12 * math.sin(t * 2 + i))
    return im


COAST = [(24.15, 65.8), (25.35, 65.05), (24.4, 64.7), (23.1, 63.85), (21.5, 63.15), (21.3, 62.2), (21.5, 61.5), (21.35, 60.95), (22.0, 60.4), (23.0, 59.87), (25.0, 60.15), (26.6, 60.4), (27.8, 60.55), (28.7, 61.1), (29.8, 61.6),
         (31.1, 62.5), (31.55, 62.95), (30.1, 63.75), (30.1, 64.4), (29.65, 64.9), (30.1, 65.7), (29.1, 66.9), (30.0, 67.7), (28.5, 68.2), (28.8, 69.0), (27.9, 70.08), (26.0, 69.7), (25.7, 69.05), (24.0, 68.8), (22.4, 68.7), (21.3, 69.3), (20.6, 69.05), (23.1, 68.2), (23.45, 67.5), (23.9, 66.8), (23.7, 66.2)]


def finland(t, s):
    im = e.motes(np.full((H, W, 3), (128, 88, 48), np.uint8), t)
    k = min(1, (t - s['t']) / (s['end'] - s['t']))
    z = 88 * (1 + .5 * k * k * (3 - 2 * k))
    cx, cy = 26 - 2.0 * k, 64.95 - 2.0 * k
    f = lambda lo, la: (1280 + (lo - cx) * .424 * z, 560 - (la - cy) * z)
    p = np.array([f(*q) for q in COAST])
    for _ in range(2):
        n = np.roll(p, -1, 0)
        p = np.stack([p * .75 + n * .25, p * .25 + n * .75], 1).reshape(-1, 2)
    q = [np.int32(p * 16)]
    cv2.fillPoly(im, [q[0] + np.int32([16 * 14, 16 * 14])], (84, 56, 30), cv2.LINE_AA, 4)
    cv2.fillPoly(im, q, (150, 214, 226), cv2.LINE_AA, 4)
    for lo, la, r in ((27.3, 62.9, .2), (28.6, 62.1, .24), (26.0, 61.9, .15), (25.6, 61.4, .16), (27.4, 64.3, .2), (27.9, 68.9, .26), (24.6, 62.9, .13), (28.3, 61.35, .22)):
        x, y = f(lo, la)
        e.ell(im, (x, y), (r * z * .75, r * z * .5), (206, 158, 92))
    cv2.polylines(im, q, True, INK, 9, cv2.LINE_AA, 4)
    if t > 5.4:
        e.pin(im, f(23.76, 61.5), t - 5.4)
        if t > 5.6:
            x, y = f(23.76, 61.5)
            e.pop(im, 'Tampere', x + 40, y + 62, 74, CREAM, t - 5.6)
    return im


def name(t, s):
    if 'blur' not in _pic:
        _pic['blur'] = np.uint8(cv2.GaussianBlur(cv2.resize(picture('s02_river'), (W, H)), (0, 0), 9) * .5)
    im = _pic['blur'].copy()
    cut = 17.75
    size = 230
    f = e.font(size)
    a, b = f.getlength('Nokia'), f.getlength('nvirta')
    k = e.ramp(t, cut, cut + .5)
    x = (W - a - b) / 2 * (1 - k) + (W - a) / 2 * k
    n = int((t - 15.6) * 22)
    if n > 5:
        spr = e.sprite('nvirta'[:n - 5], size, CREAM)
        e.put(im, (spr[0], spr[1] * (1 - k)), 0, 500 + 420 * k * k, left=x + a - 12)
    if n > 0:
        e.put(im, e.sprite('Nokia'[:n], size, YEL if t > cut else CREAM), 0, 500 - 10 * math.sin(k * math.pi), left=x)
    return im


def merge(t, s):
    im = e.motes(e.panel(), t)
    src = picture('s02_shelf')
    k = e.ramp(t, 34.1, 34.7)
    for i, (x, y) in enumerate(((.105, .43), (.272, .41), (.455, .47))):
        g = bounce(t - (31.55 + .45 * i))
        r = int((235 - 45 * k) * g * (1 + (.12 * math.sin(min(1, (t - 34.7) / .35) * math.pi) if t > 34.7 else 0)))
        if r < 4:
            continue
        cx = int((400 + 560 * i) * (1 - k) + (960 + (i - 1) * 215) * k)
        cy = int(620 + 8 * math.sin(t * 2.4 + i * 2) * (1 - k))
        c = 190
        a = cv2.resize(src[int(y * SH) - c:int(y * SH) + c, int(x * SW) - c:int(x * SW) + c], (2 * r, 2 * r), interpolation=cv2.INTER_AREA if r < c else cv2.INTER_CUBIC)
        lay, m = np.zeros_like(im), np.zeros((H, W), np.uint8)
        lay[cy - r:cy + r, cx - r:cx + r] = a
        cv2.circle(m, (cx, cy), r - 2, 255, -1, cv2.LINE_AA)
        over(im, lay, m)
        cv2.circle(im, (cx, cy), r, INK, 13, cv2.LINE_AA)
        cv2.circle(im, (cx, cy), r + 6, YEL, 5, cv2.LINE_AA)
    return im


def panel(t, s):
    return e.motes(e.panel(), t)


def bars(t, s):
    title, q = s['bars']
    col = ((190, 196, 60), (80, 170, 250), (90, 90, 230))
    return e.bars([(*x, col[i]) for i, x in enumerate(q)], t, title, s['t'], s['end'] - s['t'])


def meteor(im, t, s, tr):
    hit = 6.06
    x1, y1 = (1040 - tr[0]) * tr[2], (180 - tr[1]) * tr[2]
    if t < hit:
        k = max(0, (t - s['t'] - .05) / (hit - s['t'] - .05)) ** 1.3
        x, y = 2050 + (x1 - 2050) * k, -160 + (y1 + 160) * k
        d = np.array([2050 - x1, -160 - y1]) / math.hypot(2050 - x1, 160 + y1)
        n = np.array([-d[1], d[0]])
        for r, col, l in ((105, INK, 520), (92, (40, 120, 245), 490), (62, (60, 215, 255), 350)):
            q = [np.array([x, y]) + n * r, np.array([x, y]) + d * (l + 40 * math.sin(t * 60)), np.array([x, y]) - n * r]
            cv2.fillPoly(im, [np.int32(np.array(q) * 16)], col, cv2.LINE_AA, 4)
            e.ell(im, (x, y), (r, r), col)
        e.ell(im, (x, y), (64, 64), INK)
        e.ell(im, (x, y), (54, 54), (70, 84, 104))
        e.ell(im, (x - 16, y - 12), (13, 11), (48, 58, 74))
        e.ell(im, (x + 18, y + 16), (9, 8), (48, 58, 74))
    else:
        v = t - hit
        for i in range(12):                                # the rock breaks, the phone does not
            a = -math.pi * (i + .5) / 12
            sp = 900 + 260 * (i * 7 % 5)
            x, y = x1 + math.cos(a) * sp * v, y1 + math.sin(a) * sp * v + 1500 * v * v
            r = 15 + 5 * (i % 4)
            if y < H + 40:
                cv2.fillPoly(im, [np.int32(cv2.boxPoints(((x, y), (r * 2, r * 1.6), v * 500 + i * 40)) * 16)], INK, cv2.LINE_AA, 4)
                cv2.fillPoly(im, [np.int32(cv2.boxPoints(((x, y), (r * 1.4, r), v * 500 + i * 40)) * 16)], (70, 84, 104), cv2.LINE_AA, 4)
        if v < .3:
            for i in range(14):
                a, k = i * math.tau / 14, v / .3
                for col, th in ((INK, 24), (YEL, 13)):
                    e.line(im, [(x1 + math.cos(a) * (60 + 330 * k), y1 + math.sin(a) * (60 + 330 * k)), (x1 + math.cos(a) * (150 + 380 * k), y1 + math.sin(a) * (150 + 380 * k))], col, th)
        if v < .12:
            im = cv2.addWeighted(im, v / .12, np.full_like(im, 255), 1 - v / .12, 0)
    return im


def stamp(im, txt, v):
    k = ('stamp', txt)
    if k not in _pic:
        c, a = e.sprite(txt, 190, RED)
        h, w = a.shape[:2]
        A = np.zeros((h + 90, w + 130), np.uint8)
        C = np.zeros((h + 90, w + 130, 3), np.uint8)
        for g, col in ((26, INK), (14, RED)):
            cv2.rectangle(A, (22, 22), (w + 108, h + 68), 255, g, cv2.LINE_AA)
            cv2.rectangle(C, (22, 22), (w + 108, h + 68), col, g, cv2.LINE_AA)
        m = np.uint8(a[..., 0] * 255)
        A[45:45 + h, 65:65 + w] = np.maximum(A[45:45 + h, 65:65 + w], m)
        C[45:45 + h, 65:65 + w] = np.where(m[..., None] > 0, c, C[45:45 + h, 65:65 + w])
        _pic[k] = (C, A)
    z = 1 + 1.3 * max(0, 1 - v / .13)
    stick(im, _pic[k], 960, 560, min(330, 330 * 1600 / (_pic[k][0].shape[1] * 330 / _pic[k][0].shape[0])) * z, 9)


# ------------------------------------------------------------ one frame
def base(part, s, t):
    """Picture and characters, before captions."""
    u, dur = t - s['t'], s['end'] - s['t']
    if s['img'] in SPECIAL:
        return dict(TEN=ten, EARTH=earth, FIN=finland, NAME=name, MERGE=merge, PANEL=panel, BARS=bars)[s['img']](t, s), (0, 0, 1)
    a, b = e.view(s['a'], ''), e.view(s['b'], '')
    k = u / dur
    k += .5 * (k * k * (3 - 2 * k) - k)
    z, dx, dy = a[2] * (b[2] / a[2]) ** k, 0, 0
    q0 = 6.06 - s['t'] if 'meteor' in s['fx'] else 0
    if ('shake' in s['fx'] and not s['act'] or 'meteor' in s['fx']) and 0 <= u - q0 < .55:
        q = 26 * (1 - (u - q0) / .55) / z
        dx, dy, z = q * math.sin(u * 71), q * math.cos(u * 57), z * 1.02
    im, tr = e.camera(picture(s['img']), (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, z), dx, dy)
    say = [c for c in s['caps'] if c[0] - .05 <= t and re.fullmatch(r's\d', c[1])]
    for i, (n, x, size, feet, flip) in enumerate(s['act']):
        puppet(n, flip).draw(im, x, feet, size, t, viseme(part, t) if say and int(say[-1][1][1]) == i else None)
    return im, tr


def frame(part, S, t):
    s = next((x for x in reversed(S) if x['t'] <= t + 1e-6), S[0])
    u, dur = t - s['t'], s['end'] - s['t']
    im, tr = base(part, s, t)
    if 'meteor' in s['fx']:
        im = meteor(im, t, s, tr)
    im = e.particles(im, s['fx'], t, u, dur)
    if u < .13 and s['whip'] and t > .2:
        q = 1 - u / .13
        im = cv2.blur(np.roll(im, int(260 * q * q) * s['whip'], axis=1), (int(20 + 130 * q), 1))
    H_ = [puppet(n, f).head_at(x, feet, size) for n, x, size, feet, f in s['act']]
    live, pos = [], None
    for c in s['caps']:
        t0, st, tx = c
        sp = re.fullmatch(r's(\d)', st)
        big = 'B' in st
        n = tx.count('\n') + 1
        size, mw = 165 if big else 100, 1640
        if not sp and 'k' not in st:
            if '<' in st or '>' in st:
                p, mw = [480 if '<' in st else 1470, 1080 - 50 - size * .62 * n if 'v' in st else 330], 860
            else:
                p = [960, 1080 - 50 - size * .62 * n if 'v' in st else 50 + size * .62 * n]
            if 'm' in st:
                p = [960, 340]
            if '+' in st and pos:
                p = [pos[0], pos[1] + (pos[2] + size * n) * (.68 if pos[2] + n < 180 else .75) * (-1 if 'v' in st else 1)]
            pos = (*p, size * n)
        if t0 - .05 <= t:
            if sp:
                live = [x for x in live if not x[4]]
            live.append((c, None if sp or 'k' in st else p, size, mw, sp))
    for (t0, st, tx), p, size, mw, sp in live:
        v = t - t0 + .05
        if sp:
            i = int(sp[1])
            x, y, r = H_[i]
            e.speech(im, tx, e.speech_layout(tx, (x, y, r), [h for j, h in enumerate(H_) if j != i], 100), v)
        elif 'k' in st:
            stamp(im, tx, v)
        else:
            col = RED if 'r' in st else YEL if 'y' in st else CREAM
            m = re.fullmatch(r'#(\d+)>(\d+)#(.*)', tx)
            if m:
                e.put(im, e.sprite(e.count(int(m[1]), int(m[2]), m[3], v, .9 if m[2] == '200' else .7), size, col), *p)
            else:
                e.pop(im, tx, *p, size, col, v, mw)
    if part == 16 and t > DUR[16] - .8:
        im = np.uint8(im * max(0, (DUR[16] - t) / .8))
    return im


def spans():
    r, a = [], 0.0
    for n, d in DUR.items():
        r.append((n, a, round(a * FPS), round((a + d) * FPS)))
        a += d
    return r


def seg(job):
    part, t0, a, b, i = job
    P, _ = load()
    out = f'out/seg_{i:03d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '1', '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(np.ascontiguousarray(frame(part, P[part], n / FPS - t0)).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return out


def render(t0_=0, t1_=1e9, workers=6, only=0):
    jobs = []
    for part, t0, a, b in spans():
        for x in range(a, b, 150):
            jobs.append((part, t0, x, min(b, x + 150), len(jobs)))
    with ProcessPoolExecutor(workers) as ex:
        list(ex.map(seg, [j for j in jobs if j[3] / FPS > t0_ and j[2] / FPS < t1_ and only in (0, j[0])]))       # only the pieces that changed
    fs = [f'out/seg_{j[4]:03d}.mp4' for j in jobs]
    open('out/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in fs))
    print(len(fs), 'pieces', spans()[-1][3], 'frames')


def sound():
    import sfx
    P, _ = load()
    SR = sfx.SR
    st = {n: a for n, a, _, _ in spans()}
    N = round(sum(DUR.values()) * SR)
    voice, fx = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
    cache = {}

    def add(n, at, vol, mx=4):
        if n not in cache:
            x = sfx.decode(sfx.find(n))
            x = x[np.nonzero(np.abs(x).max(1) > .01)[0][0]:]
            cache[n] = x / np.abs(x).max() * .6
        i = max(0, int(at * SR))
        x = cache[n][:int(mx * SR)].copy()
        f = min(len(x) // 3, int(.4 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        x = x[:max(0, N - i)]
        fx[i:i + len(x)] += x * vol

    for n in DUR:
        v = sfx.decode(f'audio/vo_{n:02d}.mp3')[:round(VO[n] * SR)]
        i = round(st[n] * SR)
        v = v[:N - i]
        voice[i:i + len(v)] += v
    ev, bad = sfx.load()
    assert not bad, bad
    k = 0
    for n, t, name_, vol, mx in ev:
        if n in DUR and t < DUR[n]:
            add(name_, st[n] + t - .04, vol, mx)
            k += 1
    for n, S in P.items():
        for s in S:
            if s['whip']:
                add('whoosh', st[n] + s['t'] - .08, .16)
            for c in s['caps']:
                if 'k' in c[1]:
                    add('stamp_thud', st[n] + c[0] - .02, .45)
                elif c[1][0] != 's':
                    add('pop', st[n] + c[0] - .03, .18)
    m = sfx.decode('D:/henry_ford_video/public/audio/bg_music.mp3')
    m = np.tile(m, (N // len(m) + 1, 1))[:N] * .16
    m[-2 * SR:] *= np.linspace(1, 0, 2 * SR)[:, None]
    mix = (voice * 1.15 + fx * .8 + m).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', 'out/mix.wav'], input=mix.tobytes(), check=True)
    print('listed effects', k)


def join(out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/list.txt', '-i', 'out/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out)


def one(j):
    part, t, tag = j
    P, _ = load()
    im = cv2.resize(frame(part, P[part], t), (480, 270), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f'{part}:{t:.1f} {tag}', (4, 264), 0, .45, (0, 0, 255), 1, cv2.LINE_AA)
    return im


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'part' or c == 'render' and (len(sys.argv) < 4 or float(sys.argv[3]) - float(sys.argv[2]) > 180):     # tests of up to 3 minutes stay free
        sys.path.append(os.path.join(HERE, '..'))
        import gate
        gate.require(HERE)
    if c == 'check':
        P, bad = load()
        n = sum(map(len, P.values()))
        print(n, 'shots, average', round(sum(DUR.values()) / n, 2), 's')
        print('\n'.join(bad) or 'no problems')
    elif c == 'sheet':
        P, _ = load()
        J = [(n, s['end'] - .12 if s['end'] - s['t'] < 1.5 or len(s['caps']) < 2 else x, f"L{s['ln']}") for n, S in P.items() for s in S for x in ([s['end'] - .12] if len(s['caps']) < 2 else [s['caps'][-1][0] - .1 if s['caps'][-1][0] - .1 > s['t'] else s['t'] + .4, s['end'] - .12])]
        with ProcessPoolExecutor(5) as ex:
            T = list(ex.map(one, J, chunksize=6))
        while len(T) % 4:
            T.append(T[0] * 0)
        for i in range(0, len(T), 28):
            cv2.imwrite(f'check/film_{i // 28}.jpg', np.vstack([np.hstack(T[j:j + 4]) for j in range(i, min(len(T), i + 28), 4)]))
        print(len(J), 'stills')
    elif c == 'render':
        render(*map(float, sys.argv[2:4]))
    elif c == 'part':                       # used by the GitHub workflow: one part per machine
        render(workers=os.cpu_count(), only=int(sys.argv[2]))
    elif c == 'sound':
        sound()
    elif c == 'join':
        join(sys.argv[2])
