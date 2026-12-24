"""Builds the YouTube thumbnail (1280x720) from the film's own pictures."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
bg = cv2.imread('scenes/p7f_obey.jpg')
x, y, w = 985, 440, 1063
bg = cv2.resize(bg[y:y + w * 9 // 16, x:x + w], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]
bg *= (np.clip(.35 + yy / H * .95, 0, 1.15) * np.clip(.45 + xx / W, 0, 1.1))[..., None]
src = cv2.imread('scenes/sc01_hook.jpg')[60:860, 130:620]
m = np.zeros((src.shape[0] + 2, src.shape[1] + 2), np.uint8)
s = cv2.GaussianBlur(src, (3, 3), 0)
for p in [(2, 2), (src.shape[1] - 3, 2), (2, src.shape[0] - 3), (src.shape[1] - 3, src.shape[0] - 3)]:
    cv2.floodFill(s.copy(), m, p, 0, (9,) * 3, (9,) * 3, cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 4)
fg = 255 - m[1:-1, 1:-1]
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
fg = np.uint8(np.isin(lab, [i for i in range(1, n) if st[i, 4] > 1500]) * 255)
z = 1.36
src = cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
fg = cv2.GaussianBlur(cv2.resize(fg, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), (5, 5), 0)
halo = cv2.GaussianBlur(cv2.dilate(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))), (3, 3), 0)
ox, oy = -40, 0
def over(im, layer, a):
    h, w = a.shape
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    k = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None] / 255.
    l = layer if layer.ndim == 1 else layer[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k) + l * k
over(bg, np.float32([225, 240, 250]), halo)
over(bg, src.astype(np.float32), fg)
im = Image.fromarray(cv2.cvtColor(np.uint8(np.clip(bg, 0, 255)), cv2.COLOR_BGR2RGB))
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 235)
d = ImageDraw.Draw(im)
g = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 82)
d.rounded_rectangle((578, 20, 1266, 136), 14, fill=(196, 30, 36), outline=(12, 12, 14), width=8)
d.text((922, 78), 'HENRY FORD STORY', font=g, fill='white', stroke_width=3, stroke_fill=(12, 12, 14), anchor='mm')
d.text((924, 252), 'OBEY', font=f, fill=(255, 205, 40), stroke_width=16, stroke_fill=(12, 12, 14), anchor='mm')
im.save('publish/henry-ford-thumbnail.jpg', quality=93)
big = Image.new('RGB', (1280, 940), 'white'); big.paste(im, (0, 0)); big.paste(im.resize((320, 180)), (20, 740)); big.paste(im.resize((168, 94)), (380, 740)); big.save('check/thumb.png')
