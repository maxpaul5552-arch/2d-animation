"""Two YouTube thumbnails (1280x720) from the film's own pictures."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, INK = 1280, 720, (12, 12, 14)
im = cv2.imread('scenes/s01_crater.jpg')                      # 2048 x 1152
x0, y0 = 780, 150
c = im[y0:1040, x0:1270].copy()
m = np.full(c.shape[:2], cv2.GC_BGD, np.uint8)
poly = np.int32([(848, 218), (890, 190), (1050, 184), (1170, 188), (1222, 205), (1242, 250), (1212, 960), (1190, 1000), (1000, 992), (835, 975), (822, 930)]) - (x0, y0)
cv2.fillPoly(m, [poly], cv2.GC_PR_FGD)
cv2.fillPoly(m, [np.int32((poly - poly.mean(0)) * .9 + poly.mean(0))], cv2.GC_FGD)
cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
fg = np.uint8(np.isin(m, (1, 3)) * 255)
fg = cv2.morphologyEx(cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((25, 25))), cv2.MORPH_OPEN, np.ones((25, 25)))
# a worried face on the phone's screen
sx, sy = 1020 - x0, 425 - y0
for s in (-1, 1):
    cv2.ellipse(c, (sx + s * 52, sy - 8), (15, 25), 0, 0, 360, INK, -1, cv2.LINE_AA)
    cv2.line(c, (sx + s * 82, sy - 42), (sx + s * 34, sy - 62), INK, 10, cv2.LINE_AA)
cv2.ellipse(c, (sx, sy + 66), (36, 24), 0, 200, 340, INK, 10, cv2.LINE_AA)
F = lambda n: ImageFont.truetype('C:/Windows/Fonts/impact.ttf', n)


def paste(im, z, cx, top, ang=0):
    pad = 60
    a, b = [cv2.copyMakeBorder(q, pad, pad, pad, pad, cv2.BORDER_CONSTANT) for q in (c, fg)]
    h, w = b.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, z)
    M[:, 2] += (cx - w / 2, top + (h / 2 - pad) * z - h / 2)
    a, b = [cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_AREA) for q in (a, b)]
    b = cv2.GaussianBlur(b, (3, 3), 0)
    ink = cv2.GaussianBlur(cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (3, 3), 0)
    halo = cv2.GaussianBlur(cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (3, 3), 0)
    for col, k in ((np.float32([225, 240, 250]), halo), (np.float32(INK), ink), (a.astype(np.float32), b)):
        k = k[..., None] / 255.
        im[:] = im * (1 - k) + col * k


def crop(n, x, y, w, pw, ph):                                    # in 640 x 360 units
    k = 3.2
    return cv2.resize(cv2.imread(f'scenes/{n}.jpg')[int(y * k):int((y + w * ph / pw) * k), int(x * k):int((x + w) * k)], (pw, ph), interpolation=cv2.INTER_AREA)


def save(p, name):
    p.save(f'publish/{name}.jpg', quality=93)
    b = Image.new('RGB', (1280, 940), 'white')
    b.paste(p, (0, 0)); b.paste(p.resize((320, 180), 1), (20, 740)); b.paste(p.resize((168, 94), 1), (380, 740))
    b.save(f'check/{name}.png')


pil = lambda im: Image.fromarray(cv2.cvtColor(np.uint8(np.clip(im, 0, 255)), cv2.COLOR_BGR2RGB))
# 1. same layout as the Henry Ford episode
TOP, PW, PH = 220, 640, 250
im = np.zeros((H, W, 3), np.float32)
for n, x, y, w, i, r in [('s02_shelf', 5, 62, 340, 0, 0), ('s07_glass', 150, 62, 480, 1, 0), ('s05_market', 0, 60, 480, 0, 1), ('s14_oilrig', 215, 32, 420, 1, 1)]:
    im[TOP + r * PH:TOP + (r + 1) * PH, i * PW:(i + 1) * PW] = crop(n, x, y, w, PW, PH)
cv2.line(im, (0, TOP + PH), (W, TOP + PH), INK, 12)
cv2.line(im, (PW, TOP), (PW, H), INK, 12)
paste(im, .66, 640, 236)
p = pil(im); d = ImageDraw.Draw(p)
d.rectangle((0, 0, W, TOP), fill=(196, 30, 36)); d.rectangle((0, TOP - 6, W, TOP + 6), fill=INK)
d.text((W / 2, 50), 'EVERYTHING ABOUT', font=F(84), fill='white', stroke_width=6, stroke_fill=INK, anchor='mm')
d.text((W / 2, 150), 'NOKIA STORY', font=F(136), fill=(255, 215, 50), stroke_width=8, stroke_fill=INK, anchor='mm')
save(p, 'nokia-thumbnail-full-story')
# 2. one strong picture
im = crop('s14_oilrig', 190, 24, 450, W, H).astype(np.float32)
paste(im, .8, 265, 40, 7)
p = pil(im); d = ImageDraw.Draw(p)
d.text((858, 560), 'THEY KNEW', font=F(172), fill=(255, 215, 50), stroke_width=14, stroke_fill=INK, anchor='mm')
save(p, 'nokia-thumbnail-they-knew')
