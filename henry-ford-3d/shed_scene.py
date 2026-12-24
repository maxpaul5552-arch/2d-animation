"""The whole shed scene (narration part 3, 15.7 s -> 36.7 s), animated from one still plus code-drawn shots.

python shed_scene.py              full scene -> out/shed_scene.mp4
python shed_scene.py 17 32.4      check stills at those narration seconds -> check/shed/
"""
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import effects_test as fx
from effects_test import INK, SH, SW, ell, line, ramp

FPS, T0, T1, W, H = 30, 15.7, 36.6, 1920, 1080
RED, YEL, CREAM = (60, 60, 235), (70, 210, 255), (235, 245, 250)

# ---------------------------------------------------------------- faces
cues = [(float(a), b) for a, b in (l.split() for l in open('audio/shed_cues.tsv') if l.strip())]
SAY = {'B': [(23.75, 24.36), (24.70, 26.10), (27.88, 28.95)], 'H': [(26.52, 27.45), (29.32, 29.80), (30.05, 31.0)]}
BLINK = {'B': (19.6, 22.3, 24.52, 27.2, 29.0), 'H': (18.9, 21.4, 25.1, 27.62, 29.95, 33.6)}
SHOCK = [(29.40, 31.3)]                             # the assistant hears "No. Hand me the axe."


def mouth(k, t):
    if not any(a <= t < b for a, b in SAY[k]):
        return None
    cur = 'X'
    for c, v in cues:
        if t >= c - 0.03:
            cur = v
    return fx.SHAPE.get(cur)


def face(im, k, t):
    f = fx.FACE[k]
    blink = any(abs(t - q) < 0.06 for q in BLINK[k])
    dx = 0
    if k == 'H':
        dx = 7 * ramp(t, 24.0, 24.2) * (1 - ramp(t, 26.3, 26.5))
    elif 21.2 < t < 23.4:
        dx = -5
    big = 1.18 if k == 'B' and any(a < t < b for a, b in SHOCK) else 1
    for e in f['eyes']:
        if blink:
            line(im, [(e[0] - 11 + dx, e[1] + 2), (e[0] + dx, e[1] + 5), (e[0] + 11 + dx, e[1] + 2)], INK, 5)
        else:
            ell(im, (e[0] + dx, e[1]), (f['er'][0] * big, f['er'][1] * big), INK)
    mx, my = f['mouth']
    sh = mouth(k, t)
    if big > 1:
        sh = (13, 17)
    if k == 'H':
        if sh and sh[1]:
            ell(im, (mx, my + sh[1] * 0.75), sh, INK)
            if sh[1] > 9:
                ell(im, (mx, my + sh[1] * 1.25), (sh[0] * 0.55, sh[1] * 0.35), (70, 60, 190))
            im[fx.stache > 0] = fx.clean[fx.stache > 0]
        elif t > 32:                                # pleased with himself
            line(im, [(mx - 17, my + 1), (mx - 6, my + 7), (mx + 6, my + 7), (mx + 17, my + 1)], INK, 4)
        else:
            line(im, [(mx - 15, my + 5), (mx - 5, my + 1), (mx + 6, my + 1), (mx + 15, my + 4)], INK, 4)
    elif sh and sh[1]:
        ell(im, (mx, my), sh, INK)
        if sh[1] > 9:
            ell(im, (mx, my + sh[1] * 0.5), (sh[0] * 0.55, sh[1] * 0.35), (70, 60, 190))
    else:
        line(im, [(mx - 13, my + 5), (mx - 5, my), (mx + 5, my), (mx + 13, my + 5)], INK, 5)


def head(im, k, t):
    c = fx.FACE[k]['c']
    x0, y0, x1, y1 = c[0] - 230, c[1] - 230, c[0] + 230, c[1] + 230
    x0, y0 = max(0, x0), max(0, y0)
    layer = fx.clean.copy()
    face(layer, k, t)
    talk = 1.0 if mouth(k, t) else 0.0
    if k == 'H':
        ang = 0.6 * math.sin(t * 1.7) - 3.0 * ramp(t, 24.0, 24.3) * (1 - ramp(t, 26.3, 26.5))
        if 29.32 < t < 29.75:
            ang += 3.5 * math.sin((t - 29.32) * 33)
        dy = 1.5 * math.sin(t * 2.1) + 3 * talk * math.sin(t * 17) + 5 * ramp(t, 26.5, 26.65) * (1 - ramp(t, 26.8, 27.0))
    else:
        ang = 0.7 * math.sin(t * 1.5 + 1) + 3.2 * ramp(t, 27.85, 28.1) * (1 - ramp(t, 28.95, 29.3)) - 2.5 * ramp(t, 24.7, 25.0) * (1 - ramp(t, 26.1, 26.4))
        dy = 1.5 * math.sin(t * 2.3 + 2) + 3 * talk * math.sin(t * 16)
    M = cv2.getRotationMatrix2D((c[0], c[1] + 140), ang, 1)
    M[1, 2] += dy
    M2 = M.copy()
    M2[0, 2] -= x0
    M2[1, 2] -= y0
    size = (x1 - x0, y1 - y0)
    a = cv2.warpAffine(fx.heads[k], M2, size, flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    L = cv2.warpAffine(layer, M2, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    s = (slice(y0, y1), slice(x0, x1))
    a = a[:im[s].shape[0], :im[s].shape[1]]
    L = L[:a.shape[0], :a.shape[1]]
    im[s] = np.uint8(im[s] * (1 - a) + L * a)


# ---------------------------------------------------------------- inside the shed
RX = (slice(50, 915), slice(740, 1330))
GL = (slice(100, 900), slice(0, 720))


def shed(t):
    im = fx.bg.copy()
    head(im, 'H', t)
    head(im, 'B', t)
    rain = np.zeros((SH, SW), np.uint8)
    for x, y, l, v in fx.drops:
        yb = (y + v * t) % 1000
        xb = x - 0.22 * yb + 60
        line(rain, [(xb, yb), (xb - 0.22 * l, yb + l)], 255, 2)
    r = (rain[RX][..., None] / 255.0) * fx.nightm[RX] * 0.75
    im[RX] = np.uint8(im[RX] * (1 - r) + np.array((225, 185, 150)) * r)
    fl = 0.10 * math.sin(t * 9) + 0.07 * math.sin(t * 23 + 1)
    im[GL] = np.uint8(np.clip(im[GL] * (1 + fx.glow[GL] * fl), 0, 255))
    return im


def cam(im, cx, cy, z):
    w = SW / z
    h = w * 9 / 16
    x0, y0 = min(max(0, cx - w / 2), SW - w), min(max(0, cy - h / 2), SH - h)
    M = np.float32([[W / w, 0, -x0 * W / w], [0, H / h, -y0 * H / h]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def dim(im, x0, x1, y, col, u):
    """A dimension arrow growing from its middle."""
    if u <= 0:
        return
    m, h = (x0 + x1) / 2, (x1 - x0) / 2 * u
    for c, th in ((INK, 17), (col, 8)):
        line(im, [(m - h, y), (m + h, y)], c, th)
        for s in (-1, 1):
            e = m + s * h
            line(im, [(e - s * 24, y - 19), (e, y), (e - s * 24, y + 19)], c, th)
            line(im, [(e + s * 4, y - 34), (e + s * 4, y + 34)], c, th)


# ---------------------------------------------------------------- outside: night, wall, car
def smooth_noise(seed, n, w):
    r = np.random.default_rng(seed).uniform(0, 1, n)
    return np.interp(np.linspace(0, n - 1, w), np.arange(n), r)


yy = np.linspace(0, 1, H)[:, None, None]
NIGHT = np.uint8(np.broadcast_to(np.array((66, 34, 22)) * (1 - yy) + np.array((104, 62, 38)) * yy, (H, W, 3))).copy()
HZ = 610
for seed, base, amp, col in ((4, HZ - 60, 120, (58, 40, 27)), (9, HZ - 10, 90, (44, 34, 22))):
    for i in range(46):
        r_ = np.random.default_rng(seed * 100 + i)
        x, rad = r_.uniform(-60, W + 60), r_.uniform(0.35, 1) * amp
        if abs(x - W / 2) < 210 + rad:
            continue
        ell(NIGHT, (x, base), (rad, rad * 1.15), col)
cv2.rectangle(NIGHT, (0, HZ), (W, H), (58, 48, 40), -1)
road = np.array([(W / 2 - 60, HZ), (W / 2 + 60, HZ), (W / 2 + 900, H), (W / 2 - 900, H)], np.int32)
cv2.fillPoly(NIGHT, [road], (74, 66, 60), cv2.LINE_AA)
cv2.polylines(NIGHT, [road], True, (28, 22, 18), 6, cv2.LINE_AA)
for s in (-1, 1):
    line(NIGHT, [(W / 2 + s * 26, HZ), (W / 2 + s * 390, H)], (56, 48, 43), 9)
line(NIGHT, [(0, HZ), (W / 2 - 60, HZ)], (28, 22, 18), 5)
line(NIGHT, [(W / 2 + 60, HZ), (W, HZ)], (28, 22, 18), 5)

rng = np.random.default_rng(11)
FALL = np.c_[rng.uniform(-100, W + 400, 230), rng.uniform(0, H + 100, 230), rng.uniform(40, 95, 230), rng.uniform(1500, 2400, 230)]


def rainfall(im, t, k=0.55):
    m = np.zeros((H, W), np.uint8)
    for x, y, l, v in FALL:
        yb = (y + v * t) % (H + 100) - 60
        xb = x - 0.22 * yb
        line(m, [(xb, yb), (xb - 0.22 * l, yb + l)], 255, 3)
    a = m[..., None].astype(np.float32) / 255 * k
    return np.uint8(im * (1 - a) + np.array((235, 200, 170)) * a)


# brick wall seen from outside
WALL = np.full((H, W, 3), (34, 32, 48), np.uint8)
BH, BW = 90, 232
rng = np.random.default_rng(5)
for r_ in range(-1, H // BH + 2):
    for c_ in range(-1, W // BW + 2):
        x, y = c_ * BW - (r_ % 2) * BW // 2, r_ * BH
        g = rng.uniform(0.88, 1.10)
        cv2.rectangle(WALL, (x + 5, y + 5), (x + BW - 5, y + BH - 5), tuple(float(v * g) for v in (58, 56, 104)), -1)
        cv2.rectangle(WALL, (x + 5, y + 5), (x + BW - 5, y + BH - 5), (22, 20, 30), 3, cv2.LINE_AA)
HC = np.array((960, 540))
a_ = np.linspace(0, 2 * np.pi, 30, endpoint=False)
HOLE = np.c_[np.cos(a_) * 560, np.sin(a_) * 440] * np.random.default_rng(2).uniform(0.84, 1.08, 30)[:, None]
CR = []
for i in range(9):
    r_ = np.random.default_rng(40 + i)
    ang, p = i * 2 * np.pi / 9 + r_.uniform(-.2, .2), np.zeros(2)
    pts = [p.copy()]
    for j in range(7):
        p = p + np.array((math.cos(ang), math.sin(ang))) * r_.uniform(50, 100) + r_.uniform(-32, 32, 2)
        pts.append(p.copy())
    CR.append(np.array(pts))
CHUNK = [dict(p=r.uniform(-1, 1, 2) * (420, 330), v=r.uniform(-1, 1, 2) * (700, 380) + (0, -420), w=r.uniform(-9, 9), s=r.uniform(0.6, 1.7), a=r.uniform(0, 6)) for r in (np.random.default_rng(200 + i) for i in range(34))]
HIT1, HIT2 = 31.62, 32.22


def outside_wall(t):
    im = WALL.copy()
    if t < HIT2:
        n = 0 if t < HIT1 else 5
        for q in CR:
            if n:
                for col, th in (((14, 12, 18), 11),):
                    line(im, q[:n] * 0.8 + HC, col, th)
        im = rainfall(im, t)
        e = max(0, 1 - (t - HIT1) / 0.25) if t > HIT1 else 0
    else:
        u = t - HIT2
        g = min(1, 0.55 + u / 0.12)
        poly = np.int32((HOLE * g + HC) * 16)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, 4)
        z = 1.95 + 0.10 * min(1, u / 2.0)
        ins = cam(shed(t), 420, 405, z)
        a = m[..., None].astype(np.float32) / 255
        for q in CR:
            line(im, q + HC, (14, 12, 18), 9)
        im = np.uint8(im * (1 - a) + ins * a)
        cv2.polylines(im, [poly], True, (90, 92, 150), 34, cv2.LINE_AA, 4)
        cv2.polylines(im, [np.int32((HOLE * g * 1.03 + HC) * 16)], True, INK, 9, cv2.LINE_AA, 4)
        cv2.polylines(im, [np.int32((HOLE * g * 0.965 + HC) * 16)], True, INK, 7, cv2.LINE_AA, 4)
        im = rainfall(im, t, 0.42)
        for c in CHUNK:
            p = HC + c['p'] + c['v'] * u + np.array((0, 1500 * u * u))
            if p[1] > H + 200:
                continue
            ca, sa = math.cos(c['a'] + c['w'] * u), math.sin(c['a'] + c['w'] * u)
            q = np.array([(-50, -26), (46, -30), (54, 20), (6, 32), (-48, 24)]) * c['s'] * (1 + u * 0.8) @ np.array([[ca, sa], [-sa, ca]]) + p
            q = np.int32(q * 16)
            cv2.fillPoly(im, [q], (66, 70, 142), cv2.LINE_AA, 4)
            cv2.polylines(im, [q], True, INK, 6, cv2.LINE_AA, 4)
        for i in range(12):                         # dust puffs
            r_ = np.random.default_rng(300 + i)
            k = max(0, 1 - u / 0.8)
            if k > 0:
                d = r_.uniform(0, 6.28)
                pp = HC + np.array((math.cos(d) * 560, math.sin(d) * 430)) * (0.7 + u * 0.8)
                ell(im, pp, (110 * k * r_.uniform(.6, 1.2),) * 2, (150, 165, 185))
                ell(im, pp, (110 * k * r_.uniform(.6, 1.2),) * 2, INK, 5)
        if u < 0.10:
            im = cv2.addWeighted(im, 0.35, np.full_like(im, 255), 0.65, 0)
        e = max(0, 1 - u / 0.45)
    if e > 0:
        M = np.float32([[1.04, 0, -38 + 22 * e * math.sin(t * 95)], [0, 1.04, -21 + 20 * e * math.sin(t * 121)]])
        im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return im


# the car, cut out of the still
cm = np.full((SH, SW), cv2.GC_BGD, np.uint8)
for (x0, y0, x1, y1) in ((606, 528, 760, 976), (1336, 528, 1498, 976), (752, 578, 1345, 912), (815, 436, 1285, 600), (1022, 345, 1222, 575)):
    cm[y0:y1, x0:x1] = cv2.GC_PR_BGD
cm[575:690, 815:1280] = 1
cm[450:572, 870:1222] = 1
cm[752:778, 740:1370] = 1
wheels = np.zeros((SH, SW), np.uint8)
ell(wheels, (680, 752), (72, 220), 255)
ell(wheels, (1415, 752), (80, 221), 255)
ell(wheels, (791, 745), (38, 162), 255)
ell(wheels, (1303, 745), (36, 162), 255)
hsv = cv2.cvtColor(fx.src, cv2.COLOR_BGR2HSV)
CARM = np.zeros((SH, SW), np.uint8)
CARM[575:716, 815:1280] = 255
cv2.fillPoly(CARM, [np.int32([(864, 452), (880, 443), (1206, 440), (1224, 456), (1224, 526), (1254, 540), (1258, 576), (832, 576), (834, 535), (866, 526)])], 255)
line(CARM, [(1036, 361), (1100, 361), (1140, 364), (1168, 382), (1182, 420), (1190, 480), (1197, 572)], 255, 22)
line(CARM, [(650, 757), (1436, 762)], 255, 26)
line(CARM, [(1000, 803), (1230, 803)], 255, 20)
ell(CARM, (1041, 805), (19, 21), 255)
for a, b in (((858, 690), (858, 815)), ((1231, 690), (1231, 815)), ((855, 810), (812, 860)), ((1235, 810), (1275, 850))):
    line(CARM, [a, b], 255, 24)
CARM |= wheels
CAR = fx.src.copy()
# the wall seen between the spokes becomes the night
wall_ = np.uint8((hsv[..., 0] < 16) & (hsv[..., 1] > 60) & (hsv[..., 2] > 60) & (hsv[..., 2] < 150)) * 255
inner = np.zeros((SH, SW), np.uint8)
ell(inner, (690, 752), (48, 188), 255)
ell(inner, (1405, 752), (56, 188), 255)
ell(inner, (791, 745), (24, 140), 255)
ell(inner, (1303, 745), (24, 140), 255)
dark = cv2.cvtColor(fx.src, cv2.COLOR_BGR2GRAY)
keep = np.uint8(dark < 46) * 255
keep = cv2.dilate(keep, np.ones((3, 3), np.uint8))
hub = np.zeros((SH, SW), np.uint8)
hub[735:785] = 255
CARM[(inner > 0) & (keep == 0) & (hub == 0)] = 0
CX, CY = 1047, 970                                  # where it touches the ground
crop = (slice(140, 985), slice(590, 1510))
CARL = CAR[crop].astype(np.float32)
CARA = cv2.GaussianBlur(CARM[crop], (3, 3), 0).astype(np.float32) / 255
drv = np.zeros((SH, SW), np.uint8)                  # Henry from behind, on the seat
dimg = np.zeros((SH, SW, 3), np.uint8)
for im_, f in ((drv, lambda c: 255), (dimg, lambda c: c)):
    ell(im_, (1010, 480), (92, 120), f(INK))
    ell(im_, (1010, 480), (85, 113), f((225, 240, 250)))
    line(im_, [(975, 380), (960, 560)], f((128, 84, 44)), 18)
    line(im_, [(1045, 380), (1060, 560)], f((128, 84, 44)), 18)
    line(im_, [(1088, 440), (1128, 420), (1110, 372)], f(INK), 9)
    ell(im_, (900, 292), (18, 26), f(INK)); ell(im_, (1120, 292), (18, 26), f(INK))
    ell(im_, (901, 292), (12, 20), f(fx.SK)); ell(im_, (1119, 292), (12, 20), f(fx.SK))
    ell(im_, (1010, 280), (114, 112), f(INK))
    ell(im_, (1010, 280), (107, 105), f(fx.SK))
    ell(im_, (1010, 280), (107, 105), f((32, 66, 104)), -1, 0, 172, 368)
    ell(im_, (1010, 292), (106, 56), f((32, 66, 104)))
    line(im_, [(915, 388), (960, 402), (1010, 406), (1060, 402), (1105, 388)], f((40, 40, 190)), 20)
D = drv[crop].astype(np.float32) / 255
DL = dimg[crop].astype(np.float32)


def drive(t):
    u = (t - 34.85) / 1.9
    im = NIGHT.copy()
    s = 0.66 * (1 - u) ** 1.25 + 0.30
    gy = HZ + (H - 40 - HZ) * ((s - 0.12) / 1.30)
    gx = W / 2 + 16 * math.sin(t * 3.4)
    ov = im.copy()                                  # lamplight ahead of the car
    cv2.ellipse(ov, (int(gx), int(gy - 150 * s)), (int(620 * s), int(300 * s)), 0, 0, 360, (120, 190, 235), -1, cv2.LINE_AA)
    im = cv2.addWeighted(cv2.GaussianBlur(ov, (0, 0), 40), 0.38, im, 0.62, 0)
    ell(im, (gx, gy), (470 * s, 26 * s), (34, 28, 24))
    b = 7 * s * abs(math.sin(t * 15))
    for alpha, col, extra in ((D, DL, 5 * s * math.sin(t * 15 + 1)), (CARA, CARL, 0)):
        M = np.float32([[s, 0, gx - (CX - 590) * s], [0, s, gy - (CY - 140) * s - b + extra]])
        a = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_AREA)[..., None]
        L = cv2.warpAffine(col, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        im = np.uint8(im * (1 - a) + L * a)
    for i in range(5):                              # exhaust puffs
        k = (t * 2.4 + i / 5) % 1
        p = (gx + (250 + 130 * k + 30 * math.sin(i * 5)) * s, gy - (110 + 170 * k) * s)
        r = (16 + 42 * k) * s
        ell(im, p, (r, r), (165, 165, 165))
        ell(im, p, (r, r), INK, max(2, int(5 * s)))
    return rainfall(im, t, 0.5)


# ---------------------------------------------------------------- captions, in screen pixels
F = ImageFont.truetype('C:/Windows/Fonts/segoeprb.ttf', 64)
CAPS = [(16.75, 18.95, 'June 4, 1896', 560, 440, 84, CREAM, None), (17.1, 18.95, '2:00 a.m.', 560, 570, 72, YEL, None),
        (19.6, 21.05, 'Finished!', 960, 150, 110, YEL, None),
        (22.1, 23.55, 'One tiny problem…', 960, 130, 84, CREAM, None),
        (23.72, 26.3, "Henry… it's wider\nthan the door.", 640, 200, 64, CREAM, (985, 300, 1040, 345)),
        (26.54, 27.7, 'Good observation.', 1420, 330, 64, CREAM, (1165, 425, 1110, 455)),
        (27.88, 29.2, 'So we take it apart?', 660, 200, 64, CREAM, (985, 300, 1040, 345)),
        (29.34, 30.0, 'No.', 1330, 330, 84, CREAM, (1200, 420, 1145, 450)),
        (30.05, 31.2, 'Hand me the axe.', 1490, 300, 64, CREAM, (1215, 395, 1160, 425)),
        (32.6, 34.8, 'Straight through his own wall', 960, 985, 70, CREAM, None),
        (35.1, 36.7, 'His first drive. In the rain.', 960, 120, 72, CREAM, None)]


def captions(im, t):
    act = [c for c in CAPS if c[0] <= t < c[1]]
    if not act:
        return im
    pi = Image.fromarray(im[..., ::-1])
    d = ImageDraw.Draw(pi)
    for a, b, txt, x, y, size, col, tick in act:
        u = (t - a) / 0.16
        k = 1 + 0.18 * math.sin(min(1, u) * math.pi) if u < 1 else 1
        f = F.font_variant(size=int(size * max(0.3, min(1, u * 1.6)) * k))
        if tick:
            d.line(tick, fill=(18, 18, 18), width=20)
            d.line(tick, fill=(255, 255, 255), width=10)
        d.multiline_text((x, y), txt, font=f, fill=col[::-1], stroke_width=7, stroke_fill=(18, 18, 18), anchor='mm', align='center', spacing=2)
    return np.array(pi)[..., ::-1].copy()


def frame(t):
    if t < 18.95:                                   # the clock
        im = shed(t)
        a = math.radians(-90 + 6 * (int((t - 15.7) * 2) % 60))
        p = (1724 + 112 * math.cos(a), 180 + 112 * math.sin(a))
        line(im, [(1724, 180), p], (50, 50, 200), 4)
        ell(im, (1724, 180), (9, 9), INK)
        im = cam(im, 1490, 200, 2.72 + 0.16 * (t - 15.7) / 3.2)
    elif t < 21.1:                                  # the car
        im = cam(shed(t), 1047, 660 - 40 * ramp(t, 18.95, 21.1), 1.62 - 0.22 * ramp(t, 18.95, 21.1))
        if 19.6 < t < 20.5:
            k = (t - 19.6) / 0.9
            for i in range(14):
                a = i * 2 * math.pi / 14
                c, sn = math.cos(a), math.sin(a)
                r0, r1 = 1 + 0.35 * k, 1 + 0.35 * k + 0.16 * (1 - k)
                for col, th in ((INK, 18), (YEL, 9)):
                    line(im, [(960 + 620 * c * r0, 590 + 370 * sn * r0), (960 + 620 * c * r1, 590 + 370 * sn * r1)], col, th)
    elif t < 23.6:                                  # too wide
        im = shed(t)
        dim(im, 762, 1322, 335, YEL, ramp(t, 21.45, 21.8))
        dim(im, 612, 1492, 1015, RED, ramp(t, 22.05, 22.4))
        im = cam(im, 1047, 600, 1.12 + 0.05 * ramp(t, 21.1, 23.6))
    elif t < 26.4:
        im = cam(shed(t), 1560, 560, 1.62 + 0.12 * ramp(t, 23.6, 26.4))
    elif t < 27.8:
        im = cam(shed(t), 545, 500, 1.62 + 0.08 * ramp(t, 26.4, 27.8))
    elif t < 29.25:
        im = cam(shed(t), 1590, 540, 1.80 + 0.10 * ramp(t, 27.8, 29.25))
    elif t < 31.2:
        z = 1.62 + 0.36 * ramp(t, 30.45, 30.6)
        s = 7 * (30.85 - t) / 0.3 if 30.55 < t < 30.85 else 0
        im = cam(shed(t), 540 + s * math.sin(t * 95), 500 + s * math.sin(t * 121), z)
    elif t < 34.85:
        im = outside_wall(t)
    else:
        im = drive(t)
    return captions(im, t)


def job(i):
    cv2.setNumThreads(1)
    return frame(T0 + i / FPS)


def sound(out):
    S = 'D:/henry_ford_video/public/audio'
    D_ = T1 - T0
    ev = [('watch_tick', 15.8, .6), ('pop', 16.75, .4), ('pop', 17.1, .4), ('whoosh', 18.8, .4), ('pop', 19.6, .5), ('whoosh', 20.95, .4), ('pop', 21.45, .5), ('pop', 22.05, .5), ('bonk', 22.4, .35),
          ('whoosh', 23.45, .35), ('pop', 23.72, .4), ('pop', 26.52, .4), ('whoosh', 27.68, .3), ('pop', 27.88, .4), ('pop', 29.34, .5), ('pop', 30.05, .4), ('whoosh', 30.38, .5), ('whoosh', 31.4, .5),
          ('bonk', HIT1, .8), ('whoosh', 32.0, .5), ('brick_smash', HIT2, .9), ('pop', 32.6, .3), ('whoosh', 34.7, .4), ('pop', 35.1, .3)]
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', str(T0), '-t', str(D_), '-i', 'audio/vo_03.mp3', '-f', 'lavfi', '-t', str(D_), '-i', 'anoisesrc=c=pink:r=48000:a=0.5:s=7',
           '-stream_loop', '-1', '-t', str(D_), '-i', f'{S}/bg_music.mp3', '-f', 'lavfi', '-t', '2.4', '-i', "aevalsrc='0.5*sin(2*PI*62*t)*pow(abs(sin(2*PI*5.5*t)),5)+0.18*sin(2*PI*124*t)*pow(abs(sin(2*PI*5.5*t)),9)':s=48000"]
    for n, _, _ in ev:
        cmd += ['-i', f'{S}/sfx/{n}.wav']
    A = 'aresample=48000,aformat=channel_layouts=stereo'
    fc = (f"[0:a]{A},volume=1.15[v];[1:a]highpass=f=900,lowpass=f=7000,{A},volume='if(gt(t,{31.2 - T0}),0.14,0.045)':eval=frame[r];[2:a]{A},volume=0.2,afade=t=out:st={D_ - 0.6}:d=0.6[m];"
          f'[3:a]{A},volume=0.7,afade=t=out:st=1.2:d=1.2,adelay={int((34.85 - T0) * 1000)}:all=1[e];')
    for i, (_, s, v) in enumerate(ev):
        fc += f'[{i + 4}:a]{A},volume={v},adelay={int((s - T0) * 1000)}:all=1[s{i}];'
    fc += '[v][r][m][e]' + ''.join(f'[s{i}]' for i in range(len(ev))) + f'amix=inputs={4 + len(ev)}:normalize=0,atrim=0:{D_},loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
    subprocess.run(cmd + ['-filter_complex', fc, '-map', '[a]', out], check=True)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        os.makedirs('check/shed', exist_ok=True)
        for a in sys.argv[1:]:
            cv2.imwrite(f'check/shed/f{float(a):05.2f}.jpg', frame(float(a)))
        sys.exit()
    from multiprocessing import Pool
    sound('check/shed.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'check/shed.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/shed_scene.mp4'], stdin=subprocess.PIPE)
    with Pool(8) as pool:
        for im in pool.imap(job, range(round((T1 - T0) * FPS)), chunksize=4):
            p.stdin.write(im.tobytes())
    p.stdin.close()
    print('ffmpeg', p.wait())
