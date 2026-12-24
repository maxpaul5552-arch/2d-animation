"""After-Effects-style test on one still: puppet heads, lip-sync, blinks, live rain, lantern flicker, camera moves, pop captions.

python effects_test.py            full clip -> out/effects_test.mp4
python effects_test.py 1.6 5.2    check stills at those seconds
"""
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FPS, DUR, T0, W, H = 30, 6.8, 10.3, 1920, 1080
src = cv2.imread('scenes/sc03_shed_axe.jpg')
SH, SW = src.shape[:2]
INK, BROWN = (12, 12, 12), (24, 52, 92)
ramp = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
AA = dict(lineType=cv2.LINE_AA)


def ell(im, c, ax, col, th=-1, ang=0, a0=0, a1=360):
    s = 16
    cv2.ellipse(im, (int(c[0] * s), int(c[1] * s)), (max(1, int(ax[0] * s)), max(1, int(ax[1] * s))), ang, a0, a1, col, th, cv2.LINE_AA, 4)


def line(im, pts, col, th):
    cv2.polylines(im, [np.int32(np.array(pts) * 16)], False, col, th, cv2.LINE_AA, 4)


# ---- clean plates: the drawn eyes and mouths go, the gaps in the outlines are closed
skin = {}
clean = src.copy()
FACE = {'H': dict(eyes=[(460, 386.6), (532.4, 386.6)], er=(9.4, 18.6), mouth=(487, 462), c=(427, 373)),
        'B': dict(eyes=[(1618, 498), (1686.6, 498)], er=(9, 17), mouth=(1660.5, 562), c=(1705, 482))}
wipe = np.zeros((SH, SW), np.uint8)
for k, f in FACE.items():
    for e in f['eyes']:
        ell(wipe, e, (f['er'][0] + 5, f['er'][1] + 5), 255)
ell(wipe, (1660.5, 563.5), (22, 21), 255)
hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)
stache = np.zeros((SH, SW), np.uint8)
stache[415:462, 430:545] = 255
mb, mg, mr = [src[..., i].astype(int) for i in range(3)]
stache = cv2.bitwise_and(stache, np.uint8((mr < 170) * 255))
stache = cv2.morphologyEx(stache, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
ell(wipe, (487, 463), (22, 11), 255)
wipe[(stache > 0) & (np.arange(SH)[:, None] < 455)] = 0
clean = cv2.inpaint(clean, wipe, 7, cv2.INPAINT_TELEA)
SK = tuple(int(v) for v in np.median(src[472:490, 440:470].reshape(-1, 3), 0))
under = np.zeros((SH, SW), np.uint8)               # flat skin under the moustache, so the mouth starts clean
ell(under, (487, 465), (34, 13), 255)
clean[(under > 0) & (stache == 0)] = SK
# the lower outline of each head, redrawn whole: centre, radii, from angle, to angle
ARC = {'H': ((427, 373), (149, 147), -22, 137), 'B': ((1705.5, 482), (134.5, 137), 8, 200)}
for c_, a_, f0, f1 in ARC.values():
    ell(clean, c_, a_, INK, 7, 0, f0, f1)


# ---- cut the heads out (GrabCut) and rebuild the wall behind them
def cut(rect, sure, extra=None):
    m = np.full((SH, SW), cv2.GC_BGD, np.uint8)
    x0, y0, x1, y1 = rect
    m[y0:y1, x0:x1] = cv2.GC_PR_BGD
    for c, a in sure:
        ell(m, c, (a[0] + 9, a[1] + 9), cv2.GC_PR_FGD)
    for c, a in sure:
        ell(m, c, (a[0] - 6, a[1] - 6), cv2.GC_FGD)
    if extra:
        for r in extra:
            m[r[1]:r[3], r[0]:r[2]] = cv2.GC_BGD
    pad = 60
    s = (slice(max(0, y0 - pad), y1 + pad), slice(max(0, x0 - pad), x1 + pad))
    sub = m[s].copy()
    cv2.grabCut(clean[s], sub, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    out = np.zeros((SH, SW), np.uint8)
    out[s] = np.where((sub == 1) | (sub == 3), 255, 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats(out)
    out = np.uint8(lab == 1 + np.argmax(st[1:, 4])) * 255
    return cv2.morphologyEx(out, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))


heads = {'H': cut((268, 215, 588, 528), [((427, 373), (146, 146))], [(130, 330, 316, 480)]),
         'B': cut((1548, 330, 1864, 626), [((1705, 482), (134, 134)), ((1712, 392), (128, 42))])}
for k_, (c_, a_, _, _) in ARC.items():
    disc = np.zeros((SH, SW), np.uint8)
    ell(disc, c_, (a_[0] + 3.5, a_[1] + 3.5), 255)
    if k_ == 'H':
        disc[330:480, :318] = 0                    # the axe stays in front of the ear
    low = np.zeros_like(disc)
    low[int(c_[1]) - 30:] = 255
    heads[k_] = np.where(low > 0, disc | (heads[k_] & np.uint8(np.arange(SH)[:, None] < c_[1] + 60) * 255), heads[k_] | disc)
bg = clean.copy()
for k, m in heads.items():
    big = cv2.dilate(m, np.ones((9, 9), np.uint8))
    x, y, w, h = cv2.boundingRect(big)
    s = (slice(y - 12, y + h + 12), slice(x - 12, x + w + 12))
    bg[s] = cv2.inpaint(bg[s], big[s], 5, cv2.INPAINT_TELEA)

# ---- rain only where the night shows through the door
b_, g_, r_ = [src[..., i].astype(int) for i in range(3)]
nightm = np.zeros((SH, SW), np.float32)
nightm[60:905, 760:1310] = ((b_ > r_ + 22) & (b_ > g_ + 8))[60:905, 760:1310]
nightm = cv2.GaussianBlur(cv2.morphologyEx(nightm, cv2.MORPH_CLOSE, np.ones((7, 7))), (0, 0), 1)[..., None]
rng = np.random.default_rng(3)
drops = np.c_[rng.uniform(700, 1400, 130), rng.uniform(0, 1000, 130), rng.uniform(28, 62, 130), rng.uniform(1100, 1700, 130)]
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
glow = np.exp(-(((xx - 82) / 300) ** 2 + ((yy - 450) / 260) ** 2))[..., None]

# ---- mouth cues from Rhubarb, given to whoever is speaking
cues = [(float(a), b) for a, b in (l.split() for l in open('audio/dialogue_cues.tsv') if l.strip())]
SPEAK = {'B': (1.0, 2.29), 'H': (4.62, 6.27)}
SHAPE = {'A': (17, 0), 'B': (15, 5), 'C': (14, 10), 'D': (15, 15), 'E': (10, 11), 'F': (6, 7)}


def mouth_of(k, t):
    a, b = SPEAK[k]
    if not a <= t < b:
        return None
    if k == 'H' and 4.98 < t < 5.24:           # the beat between "No" and "Hand me the axe"
        return None
    cur = 'X'
    for c, v in cues:
        if t >= c - 0.03:
            cur = v
    return SHAPE.get(cur)


def face(im, k, t):
    f = FACE[k]
    blink = any(abs(t - q) < 0.06 for q in ((0.5, 2.55, 4.4) if k == 'B' else (0.8, 3.0, 4.45, 6.5)))
    dx = 7 * ramp(t, 3.05, 3.2) * (1 - ramp(t, 4.2, 4.35)) if k == 'H' else -4 * ramp(t, 0.7, 0.9)
    for e in f['eyes']:
        if blink:
            line(im, [(e[0] - 11 + dx, e[1] + 2), (e[0] + dx, e[1] + 5), (e[0] + 11 + dx, e[1] + 2)], INK, 5)
        else:
            ell(im, (e[0] + dx, e[1]), f['er'], INK)
    mx, my = f['mouth']
    sh = mouth_of(k, t)
    if k == 'H':
        if sh and sh[1]:
            ell(im, (mx, my + sh[1] * 0.75), (sh[0], sh[1]), INK)
            if sh[1] > 9:
                ell(im, (mx, my + sh[1] * 1.25), (sh[0] * 0.55, sh[1] * 0.35), (70, 60, 190))
            im[stache > 0] = clean[stache > 0]
        else:
            line(im, [(mx - 15, my + 5), (mx - 5, my + 1), (mx + 6, my + 1), (mx + 15, my + 4)], INK, 4)
    elif sh and sh[1]:
        ell(im, (mx, my), (sh[0], sh[1]), INK)
        if sh[1] > 9:
            ell(im, (mx, my + sh[1] * 0.5), (sh[0] * 0.55, sh[1] * 0.35), (70, 60, 190))
    else:
        line(im, [(mx - 13, my + 5), (mx - 5, my), (mx + 5, my), (mx + 13, my + 5)], INK, 5)


def head(im, k, t):
    """Tilt and nod around the chin, on the rebuilt wall."""
    layer = clean.copy()
    face(layer, k, t)
    talk = 1.0 if mouth_of(k, t) else 0.0
    c = FACE[k]['c']
    if k == 'H':
        ang = 0.5 * math.sin(t * 1.7) - 3.2 * ramp(t, 3.05, 3.3) * (1 - ramp(t, 4.2, 4.5))
        if 4.62 < t < 5.0:
            ang += 3.5 * math.sin((t - 4.62) * 33)          # shakes his head: "No."
        dy = 1.5 * math.sin(t * 2.1) + 3 * talk * math.sin(t * 17)
    else:
        ang = 0.6 * math.sin(t * 1.5 + 1) + 3.0 * ramp(t, 1.0, 1.3) * (1 - ramp(t, 2.5, 2.9))
        dy = 1.5 * math.sin(t * 2.3 + 2) - 5 * ramp(t, 5.3, 5.5) + 3 * talk * math.sin(t * 16)
    M = cv2.getRotationMatrix2D((c[0], c[1] + 140), ang, 1)
    M[1, 2] += dy
    a = cv2.warpAffine(heads[k], M, (SW, SH), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    L = cv2.warpAffine(layer, M, (SW, SH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    x, y, w, h = cv2.boundingRect(np.uint8(a[..., 0] > 0))
    s = (slice(y, y + h), slice(x, x + w))
    im[s] = np.uint8(im[s] * (1 - a[s]) + L[s] * a[s])


# ---- captions: (start, end, text, x, y, tick direction)
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeprb.ttf', 64)
CAPS = [(1.0, 2.75, 'So we take it apart?', 700, 200, (1010, 300, 1060, 345)), (4.62, 5.2, 'No.', 1330, 330, (1235, 420, 1190, 445)),
        (5.24, 6.8, 'Hand me the axe.', 1490, 300, (1200, 390, 1150, 418))]


def captions(im, t):
    for a, b, txt, x, y, tick in CAPS:
        if a <= t < b:
            u = (t - a) / 0.16
            k = 1 + 0.18 * math.sin(min(1, u) * math.pi) if u < 1 else 1
            f = FONT.font_variant(size=int(64 * max(0.3, min(1, u * 1.6)) * k))
            pi = Image.fromarray(im[..., ::-1])
            d = ImageDraw.Draw(pi)
            d.line(tick, fill=(20, 20, 20), width=20)
            d.line(tick, fill=(255, 255, 255), width=10)
            d.text((x, y), txt, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(18, 18, 18), anchor='mm')
            im = np.array(pi)[..., ::-1].copy()
    return im


def frame(t):
    im = bg.copy()
    head(im, 'H', t)
    head(im, 'B', t)
    rain = np.zeros((SH, SW), np.uint8)
    for x, y, l, v in drops:
        yb = (y + v * t) % 1000
        xb = x - 0.22 * yb + 60
        line(rain, [(xb, yb), (xb - 0.22 * l, yb + l)], 255, 2)
    r = (rain[..., None] / 255.0) * nightm * 0.75
    fl = 0.10 * math.sin(t * 9) + 0.07 * math.sin(t * 23 + 1)
    out = im * (1 - r) + np.array((225, 185, 150)) * r
    out = np.clip(out * (1 + glow * fl), 0, 255).astype(np.uint8)
    # camera: wide -> assistant -> Henry -> punch-in on "axe"
    if t < 0.95:
        cx, cy, z = 1024, 576, 1.0 + 0.04 * t
    elif t < 2.85:
        cx, cy, z = 1560, 560, 1.62 + 0.10 * ramp(t, 0.95, 2.85)
    else:
        cx, cy, z = 560 - 30 * ramp(t, 2.85, 5), 500, 1.55 + 0.10 * ramp(t, 2.85, 5.0) + 0.38 * ramp(t, 5.62, 5.76)
        if 5.66 < t < 5.95:
            cx += 7 * math.sin(t * 95) * (5.95 - t) / 0.29
            cy += 6 * math.sin(t * 120) * (5.95 - t) / 0.29
    w = SW / z
    h = w * 9 / 16
    x0, y0 = min(max(0, cx - w / 2), SW - w), min(max(0, cy - h / 2), SH - h)
    M = np.float32([[W / w, 0, -x0 * W / w], [0, H / h, -y0 * H / h]])
    return captions(cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), t)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        os.makedirs('check/fx', exist_ok=True)
        for a in sys.argv[1:]:
            cv2.imwrite(f'check/fx/f{float(a):05.2f}.jpg', frame(float(a)))
        sys.exit()
    os.makedirs('out', exist_ok=True)
    S = 'D:/henry_ford_video/public/audio'
    snd = [('pop', 1000, .5), ('pop', 4620, .5), ('pop', 5240, .5), ('whoosh', 800, .45), ('whoosh', 2720, .45), ('bonk', 5660, .5)]
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-ss', str(T0), '-t', str(DUR), '-i', 'audio/vo_60.5.wav',
           '-f', 'lavfi', '-t', str(DUR), '-i', 'anoisesrc=c=pink:r=48000:a=0.5:s=7', '-ss', '70.8', '-t', str(DUR), '-i', f'{S}/bg_music.mp3']
    for n, _, _ in snd:
        cmd += ['-i', f'{S}/sfx/{n}.wav']
    fc = '[1:a]atrim=0:6.3,afade=t=out:st=6.2:d=0.1,apad=whole_dur=6.8,aresample=48000,aformat=channel_layouts=stereo[v];[2:a]highpass=f=900,lowpass=f=7000,volume=0.06,aformat=channel_layouts=stereo[r];[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.25[m];'
    for i, (_, ms, vol) in enumerate(snd):
        fc += f'[{i + 4}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}:all=1[s{i}];'
    fc += '[v][r][m]' + ''.join(f'[s{i}]' for i in range(len(snd))) + f'amix=inputs={3 + len(snd)}:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
    cmd += ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'out/effects_test.mp4']
    from concurrent.futures import ThreadPoolExecutor
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with ThreadPoolExecutor(6) as ex:
        n = int(DUR * FPS)
        for i in range(0, n, 24):
            for im in ex.map(lambda j: frame(j / FPS), range(i, min(n, i + 24))):
                p.stdin.write(im.tobytes())
    p.stdin.close()
    print('ffmpeg', p.wait())
