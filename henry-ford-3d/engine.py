"""Animates the scene pictures: blinks, head movement, lip-sync, camera moves, weather, maps, charts and captions."""
import json, math, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)))
cv2.setNumThreads(1)
FPS, W, H, SW, SH = 30, 1920, 1080, 2048, 1152
INK, YEL, CREAM, RED = (12, 12, 12), (70, 210, 255), (235, 245, 250), (60, 60, 235)
FACES = json.load(open('scenes/faces.json'))
FACES['sc09_sixcents'].append(dict(eyes=[[1264, 317, 14, 27], [1351, 310, 14, 27]], skin=[180, 205, 250], h=26.0, noblink=1))
FACES['sc02_farm'].append(dict(eyes=[[813, 349.5, 8.5, 16.5], [877.5, 351.5, 8.5, 16.5]], skin=[158, 196, 247], h=16.5))
FACES['sc12_edsel'].append(dict(eyes=[[1830, 357, 9, 17], [1890, 357, 9, 17]], skin=[180, 205, 250], h=18.0, noblink=1))
FACES['p4d_investors'].append(dict(eyes=[[318, 340, 9, 17], [375, 340, 9, 17]], skin=[190, 215, 250], h=18.0, noblink=1))
# mouths of everyone who speaks: x, y from the middle of the eyes, half width and height to wipe (unit: half an eye height); beard = no wipe
MOUTH = {('p2c_corn', 1): (-.5, 4.1, 1.5, .55, 'beard'), ('p2c_corn', 0): (.3, 3.1, 1.3, .55), ('p3d_fist', 0): (-.3, 2.9, 1.8, .6), ('p4d_investors', 1): (-.4, 4.35, 1.1, .4),
         ('p4d_investors', 0): (0, 4.3, 1.2, .42), ('p5c_fee', 1): (-.2, 4.2, 1.0, .42), ('p5c_fee', 0): (.3, 4.2, 1.2, .45), ('sc07_inspector', 0): (.9, 2.65, 1.4, .7),
         ('sc07_inspector', 1): (.35, 3.3, 1.3, 1.15), ('p8d_court', 0): (-.5, 4.45, 0, 0, 'black'), ('p8d_court', 1): (.5, 3.5, 1.5, .5), ('sc09_sixcents', 0): (.1, 2.9, 1.6, 1.05),
         ('sc09_sixcents', 1): (.75, 3.05, 1.15, 1.0), ('q10c_loan', 1): (-.1, 3.75, .9, .3), ('q10c_loan', 0): (.35, 3.0, 1.5, .5), ('q10d_dealer', 1): (-.3, 2.95, 1.3, .5),
         ('q10d_dealer', 0): (0, 3.15, 1.3, .5), ('sc12_edsel', 0): (-.7, 2.85, 1.6, .6), ('sc12_edsel', 1): (-.6, 2.85, 1.6, .6), ('sc01_hook', 0): (0, 3.1, 1.4, .5)}
SHAPE = {'A': (17, 0), 'B': (15, 5), 'C': (14, 10), 'D': (15, 15), 'E': (10, 11), 'F': (6, 7)}
CUES = {}
for n in range(1, 15):
    p = f'audio/cues_{n:02d}.tsv'
    if os.path.exists(p):
        CUES[n] = [(float(a), b) for a, b in (l.split() for l in open(p) if l.strip())]
_img = {}
SMUDGE = {}


def picture(name):
    if name not in _img:
        _img.clear()
        im = cv2.resize(cv2.imread(f'scenes/{name}.jpg'), (SW, SH))
        if name == 'sc02_farm':         # the father's left eye was drawn too pale
            ell(im, (813, 349.5), (8.5, 16.5), (8, 8, 8))
        for (x, y, r, sx, sy) in SMUDGE.get(name, ()):   # stray marks: cover with the skin next to them
            wipe(im, (x, y), (r, r * .8), np.median(im[sy - 4:sy + 5, sx - 4:sx + 5].reshape(-1, 3), 0))
        _img[name] = im
    return _img[name]


ramp = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))


def ell(im, c, ax, col, th=-1):
    cv2.ellipse(im, (int(c[0] * 16), int(c[1] * 16)), (max(1, int(ax[0] * 16)), max(1, int(ax[1] * 16))), 0, 0, 360, col, th, cv2.LINE_AA, 4)


def line(im, pts, col, th):
    cv2.polylines(im, [np.int32(np.array(pts) * 16)], False, col, max(1, int(round(th))), cv2.LINE_AA, 4)


def mid(q):
    return (q['eyes'][0][0] + q['eyes'][1][0]) / 2, (q['eyes'][0][1] + q['eyes'][1][1]) / 2


def wipe(im, c, ax, col):
    """Soft-edged patch of flat colour."""
    x0, y0, x1, y1 = [int(v) for v in (c[0] - ax[0] - 6, c[1] - ax[1] - 6, c[0] + ax[0] + 7, c[1] + ax[1] + 7)]
    x0, y0 = max(0, x0), max(0, y0)
    s = im[y0:y1, x0:x1]
    m = np.zeros(s.shape[:2], np.uint8)
    ell(m, (c[0] - x0, c[1] - y0), ax, 255)
    a = cv2.GaussianBlur(m, (5, 5), 0)[..., None] / 255.0
    s[:] = np.uint8(s * (1 - a) + np.array(col) * a)


def viseme(part, t):
    cur = 'X'
    for c, v in CUES.get(part, ()):
        if t < c - 0.03:
            break
        cur = v
    return SHAPE.get(cur)


_warp = {}


def warp(im, key, q, ang, dy):
    """Tilt and nod one head; the movement fades out around it."""
    h = q['h']
    if key not in _warp:
        if len(_warp) > 40:
            _warp.clear()
        cx, cy = mid(q)
        R = 13.5 * h
        x0, y0, x1, y1 = int(max(0, cx - R)), int(max(0, cy - R)), int(min(SW, cx + R)), int(min(SH, cy + 10 * h))
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt((xx - cx) ** 2 + ((yy - cy + 1.5 * h) * 1.0) ** 2) / h
        w = np.clip((13.3 - d) / 5.0, 0, 1)
        w *= np.clip((cy + 9.5 * h - yy) / (3.0 * h), 0, 1)
        for e, a in ((x0 > 0, xx - x0), (x1 < SW, x1 - 1 - xx), (y0 > 0, yy - y0)):
            if e:
                w *= np.clip(a / (2 * h), 0, 1)
        w = w * w * (3 - 2 * w)
        _warp[key] = (x0, y0, x1, y1, xx - x0, yy - y0, w, (xx - cx) * w, (yy - cy - 7 * h) * w)
    x0, y0, x1, y1, gx, gy, w, dxw, dyw = _warp[key]
    a = math.radians(ang)
    src = im[y0:y1, x0:x1].copy()
    im[y0:y1, x0:x1] = cv2.remap(src, gx + dyw * a, gy - dxw * a - w * dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def talk_mouth(im, name, k, part, t):
    q = FACES[name][k]
    M = MOUTH[(name, k)]
    h, s = q['h'], q['h'] / 17.0
    cx, cy = mid(q)
    x, y = cx + M[0] * h, cy + M[1] * h
    sh = viseme(part, t)
    if not sh:
        return False
    kind = M[4] if len(M) > 4 else ''
    if M[2]:
        if kind == 'beard':
            col = np.median(im[int(y + 1.0 * h):int(y + 1.8 * h), int(x - h):int(x + h)].reshape(-1, 3), 0)
        else:
            col = np.median(np.array([im[int(y + (M[3] + .55) * h), int(x + d * h)] for d in (-.7, 0, .7)]), 0)
        wipe(im, (x, y), (M[2] * h, M[3] * h), col)
    if kind == 'black':
        ell(im, (x, y), (1.35 * h, .55 * h + sh[1] * s * .5), (150, 175, 235))
        ell(im, (x, y), (1.0 * h, .12 * h + sh[1] * s * .5), (35, 20, 60))
        return True
    if sh[1]:
        ell(im, (x, y + sh[1] * s * .35), (sh[0] * s, sh[1] * s), INK)
        if sh[1] > 9:
            ell(im, (x, y + sh[1] * s * .85), (sh[0] * s * .55, sh[1] * s * .35), (70, 60, 190))
    else:
        line(im, [(x - 14 * s, y + 2 * s), (x, y), (x + 14 * s, y + 2 * s)], INK, 4.5 * s)
    return True


def alive(name, t, part, say, still=False):
    """The picture at time t, with everybody blinking and moving."""
    im = picture(name).copy()
    if still:
        return im
    for k, q in enumerate(FACES.get(name, [])):
        if q['h'] < 6:
            continue
        seed = (hash_(name) + k * 37) % 1000 / 1000.0
        per = 2.3 + 1.7 * seed
        talking = k == say and talk_mouth(im, name, k, part, t)
        if (t + seed * 9) % per < 0.13 and not q.get('noblink'):
            for ex, ey, ew, eh in q['eyes']:
                wipe(im, (ex, ey), (ew + 2.5, eh + 2.5), q['skin'])
                line(im, [(ex - ew * 1.2, ey + eh * .1), (ex, ey + eh * .3), (ex + ew * 1.2, ey + eh * .1)], INK, max(2, eh * .26))
        if k < 6 and q['h'] >= 9:
            s = q['h'] / 17.0
            f = 1.2 + seed
            ang = 1.1 * math.sin(t * f + seed * 20)
            dy = 1.6 * s * math.sin(t * (f + .7) + seed * 11)
            if talking:
                ang += 1.1 * math.sin(t * 5.1)
                dy += 3.2 * s * math.sin(t * 16)
            warp(im, (name, k), q, ang, dy)
    return im


def hash_(s):
    return sum((i + 1) * ord(c) for i, c in enumerate(s)) * 7919 % 100003


# ------------------------------------------------------------------ camera
def view(spec, name):
    """'w' wide, 'f0*1.7' on a face, '.7,.5*1.6' on a point -> centre and zoom in picture pixels."""
    p, _, z = spec.partition('*')
    z = float(z or 1)
    if p == 'w':
        return SW / 2, SH / 2, z
    if p[0] == 'f':
        q = FACES[name][int(p[1:])]
        x, y = mid(q)
        return x, y + 3.2 * q['h'], z
    x, y = map(float, p.split(','))
    return x * SW, y * SH, z


def camera(im, v, dx=0, dy=0):
    cx, cy, z = v
    z = max(1.0, z)
    w, h = SW / z, SH / z
    x0, y0 = min(max(0, cx - w / 2 + dx), SW - w), min(max(0, cy - h / 2 + dy), SH - h)
    k = W / w
    return cv2.warpAffine(im, np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]]), (W, H), flags=cv2.INTER_LINEAR if z < 1.25 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (x0, y0, k)


# ------------------------------------------------------------------ weather and particles (screen space)
def R_(seed, n, *lim):
    r = np.random.default_rng(seed)
    return np.column_stack([r.uniform(a, b, n) for a, b in lim])


RAIN = R_(1, 240, (-60, W + 380), (0, H + 100), (40, 95), (1500, 2400))
SNOW = R_(2, 170, (0, W), (0, H), (3, 9), (70, 190), (0, 6.28))
CONF = R_(3, 110, (0, W), (0, H), (8, 16), (170, 330), (0, 6.28), (0, 4))
BILLS = R_(4, 26, (0, W), (0, H), (34, 56), (190, 360), (0, 6.28))
DUST = R_(5, 60, (0, W), (0, H), (1.5, 4), (8, 26), (0, 6.28))


def tint(im, m, col, k):
    x, y, w, h = cv2.boundingRect(m)
    if not w:
        return im
    s = (slice(y, y + h), slice(x, x + w))
    a = m[s][..., None].astype(np.float32) * (k / 255)
    im[s] = np.uint8(im[s] * (1 - a) + np.array(col, np.float32) * a)
    return im


def particles(im, fx, t, u, dur, heads=()):
    if 'rain' in fx:
        m = np.zeros((H, W), np.uint8)
        for x, y, l, v in RAIN:
            yb = (y + v * t) % (H + 100) - 60
            xb = x - .22 * yb
            line(m, [(xb, yb), (xb - .22 * l, yb + l)], 255, 3)
        im = tint(im, m, (235, 200, 170), .42)
    if 'snow' in fx:
        for x, y, r, v, a in SNOW:
            ell(im, ((x + 40 * math.sin(t * 1.3 + a) - 60 * t) % W, (y + v * t) % (H + 20) - 10), (r, r), (255, 252, 250))
    if 'confetti' in fx:
        C = [(60, 60, 220), (240, 240, 245), (200, 110, 50), (70, 200, 250)]
        for x, y, r, v, a, c in CONF:
            q = cv2.boxPoints((((x + 50 * math.sin(t * 2 + a)) % W, (y + v * t) % (H + 40) - 20), (r * 1.6, max(2, r * abs(math.sin(t * 5 + a)))), math.degrees(a + t * 2)))
            cv2.fillPoly(im, [np.int32(q * 16)], C[int(c)], cv2.LINE_AA, 4)
    if 'bills' in fx:
        for x, y, r, v, a in BILLS:
            X, Y = (x + 60 * math.sin(t * 1.7 + a)) % W, (y + v * t) % (H + 160) - 80
            if any(math.hypot(X - hx, Y - hy) < hr + 60 for hx, hy, hr in heads):
                continue
            q = cv2.boxPoints(((X, Y), (r * 2.1, r * (.35 + .65 * abs(math.sin(t * 3 + a)))), 25 * math.sin(t * 2 + a)))
            cv2.fillPoly(im, [np.int32(q * 16)], (96, 150, 110), cv2.LINE_AA, 4)
            cv2.polylines(im, [np.int32(q * 16)], True, INK, 4, cv2.LINE_AA, 4)
            c = q.mean(0)
            ell(im, c, (r * .3, r * .24), (170, 215, 185))
    if 'dust' in fx:
        m = np.zeros((H, W), np.uint8)
        for x, y, r, v, a in DUST:
            ell(m, ((x + 30 * math.sin(t * .5 + a)) % W, (y - v * t) % H), (r, r), 255)
        im = tint(im, m, (190, 225, 245), .35)
    if 'burst' in fx and u < .8:
        k = u / .8
        for i in range(16):
            a = i * math.pi / 8
            c, s = math.cos(a), math.sin(a)
            r0, r1 = .62 + .5 * k, .62 + .5 * k + .16 * (1 - k)
            for col, th in ((INK, 17), (YEL, 8)):
                line(im, [(960 + 900 * c * r0, 540 + 560 * s * r0), (960 + 900 * c * r1, 540 + 560 * s * r1)], col, th)
    if 'speed' in fx:
        for i in range(16):
            r = np.random.default_rng(i)
            y, v, l = r.uniform(60, H - 60), r.uniform(2600, 4200), r.uniform(180, 420)
            x = W + 300 - (r.uniform(0, W) + v * t) % (W + 800)
            line(im, [(x, y), (x + l, y)], (250, 250, 250), 4)
    if 'flash' in fx and u < .16:
        im = cv2.addWeighted(im, u / .16, np.full_like(im, 255), 1 - u / .16, 0)
    if 'cameras' in fx:
        for i, tt in enumerate((.35, .8, 1.5, 2.1, 2.9, 3.6)):
            if 0 < u - tt < .12:
                im = cv2.addWeighted(im, .45, np.full_like(im, 255), .55, 0)
    if 'dark' in fx:
        k = ramp(u, .1, .5)
        im = np.uint8(im * (1 - .6 * k))
    return im


def smoke(im, pts, t, view_):
    x0, y0, k = view_
    for j, (px, py, s) in enumerate(pts):
        for i in range(6):
            a = (t * .45 + i / 6 + j * .13) % 1
            p = ((px * SW + 120 * a * s - x0) * k, (py * SH - 190 * a * s - y0) * k)
            r = (14 + 46 * a) * s * k
            m = min(1, (1 - a) * 2.2)
            if m > .05:
                r *= m
                ell(im, p, (r, r * .85), (150, 150, 150))
                ell(im, p, (r, r * .85), INK, max(2, int(3 * k)))


# ------------------------------------------------------------------ text
FONT = 'C:/Windows/Fonts/segoeprb.ttf'
_font, _spr = {}, {}


def font(s):
    if s not in _font:
        _font[s] = ImageFont.truetype(FONT, s)
    return _font[s]


def sprite(txt, size, col):
    key = (txt, size, col)
    if key not in _spr:
        if len(_spr) > 160:
            _spr.clear()
        f = font(size)
        sw = max(4, size // 9)
        d = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
        x0, y0, x1, y1 = d.multiline_textbbox((0, 0), txt, font=f, stroke_width=sw, align='center', spacing=0)
        im = Image.new('RGBA', (int(x1 - x0) + 8, int(y1 - y0) + 8), (18, 18, 18, 0))
        ImageDraw.Draw(im).multiline_text((4 - x0, 4 - y0), txt, font=f, fill=col[::-1] + (255,), stroke_width=sw, stroke_fill=(18, 18, 18, 255), align='center', spacing=0)
        a = np.array(im)
        _spr[key] = (a[..., 2::-1].astype(np.float32), a[..., 3:].astype(np.float32) / 255)
    return _spr[key]


def put(im, spr, cx, cy, left=None):
    rgb, a = spr
    h, w = a.shape[:2]
    x, y = int(left if left is not None else cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s, q = im[y0:y1, x0:x1], (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
    s[:] = np.uint8(s * (1 - a[q]) + rgb[q] * a[q])


def fit(txt, size, maxw):
    while size > 30 and max(font(size).getlength(l) for l in txt.split('\n')) > maxw:
        size -= 4
    return size


def pop(im, txt, cx, cy, size, col, u, maxw=1640):
    size = fit(txt, size, maxw)
    if u < .2:
        k = max(.3, min(1, u / .1)) * (1 + .16 * math.sin(min(1, u / .2) * math.pi))
        size = max(10, int(size * k))
    put(im, sprite(txt, size, col), cx, cy)


def typed(im, txt, cx, cy, size, col, u, maxw=1640, left=9):
    size = fit(txt, size, maxw)
    n = int(u * max(26, len(txt) / max(.3, .5 * left)))
    w = max(font(size).getlength(l) for l in txt.split('\n'))
    if n <= 0:
        return
    s = txt[:n] + ('' if n >= len(txt) else '|')
    put(im, sprite(s, size, col), 0, cy, left=cx - w / 2)


def count(a, b, fmt, u, dur=1.0):
    k = 1 - (1 - min(1, u / dur)) ** 3
    v = a + (b - a) * k
    return fmt.format(v if isinstance(b, float) else int(round(v)))


def head_span(name, q):
    """Left and right edge of a head, read from the picture at eye level."""
    if name == 'sc09_sixcents' and q.get('noblink'):
        return 1205, 1615
    g = cv2.cvtColor(picture(name), cv2.COLOR_BGR2GRAY)
    a, b = q['eyes']
    y, out = int((a[1] + b[1]) / 2), []
    for x, d in ((a[0] - a[2] - 5, -1), (b[0] + b[2] + 5, 1)):
        n = 0
        while 0 < x < SW - 1 and n < 11 * q['h'] and g[y, int(x)] > 62:
            x += d
            n += 1
        out.append(x)
    return out[0], out[1]


def speech_layout(txt, face, others, size=92):
    """Where a line of dialogue goes: beside the speaker, or above / below when another head is in the way."""
    fx, fy, fr = face
    lines = txt.count('\n') + 1
    width = lambda z: max(font(z).getlength(l) for l in txt.split('\n')) + 24
    for right in ((True, False) if fx < W / 2 else (False, True)):
        edge = W - 40 if right else 40
        for x, y, r in others:
            if y - r < H * .6 and x + r > 0 and x - r < W:
                if right and x > fx:
                    edge = min(edge, x - r - 15)
                if not right and x < fx:
                    edge = max(edge, x + r + 15)
        room = (edge - fx - fr - 50) if right else (fx - fr - 50 - edge)
        z = size
        while z > 60 and width(z) > room:
            z -= 4
        if width(z) <= room:
            s = 1 if right else -1
            cx = fx + s * (fr + 50 + width(z) / 2)
            cy = max(60 + lines * z * .7, min(fy - fr * .55, H * .5))
            tick = ((fx + s * (fr + 14), fy + 4), (fx + s * (fr + 50), fy - 20))
            return cx, cy, z, tick if cy + lines * z * .7 < fy - 24 else None
    z = fit(txt, size, 1640)
    need = lines * z * 1.4 + 40
    cx = min(W - 40 - width(z) / 2, max(40 + width(z) / 2, fx))
    top = min([fy - fr * 1.15] + [y - r * 1.15 for x, y, r in others if x + r > 0 and x - r < W])
    return (cx, 30 + need / 2, z, None) if top > need else (cx, H - 20 - need / 2, z, None)


def speech(im, txt, lay, u):
    cx, cy, z, tick = lay
    if tick:
        line(im, tick, INK, 20)
        line(im, tick, (255, 255, 255), 10)
    pop(im, txt, cx, cy, z, CREAM, u, 3000)


# ------------------------------------------------------------------ maps and charts
def flat_map(f, crop, hi):
    a = cv2.imread(f, -1)
    s = 1000 / a.shape[0]
    k = 2.6
    a = cv2.resize(a, None, fx=s * k, fy=s * k, interpolation=cv2.INTER_CUBIC if s * k > 1 else cv2.INTER_AREA)
    x0, y0, x1, y1 = [int(v * k) for v in crop]
    a = a[max(0, y0):y1, max(0, x0):x1]
    land = cv2.GaussianBlur(a[..., 3], (3, 3), 0) > 127
    m = np.uint8(land) * 255
    pad = [max(0, -y0), max(0, y1 - y0 - max(0, -y0) - a.shape[0]), max(0, -x0), max(0, x1 - x0 - max(0, -x0) - a.shape[1])]
    a = cv2.copyMakeBorder(a, *pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    m = cv2.copyMakeBorder(m, *pad, cv2.BORDER_CONSTANT, value=0)
    out = np.full(m.shape + (3,), (120, 84, 48), np.uint8)
    out[m > 0] = (150, 196, 214)
    border = (m > 0) & (a[..., :3].min(2) > 232)
    out[border] = (96, 132, 150)
    if hi:
        reg = np.uint8((m > 0) & ~border)
        ff = np.zeros((reg.shape[0] + 2, reg.shape[1] + 2), np.uint8)
        for hx, hy in hi:
            cv2.floodFill(reg, ff, (int(hx * k - x0), int(hy * k - y0)), 2)
        out[reg == 2] = (70, 176, 240)
    c, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(out, c, -1, INK, 5, cv2.LINE_AA)
    s2 = max(SW / out.shape[1], SH / out.shape[0])
    out = cv2.resize(out, None, fx=s2, fy=s2, interpolation=cv2.INTER_CUBIC)[:SH, :SW]
    return out, lambda x, y: ((x * k - x0) * s2, (y * k - y0) * s2)


_maps = {}


def usa():
    if 'u' not in _maps:
        _maps['u'] = flat_map('maps/Blank_US_Map_(states_only).png', (760, 60, 1560, 510), [(1120, 290), (1060, 178)])
    return _maps['u']


def samerica():
    if 's' not in _maps:
        _maps['s'] = flat_map('maps/South_America_blank_map.png', (-330, -40, 1030, 725), [(420, 300)])
    return _maps['s']


def pin(im, p, u, col=RED):
    k = min(1, u / .22)
    k = k * (1 + .5 * math.sin(k * math.pi))
    y = p[1] - 220 * (1 - min(1, u / .22))
    r = 26 * k
    if r > 2:
        cv2.fillPoly(im, [np.int32(np.array([(p[0] - r * .8, y - r * 1.8), (p[0] + r * .8, y - r * 1.8), (p[0], y)]) * 16)], INK, cv2.LINE_AA, 4)
        ell(im, (p[0], y - r * 2.2), (r * 1.15, r * 1.15), INK)
        ell(im, (p[0], y - r * 2.2), (r * .92, r * .92), col)
        ell(im, (p[0], y - r * 2.2), (r * .36, r * .36), (255, 255, 255))


def route(im, a, b, u, bend=.25):
    a, b = np.array(a, float), np.array(b, float)
    n = np.array([b[1] - a[1], a[0] - b[0]]) * bend
    q = [(1 - s) ** 2 * a + 2 * s * (1 - s) * ((a + b) / 2 + n) + s * s * b for s in np.linspace(0, 1, 60)]
    k = max(2, int(60 * min(1, u)))
    line(im, q[:k], INK, 17)
    for i in range(0, k - 1, 4):
        line(im, q[i:min(k, i + 3)], YEL, 8)


PANEL = None


def panel():
    global PANEL
    if PANEL is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.25, 0, 1)[..., None]
        PANEL = np.uint8(np.array((74, 58, 44)) * (1 - d) + np.array((38, 30, 24)) * d)
    return PANEL.copy()


def motes(im, t):
    """Slow drifting discs that keep a plain background alive."""
    lay = np.zeros((H, W), np.uint8)
    for i, (x, y, r, v, a) in enumerate(DUST[:26]):
        ell(lay, ((x + 34 * t * (1 if i % 2 else -1) + 40 * math.sin(t * .6 + a)) % W, (y - (v + 22) * t) % (H + 160) - 80), (r * 16, r * 16), 60 + 40 * (i % 3))
    return tint(im, lay, (150, 118, 84), .5)


def bars(items, t, title, t0=0, dur=5):
    """items: (time, label, value text, relative height, colour). The first bar grows as the shot opens; its value pops on the word."""
    im = motes(panel(), t)
    if title:
        put(im, sprite(title, fit(title, 70, 1600), CREAM), W / 2, 92)
    n = len(items)
    bw = min(330, 1300 // n)
    line(im, [(180, 900), (W - 180, 900)], (235, 245, 250), 8)
    for i, (at, lab, val, rel, col) in enumerate(items):
        g = t - (min(at, t0 + .25) if i == 0 else at)
        if g < 0:
            continue
        cx = W / 2 + (i - (n - 1) / 2) * (bw + 130)
        k = min(1, g / .55)
        h = 600 * rel * (1 - (1 - k) ** 3) * (1 + .07 * math.sin(min(1, g / .8) * math.pi)) + 3 * math.sin(t * 3 + i)
        h = max(8, h)
        cv2.rectangle(im, (int(cx - bw / 2), int(896 - h)), (int(cx + bw / 2), 896), col, -1, cv2.LINE_AA)
        cv2.rectangle(im, (int(cx - bw / 2), int(896 - h)), (int(cx + bw / 2), 896), INK, 8, cv2.LINE_AA)
        put(im, sprite(lab, fit(lab, 56, bw + 120), CREAM), cx, 965)
        if t >= at:
            pop(im, val, cx, max(222, 896 - h - 60), 84, YEL, t - at, bw + 130)
    z = 1 + .07 * min(1, (t - t0) / dur)
    return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .55 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
