"""Shots drawn in code: maps, charts, documents, clocks...  In shots.txt: KIND | title; time~field~field; ...   Every kind is one function here."""
import math, os
import cv2
import numpy as np
import engine as e
from engine import W, H, YEL, CREAM, RED, INK
HERE = os.path.dirname(os.path.abspath(__file__))
GREEN, BLUE, ORANGE, GOLD, WOOD = (96, 170, 84), (206, 140, 70), (60, 140, 240), (50, 190, 245), (58, 92, 140)
COL = [(190, 196, 60), (80, 170, 250), (90, 90, 230), (120, 190, 110), (200, 130, 170)]
PLAIN = (1, 0, 0)                            # text colour meaning "ink on paper": thin black letters, no outline
_c = {}


def install():
    """Adds the plain ink letters to the caption drawer."""
    outlined = e.sprite

    def sprite(txt, size, col):
        if tuple(col) != PLAIN:
            return outlined(txt, size, col)
        k = (txt, size, 'plain')
        if k not in _c:
            from PIL import Image, ImageDraw
            f = e.font(size)
            x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (4, 4))).multiline_textbbox((0, 0), txt, font=f, stroke_width=1, align='center', spacing=0)
            im = Image.new('L', (int(x1 - x0) + 8, int(y1 - y0) + 8), 0)
            ImageDraw.Draw(im).multiline_text((4 - x0, 4 - y0), txt, font=f, fill=255, stroke_width=1, stroke_fill=255, align='center', spacing=0)
            a = np.array(im, np.float32)[..., None]
            _c[k] = (np.zeros(a.shape[:2] + (3,), np.float32) + 24, a / 255)
        return _c[k]
    e.sprite = sprite


ease = lambda k: 1 - (1 - max(0, min(1, k))) ** 3
spring = lambda v, d=.28: 0 if v <= 0 else min(1, v / d) * (1 + .2 * math.sin(min(1, v / d) * math.pi))
F = float


def grad(a, b):
    k = ('g', a, b)
    if k not in _c:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.3, 0, 1)[..., None]
        _c[k] = np.uint8(np.array(a) * (1 - d) + np.array(b) * d)
    return _c[k].copy()


NIGHT, TEAL, WINE, FOREST = ((92, 62, 40), (44, 28, 18)), ((112, 100, 38), (52, 44, 16)), ((62, 44, 104), (30, 20, 50)), ((66, 92, 44), (30, 42, 20))


def desk():
    if 'desk' not in _c:
        im = grad((64, 104, 158), (34, 58, 92))
        r = np.random.default_rng(3)
        for y in range(0, H, 135):
            e.line(im, [(0, y), (W, y + 8)], (30, 50, 80), 7)
            for _ in range(5):
                x, q = r.uniform(0, W), y + r.uniform(25, 115)
                e.line(im, [(x, q), (x + r.uniform(90, 360), q + 3)], (44, 74, 116), 4)
        _c['desk'] = im
    return _c['desk'].copy()


def poly(im, p, col, th=9):
    q = [np.int32(np.array(p, float) * 16)]
    cv2.fillPoly(im, q, col, cv2.LINE_AA, 4)
    if th:
        cv2.polylines(im, q, True, INK, th, cv2.LINE_AA, 4)


def box(im, x0, y0, x1, y1, col, th=9, r=0):
    if r:
        a = [(cx + r * math.cos(math.radians(d)), cy + r * math.sin(math.radians(d))) for cx, cy, s in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for d in range(s, s + 91, 15)]
        poly(im, a, col, th)
    else:
        poly(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, th)


def circ(im, c, r, col, th=9):
    e.ell(im, c, (r + th / 2, r + th / 2), INK)
    e.ell(im, c, (r - th / 2, r - th / 2), col)


def text(im, t, x, y, size, col=CREAM, u=9, mw=1640, left=False):
    if u <= 0:
        return
    size = e.fit(t, size, mw)
    if left:
        e.put(im, e.sprite(t, size, col), 0, y, left=x)
    else:
        e.pop(im, t, x, y, size, col, u, mw)


def title(im, t):
    if t:
        e.put(im, e.sprite(t, e.fit(t, 78, 1640), CREAM), W / 2, 96)


def tilt(im, ang, z=1):
    return cv2.warpAffine(im, cv2.getRotationMatrix2D((W / 2, H / 2), ang, z), (W, H), borderMode=cv2.BORDER_REFLECT)


def cross(im, x, y, r, v):
    for i, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        k = ease((v - .1 * i) / .15)
        if v > .1 * i:
            q = [(x + a[0] * r, y + a[1] * r), (x + (a[0] + (b[0] - a[0]) * k) * r, y + (a[1] + (b[1] - a[1]) * k) * r)]
            e.line(im, q, INK, int(r * .62) + 8), e.line(im, q, RED, int(r * .62))


def tick(im, x, y, r, v):
    p = np.array([(x - r, y), (x - .25 * r, y + .75 * r), (x + 1.1 * r, y - .9 * r)], float)
    k = ease(v / .22) * 2
    q = [p[0], p[0] + (p[1] - p[0]) * min(1, k)] + ([p[1] + (p[2] - p[1]) * (k - 1)] if k > 1 else [])
    if v > 0:
        e.line(im, q, INK, int(r * .62) + 8), e.line(im, q, GREEN, int(r * .62))


def note(im, x, y, w, col=(104, 168, 116)):
    """A banknote."""
    h = w * .46
    box(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, 6)
    e.ell(im, (x, y), (h * .3, h * .3), (176, 220, 190))


def coin(im, x, y, r, sq=1):
    e.ell(im, (x, y), (max(3, r * abs(sq)) + 4, r + 4), INK)
    e.ell(im, (x, y), (max(2, r * abs(sq)), r), GOLD)
    e.ell(im, (x, y), (max(1, r * abs(sq) * .7), r * .7), (40, 160, 225))


def icon(im, n, x, y, s, t=0):
    """Small ink drawings: s is about half the height."""
    b = lambda a0, b0, a1, b1, c, th=7: box(im, x + a0 * s, y + b0 * s, x + a1 * s, y + b1 * s, c, th)
    p = lambda q, c, th=7: poly(im, [(x + a * s, y + d * s) for a, d in q], c, th)
    ln = lambda q, c, th: e.line(im, [(x + a * s, y + d * s) for a, d in q], c, th)
    if n == 'coin':
        coin(im, x, y, s * .8, max(.3, abs(math.cos(t * 2))))
    elif n == 'coins':
        for i in range(5):
            cv2.ellipse(im, (int(x), int(y + (.7 - .32 * i) * s)), (int(s * .8), int(s * .3)), 0, 0, 360, INK, -1, cv2.LINE_AA)
            cv2.ellipse(im, (int(x), int(y + (.66 - .32 * i) * s)), (int(s * .7), int(s * .22)), 0, 0, 360, GOLD, -1, cv2.LINE_AA)
    elif n == 'bills':
        for i in range(4):
            note(im, x + (i % 2) * s * .12, y + (.55 - .3 * i) * s, s * 1.7)
    elif n == 'umbrella':
        ln([(0, -.8), (0, .8), (.16, .95), (.32, .8)], INK, max(6, int(s * .13)))
        p([(math.cos(math.radians(a)) * .95, -.02 - .85 * math.sin(math.radians(a))) for a in range(0, 181, 12)] + [(-.62, .12), (-.32, -.02), (0, .12), (.32, -.02), (.62, .12)], (70, 70, 214))
    elif n == 'factory':
        b(-.9, -.1, .9, .85, (78, 96, 176)), b(-.75, -.9, -.45, -.1, (78, 96, 176)), b(-.25, -.7, .05, -.1, (78, 96, 176))
        for i in range(3):
            b(-.7 + .55 * i, .2, -.4 + .55 * i, .5, (120, 220, 250), 5)
    elif n == 'office':
        b(-.6, -.95, .6, .9, (196, 160, 110))
        for i in range(9):
            b(-.42 + .32 * (i % 3), -.75 + .42 * (i // 3), -.22 + .32 * (i % 3), -.5 + .42 * (i // 3), (130, 225, 250), 4)
        b(-.16, .5, .16, .9, (60, 80, 110), 5)
    elif n == 'bank':
        p([(-1, -.35), (0, -.95), (1, -.35)], (200, 206, 214)), b(-.95, .7, .95, .9, (200, 206, 214))
        for i in range(4):
            b(-.8 + .45 * i, -.3, -.55 + .45 * i, .7, (226, 230, 236), 5)
    elif n == 'house':
        b(-.7, -.1, .7, .85, (190, 206, 216)), p([(-.95, -.05), (0, -.9), (.95, -.05)], (70, 80, 150)), b(-.15, .3, .15, .85, (50, 60, 170), 5)
    elif n == 'person':
        p([(-.55, .9), (-.42, .15), (.42, .15), (.55, .9)], (200, 110, 60)), circ(im, (x, y - .38 * s), s * .48, (170, 200, 245), 7)
        for i in (-1, 1):
            e.ell(im, (x + i * .16 * s, y - .4 * s), (.05 * s, .11 * s), INK)
    elif n == 'people':
        for a, c in ((-.7, (110, 180, 110)), (.7, (90, 90, 210)), (0, (200, 110, 60))):
            X = x + a * s
            poly(im, [(X - .36 * s, y + .9 * s), (X - .28 * s, y + .2 * s), (X + .28 * s, y + .2 * s), (X + .36 * s, y + .9 * s)], c, 6)
            circ(im, (X, y - .15 * s), .33 * s, (170, 200, 245), 6)
    elif n == 'car':
        p([(-.55, -.1), (-.35, -.55), (.35, -.55), (.6, -.1)], (130, 215, 240)), b(-1, -.12, 1, .4, (70, 80, 220))
        for a in (-.55, .55):
            circ(im, (x + a * s, y + .42 * s), .24 * s, (90, 90, 90), 7)
    elif n == 'crash':
        icon(im, 'car', x, y, s)
        p([(math.cos(i * math.pi / 8) * (.6 if i % 2 else .3) + .8, math.sin(i * math.pi / 8) * (.6 if i % 2 else .3) - .3) for i in range(16)], YEL, 6)
    elif n == 'chip':
        for i in (-.5, 0, .5):
            for q in ([(i, -.95), (i, .95)], [(-.95, i), (.95, i)]):
                ln(q, INK, max(6, int(.2 * s))), ln(q, (190, 200, 206), max(3, int(.1 * s)))
        b(-.7, -.7, .7, .7, (90, 170, 80)), b(-.32, -.32, .32, .32, (60, 110, 50), 6)
    elif n == 'drone':
        p([(0, -.9), (.2, -.3), (.95, .45), (.95, .7), (.2, .5), (0, .75), (-.2, .5), (-.95, .7), (-.95, .45), (-.2, -.3)], (176, 176, 170))
        e.ell(im, (x, y - .3 * s), (.1 * s, .16 * s), INK)
    elif n == 'candy':
        for a in (-1, 1):
            p([(a * .5, 0), (a, -.4), (a, .4)], (120, 110, 235))
        circ(im, (x, y), .55 * s, (90, 80, 225), 8)
        ln([(-.3, .3), (.3, -.3)], CREAM, int(.12 * s))
    elif n == 'cola':
        p([(-.14, -.95), (.14, -.95), (.16, -.45), (.34, -.1), (.26, .25), (.36, .9), (-.36, .9), (-.26, .25), (-.34, -.1), (-.16, -.45)], (24, 32, 66)), b(-.32, .1, .32, .42, (60, 60, 215), 5)
    elif n == 'heart':
        p([(16 * math.sin(a) ** 3 / 17, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17) for a in np.linspace(0, math.tau, 40)], (90, 80, 225))
    elif n == 'phone':
        b(-.45, -.9, .45, .9, (60, 60, 66)), b(-.35, -.7, .35, .65, (230, 190, 120), 5)
    elif n == 'shoe':
        p([(-.8, -.5), (-.2, -.5), (.1, -.05), (.85, .15), (.95, .5), (-.85, .5)], (50, 84, 140)), b(-.87, .45, .97, .65, (40, 50, 70))
    elif n == 'hill':
        p([(-1, .8), (-1, -.7), (-.6, -.55), (.2, .3), (1, .7), (1, .8)], (250, 245, 240)), circ(im, (x - .45 * s, y - .6 * s), .22 * s, (255, 250, 245), 6)
    elif n == 'bond':
        b(-.75, -.6, .75, .6, (205, 232, 240)), b(-.62, -.47, .62, .47, (205, 232, 240), 4), circ(im, (x + .35 * s, y + .2 * s), .17 * s, RED, 5)
    elif n == 'book':
        b(-.7, -.85, .7, .85, (90, 130, 60)), b(-.7, -.85, -.5, .85, (60, 90, 40)), b(-.3, -.5, .5, -.1, (200, 232, 240), 5)


# ------------------------------------------------------------ the kinds. T = title, I = items (lists of fields), t = time, a, b = start and end of the shot
def LINE(T, I, t, a, b):
    """at~label~x~y~dx~dy : x and y from 0 to 1, dx dy move the label; the line reaches each point at its time"""
    im = grad(*NIGHT)
    title(im, T)
    X, Y = lambda v: 210 + 1500 * v, lambda v: 900 - 650 * v
    for i in range(1, 5):
        e.line(im, [(210, 900 - 162 * i), (1730, 900 - 162 * i)], (104, 78, 56), 4)
    e.line(im, [(210, 170), (210, 900), (1750, 900)], CREAM, 9)
    P = [(F(q[0]), X(F(q[2])), Y(F(q[3])), q[1], F(q[4]) if len(q) > 4 else 0, F(q[5]) if len(q) > 5 else 0) for q in I]
    pts, done = [P[0][1:3]], [P[0]]
    for (t0, x0, y0, *_), q in zip(P, P[1:]):
        s0 = max(t0, q[0] - 1.2, a)
        k = max(0, min(1, (t - s0) / max(.05, q[0] - s0)))
        if k > 0:
            pts.append((x0 + (q[1] - x0) * k, y0 + (q[2] - y0) * k))
        if t >= q[0]:
            done.append(q)
    if len(pts) > 1:
        poly(im, pts + [(pts[-1][0], 896), (pts[0][0], 896)], (120, 100, 44), 0)
        e.line(im, pts, INK, 25)
        e.line(im, pts, YEL, 13)
    e.ell(im, pts[-1], (22 + 4 * math.sin(t * 8),) * 2, INK), e.ell(im, pts[-1], (15, 15), RED)
    for q in done:
        if q[3]:
            e.ell(im, q[1:3], (19, 19), INK), e.ell(im, q[1:3], (12, 12), CREAM)
            n = q[3].count('\n') + 1
            y = q[2] - 58 - 34 * n
            hw = max(e.font(72).getlength(l) for l in q[3].split('\n')) / 2 + 30
            text(im, q[3], min(W - hw, max(225 + hw, q[1] + q[4])), (y if y > 150 else 165) + q[5], 72, CREAM, t - q[0] + .06, 900)
    return im


PLACE = dict(Kentucky=(1165, 500), Oregon=(118, 170), Omaha=(800, 372), Washington=(1352, 425), Chicago=(1042, 350), New_York=(1418, 343), San_Francisco=(50, 412), New_Bedford=(1494, 281), California=(110, 500), Nebraska=(700, 360))
VIEW = dict(usa=(-40, -30, 1616), east=(700, 60, 860), omaha=(520, 190, 560))


# the world map (World_location_map, public domain): 3840 x 1920, plain longitude and latitude.  view = left, top, width, countries to paint
LL = dict(Taiwan=(121, 23.7), Thailand=(100.9, 15.2), Singapore=(103.8, 1.35), China=(110, 33.5), Malaysia=(101.9, 4), Tehran=(51.4, 35.7))
WORLD = dict(home=(88, 38, 50, ('Taiwan', 'Thailand')), sea=(64, 45, 88, ('China',)), route=(42, 48, 86, ('Tehran',)))
PAINT = dict(Taiwan=(110, 190, 120), Thailand=(110, 190, 120), China=(120, 130, 225), Tehran=(120, 130, 225))


def world(v):
    lon, lat, wide, lit = WORLD[v]
    q = 3840 / 360
    x0, y0, z = (lon + 180) * q, (90 - lat) * q, W / (wide * q)
    k = ('world', v)
    if k not in _c:
        a = cv2.imread(os.path.join(HERE, 'maps', 'World_location_map.png'))[..., :3]
        ground = np.uint8(a[..., 0] < 245) * 255                 # cream land and grey borders, not the blue sea
        ground[(a.max(2) < 170)] = 255
        kinds = np.zeros(a.shape[:2], np.uint8)
        inside = np.uint8(cv2.inRange(a, (215, 245, 245), (238, 255, 255)))
        _, lab = cv2.connectedComponents(inside, connectivity=4)
        for i, n in enumerate(lit):
            X, Y = int((LL[n][0] + 180) * q), int((90 - LL[n][1]) * q)
            kinds[lab == lab[Y, X]] = i + 1
        M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
        big = lambda m: cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_CUBIC), (9, 9), 0) > 127
        g = big(ground)
        edge = big(np.uint8(inside == 0) * 255) & g
        out = np.full((H, W, 3), (150, 104, 56), np.uint8)
        for y in range(0, H, 90):
            for x in range((y // 90 % 2) * 110, W, 220):
                e.line(out, [(x, y), (x + 26, y - 9), (x + 52, y)], (170, 124, 72), 5)
        out[cv2.warpAffine(np.uint8(g) * 255, np.float32([[1, 0, 12], [0, 1, 14]]), (W, H)) > 0] = (104, 70, 36)
        out[g] = (150, 208, 224)
        for i, n in enumerate(lit):
            out[big(np.uint8(kinds == i + 1) * 255)] = PAINT[n]
        out[edge] = (84, 124, 140)
        c, _ = cv2.findContours(np.uint8(g) * 255, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(out, c, -1, INK, 6, cv2.LINE_AA)
        _c[k] = out
    return _c[k].copy(), lambda n: (((LL[n][0] + 180) * q - x0) * z, ((90 - LL[n][1]) * q - y0) * z)


def land(v):
    if v in WORLD:
        return world(v)
    k = ('map', v)
    if k not in _c:
        x0, y0, w = VIEW[v]
        a = cv2.imread(os.path.join(HERE, '..', 'henry-ford-3d', 'maps', 'Blank_US_Map_(states_only).png'), -1)
        s = a.shape[0] / 1000
        cv2.fillPoly(a, [np.int32(np.array([(0, 708), (250, 708), (367, 822), (508, 822), (603, 916), (603, 1000), (0, 1000)]) * s)], (0, 0, 0, 0))
        z = W / (w * s)
        M = np.float32([[z, 0, -x0 * s * z], [0, z, -y0 * s * z]])
        m = cv2.GaussianBlur(cv2.warpAffine(a[..., 3], M, (W, H), flags=cv2.INTER_CUBIC), (5, 5), 0) > 127
        lit = cv2.warpAffine(a[..., :3].min(2), M, (W, H), flags=cv2.INTER_CUBIC) > 205
        out = np.full((H, W, 3), (150, 104, 56), np.uint8)
        for y in range(0, H, 90):
            for x in range((y // 90 % 2) * 110, W, 220):
                e.line(out, [(x, y), (x + 26, y - 9), (x + 52, y)], (170, 124, 72), 5)
        u8 = np.uint8(m) * 255
        out[cv2.warpAffine(u8, np.float32([[1, 0, 12], [0, 1, 14]]), (W, H)) > 0] = (104, 70, 36)
        out[m] = (150, 208, 224)
        out[m & lit] = (104, 150, 170)
        c, _ = cv2.findContours(u8, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(out, c, -1, INK, 7, cv2.LINE_AA)
        _c[k] = out
    x0, y0, w = VIEW[v]
    return _c[k].copy(), lambda n: tuple((q - o) * W / w for q, o in zip(PLACE[n], (x0, y0)))


def MAP(T, I, t, a, b):
    """title = view; at~pin~place~label~l/r   or   at~route~from~to~seconds"""
    im, f = land(T)
    k = (t - a) / (b - a)
    for q in I:
        if q[1] == 'route' and t > F(q[0]):
            e.route(im, f(q[2]), f(q[3]), (t - F(q[0])) / F(q[4]), .18)
    for q in I:
        u = t - F(q[0])
        if q[1] == 'pin' and u > 0:
            x, y = f(q[2])
            e.pin(im, (x, y), u)
            w = e.font(76).getlength(q[3].split('\n')[0])
            side = -1 if len(q) > 4 and q[4] == 'l' else 1
            text(im, q[3], x + side * (w / 2 + 50), y - 58, 76, CREAM, u - .1)
        elif q[1] == 'text' and u > 0:
            text(im, q[2], W / 2, F(q[3]), 96, YEL, u)
    return tilt(im, 0, 1 + .06 * k)


def stamp(im, s, v, cx, cy):
    k = ('st', s)
    if k not in _c:
        c, a = e.sprite(s, 150, RED)
        h, w = a.shape[:2]
        A, C = np.zeros((h + 90, w + 130), np.uint8), np.zeros((h + 90, w + 130, 3), np.uint8)
        for g, col in ((24, INK), (13, RED)):
            cv2.rectangle(A, (22, 22), (w + 108, h + 68), 255, g, cv2.LINE_AA)
            cv2.rectangle(C, (22, 22), (w + 108, h + 68), col, g, cv2.LINE_AA)
        A[45:45 + h, 65:65 + w] = np.maximum(A[45:45 + h, 65:65 + w], np.uint8(a[..., 0] * 255))
        C[45:45 + h, 65:65 + w] = np.where(a > 0, c, C[45:45 + h, 65:65 + w])
        _c[k] = (C, A)
    C, A = _c[k]
    z = min(1, 1150 / C.shape[1]) * (1 + 1.3 * max(0, 1 - v / .13))
    M = cv2.getRotationMatrix2D((C.shape[1] / 2, C.shape[0] / 2), 8, z)
    M[:, 2] += (cx - C.shape[1] / 2, cy - C.shape[0] / 2)
    al = cv2.warpAffine(A, M, (W, H))[..., None] / 255.
    im[:] = np.uint8(im * (1 - al) + cv2.warpAffine(C, M, (W, H), borderMode=cv2.BORDER_REPLICATE) * al)


def DOC(T, I, t, a, b):
    """title = heading on the paper; at~text   at~!STAMP   at~-text (struck through right after)"""
    k = ('doc', T)
    im = desk()
    u = t - a
    n = len([q for q in I if q[1][0] != '!'])
    st = 170 if n > 2 else 190
    hh = 330 + st * max(n, 2)
    w, y0, y1 = 700, 545 - hh // 2, 545 + hh // 2
    L0 = 1240
    lay = im.copy()
    poly(lay, [(960 - w + 16, y0 + 20), (960 + w + 16, y0 + 20), (960 + w + 16, y1 + 20), (960 - w + 16, y1 + 20)], (22, 38, 62), 0)
    box(lay, 960 - w, y0, 960 + w, y1, (214, 236, 244), 10)
    e.put(lay, e.sprite(T, e.fit(T, 96, L0), PLAIN), 960, y0 + 95)
    e.line(lay, [(960 - w + 70, y0 + 172), (960 + w - 70, y0 + 172)], INK, 7)
    i = 0
    for q in I:
        v = t - F(q[0])
        if q[1][0] == '!':
            continue
        y = y0 + 280 + st * i
        i += 1
        s = q[1].lstrip('-')
        if v > 0:
            sz = e.fit(s, 88, L0)
            m = max(1, int(v * 45))
            e.put(lay, e.sprite(s[:m], sz, PLAIN), 0, y, left=960 - w + 80)
            if q[1][0] == '-' and v > .75:
                L = e.font(sz).getlength(s)
                e.line(lay, [(960 - w + 70, y + 6), (960 - w + 70 + (L + 30) * ease((v - .75) / .25), y - 4)], RED, 14)
        else:
            e.line(lay, [(960 - w + 80, y + 30), (960 + w - 80, y + 30)], (178, 206, 216), 5)
    lay = tilt(lay, -1.6)
    for q in I:
        if q[1][0] == '!' and t > F(q[0]):
            stamp(lay, q[1][1:], t - F(q[0]), 1200, y1 - 100)
    if u < .22:
        s = int((1 - ease(u / .22)) * 900)
        im[s:] = lay[:H - s]
    else:
        im = lay
    return im


def CARD(T, I, t, a, b):
    """white handwriting on black: at~line~colour(y/r/none)"""
    im = np.full((H, W, 3), (16, 13, 12), np.uint8)
    n = len(I)
    st = min(230, 860 / n)
    for i, q in enumerate(I):
        e.typed(im, q[1], 960, 540 + (i - (n - 1) / 2) * st, 118, {'y': YEL, 'r': RED}.get(q[2] if len(q) > 2 else '', CREAM), t - F(q[0]) + .05, 1640, 1.2)
    return im


def LIST(T, I, t, a, b):
    """at~text~y/n/-~(later mark time)"""
    im = e.motes(grad(*TEAL), t)
    title(im, T)
    n = len(I)
    st = min(230, 810 / n)
    for i, q in enumerate(I):
        y, v = 590 + st * (i - (n - 1) / 2), t - F(q[0])
        s = spring(v)
        box(im, 210, y - st * .4, 1710, y + st * .4, (80, 72, 30) if v <= 0 else (232, 240, 244), 8, 22)
        if v > 0:
            z = e.fit(q[1], min(84, st * .5), 1180)
            e.put(im, e.sprite(q[1], max(10, int(z * min(1, .4 + s * .6))), PLAIN), 0, y, left=430)
            m = v if len(q) < 4 else t - F(q[3])
            if q[2] == 'y':
                tick(im, 315, y, st * .2, m - .15)
            elif q[2] == 'n':
                cross(im, 315, y, st * .17, m - .15)
            elif q[2] != '-':
                icon(im, q[2], 315, y, st * .3, t)
    return im


def TAG(T, I, t, a, b):
    """a hanging price tag: at~price ; the older price is crossed out"""
    im = e.motes(grad(*WINE), t)
    title(im, T)
    L = [q for q in I if t >= F(q[0])]
    lay, m = np.zeros_like(im), np.zeros((H, W), np.uint8)
    P = [(560, 300), (1480, 300), (1480, 860), (560, 860), (400, 580)]
    cv2.fillPoly(m, [np.int32(P)], 255)
    cv2.polylines(m, [np.int32(P)], True, 255, 14)
    poly(lay, P, (150, 214, 236), 14)
    circ(lay, (500, 580), 30, (62, 44, 90), 10)
    if L:
        now, u = L[-1], t - F(L[-1][0])
        if len(L) > 1:
            o = L[-2][1]
            z = e.fit(o, 90, 700)
            e.put(lay, e.sprite(o, z, PLAIN), 1020, 410)
            w = e.font(z).getlength(o) / 2 + 20
            e.line(lay, [(1020 - w, 425), (1020 - w + 2 * w * ease(u / .2), 395)], RED, 15)
        text(lay, now[1], 1020, 600 if len(L) > 1 else 570, 190, YEL, u + .02, 800)
        if len(now) > 2:
            text(lay, now[2], 1020, 775, 72, PLAIN, u - .1, 800)
    M = cv2.getRotationMatrix2D((500, 100), 3.2 * math.sin((t - a) * 2.1) * math.exp(-(t - a) * .25), 1)
    e.line(im, [(500, 0), (500, 90)], INK, 12)
    lay, m = cv2.warpAffine(lay, M, (W, H)), cv2.warpAffine(m, M, (W, H))
    p = M @ np.array([500, 580, 1])
    al = m[..., None] / 255.
    im = np.uint8(im * (1 - al) + lay * al)
    e.line(im, [(500, 0), tuple(p)], INK, 12), e.line(im, [(500, 0), tuple(p)], (90, 170, 214), 5)
    return im


def FLOW(T, I, t, a, b):
    """title*loop or title*row ; at~label~icon : boxes joined by arrows, one more each time"""
    T, _, how = T.partition('*')
    im = e.motes(grad(*NIGHT), t)
    title(im, T)
    n = len(I)
    if how == 'loop':
        C = [(960 + 560 * math.cos(-math.pi / 2 + i * math.tau / n), 600 + 300 * math.sin(-math.pi / 2 + i * math.tau / n)) for i in range(n)]
    else:
        C = [(960 + (i - (n - 1) / 2) * (1560 / n), 560) for i in range(n)]
    r = 118 if how == 'loop' else min(190, 560 / n)
    pairs = [(i, (i + 1) % n) for i in range(n if how == 'loop' else n - 1)]
    for i, j in pairs:
        u = t - (F(I[j][0]) if j else F(I[i][0]) + .8)
        if u > 0:
            p, q = np.array(C[i]), np.array(C[j])
            d = (q - p) / np.linalg.norm(q - p)
            p, q = p + d * (r + 26), q - d * (r + 26)
            z = p + (q - p) * ease(u / .3)
            nn = np.array([-d[1], d[0]])
            for c, th in ((INK, 27), (YEL, 13)):
                e.line(im, [p, z - d * 14], c, th)
            poly(im, [z + d * 12, z - d * 34 + nn * 30, z - d * 34 - nn * 30], YEL, 7)
            g = (t * .7 + i * .3) % 1
            if u > .4:
                coin(im, *(p + (q - p) * g), 21, math.cos(t * 5))
    for i, q in enumerate(I):
        u = t - F(q[0])
        if u > 0:
            s = spring(u)
            circ(im, C[i], max(8, r * s), (232, 240, 244), 11)
            icon(im, q[2], *C[i], max(3, r * .58 * s), t)
            text(im, q[1], C[i][0], C[i][1] + r + 50 + 24 * q[1].count('\n'), 58, CREAM, u - .08, 1560 / n - 24)
    return im


def PIE(T, I, t, a, b):
    """at~label~share~colour number"""
    im = e.motes(grad(*FOREST), t)
    title(im, T)
    c, r, s0 = (640, 600), 350, -90
    e.ell(im, (c[0] + 14, c[1] + 18), (r + 8, r + 8), (24, 34, 18))
    e.ell(im, c, (r + 9, r + 9), INK), e.ell(im, c, (r, r), (92, 112, 74))
    for i, q in enumerate(I):
        u, sh = t - F(q[0]), F(q[2])
        k = ease(u / .7)
        if u > 0:
            col = COL[int(q[3])]
            an = np.radians(np.linspace(s0, s0 + 360 * sh * k, 90))
            poly(im, [c] + [(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for x in an], col, 8)
            y = 350 + i * 190
            box(im, 1110, y - 38, 1186, y + 38, col, 8)
            z = e.fit(q[1], 70, 580)
            e.put(im, e.sprite(q[1], z, CREAM), 0, y, left=1220)
        s0 += 360 * sh
    return im


def CAL(T, I, t, a, b):
    """a tear-off calendar: at~month~day~year"""
    im = e.motes(grad(*WINE), t)
    title(im, T)
    L = [q for q in I if t >= F(q[0]) - .05] or [I[0]]

    def page(q):
        p = grad(*WINE)
        box(p, 610, 210, 1310, 980, (232, 240, 244), 12)
        box(p, 610, 210, 1310, 400, (60, 56, 206), 12)
        text(p, q[1], 960, 306, 112, CREAM, 9, 640)
        text(p, q[2], 960, 640, 330 if len(q[2]) < 3 else 200, PLAIN, 9, 640)
        text(p, q[3], 960, 890, 112, PLAIN, 9, 640)
        return p[200:990, 600:1320]
    q, u = L[-1], t - F(L[-1][0]) + .05
    for i in (2, 1):
        box(im, 610 + 9 * i, 210 + 11 * i, 1310 + 9 * i, 980 + 11 * i, (206, 218, 224), 8)
    im[200:990, 600:1320] = page(q)
    if len(L) > 1 and u < .35:
        o = page(L[-2])
        k = u / .35
        M = cv2.getRotationMatrix2D((360, 0), 34 * k, 1)
        M[:, 2] += (600 - 500 * k, 200 + 1100 * k * k)
        lay, m = cv2.warpAffine(o, M, (W, H)), cv2.warpAffine(np.full(o.shape[:2], 255, np.uint8), M, (W, H))
        im[m > 127] = lay[m > 127]
    for x in (770, 1150):
        box(im, x - 17, 165, x + 17, 262, (150, 150, 158), 9, 14)
    return im


def NEWS(T, I, t, a, b):
    """title = name of the paper; at~HEADLINE~small line~icon"""
    im = desk()
    q = I[0]
    u = t - a
    w = desk()
    for d, c in ((14, (24, 40, 64)), (0, (206, 224, 230))):
        box(w, 330 + d, 40 + d, 1590 + d, 1050 + d, c, 0 if d else 9)
    e.put(w, e.sprite(T, e.fit(T, 104, 1100), PLAIN), 960, 128)
    e.line(w, [(380, 205), (1540, 205)], INK, 9), e.line(w, [(380, 222), (1540, 222)], INK, 4)
    n = q[1].count('\n') + 1
    e.put(w, e.sprite(q[1], e.fit(q[1], 150 if n < 2 else 124, 1140), PLAIN), 960, 370)
    box(w, 400, 545, 900, 985, (188, 200, 170), 8)
    icon(w, q[3], 650, 770, 165, 0)
    if q[2]:
        e.put(w, e.sprite(q[2], e.fit(q[2], 72, 580), PLAIN), 1230, 640)
    for i in range(5):
        y = 760 + 48 * i
        e.line(w, [(950, y), (1520 - (170 if i == 4 else 0), y)], (150, 164, 172), 15)
    k = ease(u / .4)
    if k < 1:
        m = np.zeros((H, W), np.uint8)
        cv2.rectangle(m, (325, 35), (1604, 1064), 255, -1)
        M = cv2.getRotationMatrix2D((960, 545), 540 * (1 - k) + 2, .15 + .85 * k)
        lay, m = cv2.warpAffine(w, M, (W, H)), cv2.warpAffine(m, M, (W, H))
        im[m > 127] = lay[m > 127]
        return im
    return tilt(w, 2)


def DIAL(T, I, t, a, b):
    """a needle: at~position 0..1~caption~colour ; title = left/right words"""
    im = e.motes(grad(*NIGHT), t)
    l, r = T.split('/')
    c = (960, 800)
    for i in range(30):
        x0, x1 = math.pi * (1 + i / 30), math.pi * (1 + (i + 1.05) / 30)
        k = i / 29
        col = tuple(int(v) for v in np.array((70, 70, 220)) * (1 - k) + np.array((90, 190, 90)) * k)
        poly(im, [(c[0] + R * math.cos(x), c[1] + R * math.sin(x)) for R, x in ((560, x0), (560, x1), (380, x1), (380, x0))], col, 0)
    an = np.linspace(math.pi, math.tau, 80)
    e.line(im, [(c[0] + 565 * math.cos(x), c[1] + 565 * math.sin(x)) for x in an], INK, 13), e.line(im, [(c[0] + 375 * math.cos(x), c[1] + 375 * math.sin(x)) for x in an], INK, 13)
    e.line(im, [(395, 800), (585, 800)], INK, 13), e.line(im, [(1335, 800), (1525, 800)], INK, 13)
    text(im, l, 400, 880, 92, (110, 110, 240)), text(im, r, 1520, 880, 92, (120, 220, 120))
    v = .5
    for q in I:
        u = t - F(q[0])
        if u > 0:
            z = 1 - math.exp(-5 * u) * math.cos(9 * u)
            v = v + (F(q[1]) - v) * z
    x = math.pi * (1 + v + .008 * math.sin(t * 13))
    d, n = np.array((math.cos(x), math.sin(x))), np.array((-math.sin(x), math.cos(x)))
    poly(im, [c + d * 480, c + n * 24, c - n * 24], CREAM, 9)
    circ(im, c, 46, (60, 60, 210), 11)
    L = [q for q in I if t >= F(q[0])]
    if L and L[-1][2]:
        text(im, L[-1][2], 960, 125, 96, YEL, t - F(L[-1][0]))
    return im


def CLOCK(T, I, t, a, b):
    """title*hours the big hand runs during the shot ; at~caption"""
    T, _, h = T.partition('*')
    im = e.motes(grad(*TEAL), t)
    title(im, T)
    c, r = (960 if not I else 620, 600), 370
    e.ell(im, (c[0] + 14, c[1] + 18), (r + 14, r + 14), (34, 28, 10))
    circ(im, c, r + 14, (60, 130, 190), 12), circ(im, c, r - 22, (236, 242, 246), 9)
    for i in range(12):
        x = i * math.tau / 12
        e.line(im, [(c[0] + R * math.cos(x), c[1] + R * math.sin(x)) for R in (r - 52, r - (95 if i % 3 == 0 else 78))], INK, 14 if i % 3 == 0 else 8)
    k = min(1, (t - a) / max(.1, b - a - .4))
    m = F(h) * k
    x = m * math.tau - math.pi / 2
    sw = np.linspace(-math.pi / 2, x, 60) if F(h) < 1 else []
    if len(sw):
        poly(im, [c] + [(c[0] + 250 * math.cos(q), c[1] + 250 * math.sin(q)) for q in sw], (90, 190, 250), 0)
    y = (2 + m) * math.tau / 12 - math.pi / 2
    e.line(im, [c, (c[0] + 175 * math.cos(y), c[1] + 175 * math.sin(y))], INK, 24)
    e.line(im, [c, (c[0] + 275 * math.cos(x), c[1] + 275 * math.sin(x))], INK, 14)
    e.ell(im, c, (22, 22), RED)
    for i, q in enumerate(I):
        text(im, q[1], 1430, 600 + (i - (len(I) - 1) / 2) * 210, 110, YEL if i % 2 == 0 else CREAM, t - F(q[0]), 780)
    return im


def CASH(T, I, t, a, b):
    """towers of banknotes: at~label~blocks high (1..9)"""
    im = e.motes(grad(*FOREST), t)
    title(im, T)
    e.line(im, [(120, 930), (1800, 930)], CREAM, 9)
    n = len(I)
    w = min(330, 1300 / n)
    one = (-w - 26, 0, w + 26) if n == 1 else (0,)
    for i, q in enumerate(I):
        u, cx = t - F(q[0]), 960 + (i - (n - 1) / 2) * (w + 120)
        for j in range(int(q[2])):
            v = u - j * .07
            if v > 0:
                y = 890 - 72 * j - 500 * (1 - ease(v / .14)) * (v < .14)
                for d in one:
                    if d and j >= int(q[2]) - 1 - (d > 0):
                        continue
                    box(im, cx + d - w / 2, y - 36, cx + d + w / 2, y + 36, (104, 168, 116), 7)
                    box(im, cx + d - 34, y - 36, cx + d + 34, y + 36, (190, 226, 236), 5)
        text(im, q[1], cx, 890 - 72 * int(q[2]) - (52 if n == 1 else 40), 120 if n == 1 else 92, YEL, u - .07 * int(q[2]), 1500 if n == 1 else w + 110)
        if len(q) > 3:
            text(im, q[3], cx, 995, 76 if n == 1 else 60, CREAM, u, 1500 if n == 1 else w + 110)
    return im


def SPLIT(T, I, t, a, b):
    """title = left/right ; at~L or R~text~icon"""
    im = np.zeros((H, W, 3), np.uint8)
    im[:, :960], im[:, 960:] = (150, 104, 58), (74, 96, 190)
    e.line(im, [(960, 0), (960, H)], INK, 18)
    for s, x in zip(T.split('/'), (480, 1440)):
        text(im, s, x, 110, 92, YEL, 9, 860)
    m = {'L': 0, 'R': 0}
    N = {k: len([q for q in I if q[1] == k]) for k in 'LR'}
    for q in I:
        k = q[1]
        u, st = t - F(q[0]), 820 / N[k]
        y = 200 + st * (m[k] + .5)
        m[k] += 1
        if u > 0:
            x = 480 if k == 'L' else 1440
            ic = q[3] if len(q) > 3 else ''
            if ic:
                s = min(240, st * .33)
                icon(im, ic, x, y - st * .13, s * spring(u), t)
                text(im, q[2], x, y + st * .29 + 8, 84, CREAM, u - .05, 850)
            else:
                text(im, q[2], x, y, 84, CREAM, u, 850)
    return im


def GROW(T, I, t, a, b):
    """coins that multiply: at~how many"""
    im = e.motes(grad(*NIGHT), t)
    title(im, T)
    L = [q for q in I if t >= F(q[0])]
    n, u = (int(L[-1][1]), t - F(L[-1][0])) if L else (0, 0)
    o = int(L[-2][1]) if len(L) > 1 else 0
    if n:
        c = math.ceil(math.sqrt(n * 2.1))
        rw = math.ceil(n / c)
        r = min(150, 1500 / c / 2.3, 720 / rw / 2.3)
        for i in range(n):
            z = 1 if i < o else spring(u - (i - o) / max(1, n - o) * .35)
            if z > 0:
                coin(im, 960 + (i % c - (min(c, n) - 1) / 2) * r * 2.3, 590 + (i // c - (rw - 1) / 2) * r * 2.3, r * z, 1)
    return im


def POST(T, I, t, a, b):
    """a post on a screen: title = who ; at~text"""
    im = e.motes(grad((60, 50, 44), (20, 16, 14)), t)
    k = ease((t - a) / .3)
    y = 90 * (1 - k)
    box(im, 330, 230 + y, 1590, 850 + y, (38, 32, 30), 10, 46)
    circ(im, (470, 370 + y), 74, (190, 150, 90), 8)
    e.ell(im, (470, 350 + y), (28, 28), (230, 220, 214)), e.ell(im, (470, 418 + y), (48, 24), (230, 220, 214))
    e.put(im, e.sprite(T, 74, CREAM), 0, 370 + y, left=580)
    for q in I:
        e.typed(im, q[1], 960, 620 + y, 220, CREAM, t - F(q[0]) + .05, 1100, .5)
    return im


def TIME(T, I, t, a, b):
    """a line of moments: at~label over~label under"""
    im = e.motes(grad(*TEAL), t)
    title(im, T)
    n = len(I)
    X = [960 + (i - (n - 1) / 2) * (900 if n == 2 else 1300 / max(1, n - 1)) for i in range(n)]
    e.line(im, [(150, 590), (1770, 590)], (70, 60, 24), 20)
    L = [i for i, q in enumerate(I) if t >= F(q[0])]
    if L:
        i = L[-1]
        x = X[i] if not i else X[i - 1] + (X[i] - X[i - 1]) * ease((t - F(I[i][0])) / .3)
        e.line(im, [(150, 590), (x, 590)], INK, 28), e.line(im, [(150, 590), (x, 590)], YEL, 14)
    for i, q in enumerate(I):
        u = t - F(q[0]) - .12
        circ(im, (X[i], 590), 24 if u <= 0 else 24 + 20 * min(1, spring(u)), (112, 100, 38) if u <= 0 else RED, 9)
        if u > 0:
            mw = 780 if n == 2 else 1500 / n
            text(im, q[1], X[i], 440, 120, YEL, u, mw)
            text(im, q[2], X[i], 735 + 24 * q[2].count('\n'), 84, CREAM, u - .08, mw)
    return im


def BARS(T, I, t, a, b):
    """at~name~value~height 0..1~colour number"""
    return e.bars([(F(q[0]), q[1], q[2], F(q[3]), COL[int(q[4]) if len(q) > 4 else i]) for i, q in enumerate(I)], t, T, a, b - a)


def PANEL(T, I, t, a, b):
    im = e.motes(grad(*{'wine': WINE, 'teal': TEAL, 'green': FOREST}.get(T, NIGHT)), t)
    for i, q in enumerate(I):                # at~icon~x~y~size
        u = t - F(q[0])
        if u > 0:
            icon(im, q[1], F(q[2]) * W, F(q[3]) * H + 7 * math.sin(t * 2 + i), F(q[4]) * spring(u), t)
    return im


KINDS = {f.__name__: f for f in (LINE, MAP, DOC, CARD, LIST, TAG, FLOW, PIE, CAL, NEWS, DIAL, CLOCK, CASH, SPLIT, GROW, POST, TIME, BARS, PANEL)}


def draw(kind, spec, t, a, b):
    im = KINDS[kind](spec[0], spec[1], t, a, b)
    if kind in ('NEWS', 'SPLIT'):       # these would stand quite still: a slow push-in
        im = cv2.warpAffine(im, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + .045 * (t - a) / max(.1, b - a)), (W, H), flags=cv2.INTER_CUBIC)
    return im
