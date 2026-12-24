"""Full-story YouTube thumbnail: four moments of the film around Henry Ford. Also rebuilds the first thumbnail."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import thumbnail as t
W, H, TOP = 1280, 720, 220
PW, PH = 640, (H - TOP) // 2
im = np.zeros((H, W, 3), np.float32)
# picture, left, top, width of the crop (in 640x360 units), panel column, row
for name, x, y, w, c, r in [('p2a_watch', 196, 12, 440, 0, 0), ('p4c_winner', 20, 8, 430, 1, 0),
                            ('sc06_line', 200, 76, 380, 0, 1), ('p8h_buyout', 286, 146, 352, 1, 1)]:
    k = 3.2
    s = cv2.imread(f'scenes/{name}.jpg')[int(y * k):int((y + w * PH / PW) * k), int(x * k):int((x + w) * k)]
    im[TOP + r * PH:TOP + (r + 1) * PH, c * PW:(c + 1) * PW] = cv2.resize(s, (PW, PH), interpolation=cv2.INTER_CUBIC)
im = np.clip(im * 1.12, 0, 255)
cv2.line(im, (0, TOP + PH), (W, TOP + PH), (12, 12, 14), 12)
cv2.line(im, (PW, TOP), (PW, H), (12, 12, 14), 12)
z = .77
src, fg, halo = [cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_AREA) for a in (t.src, t.fg, t.halo)]
xs = np.where(fg[:300].max(0) > 128)[0]
t.ox, t.oy = W // 2 - (xs[0] + xs[-1]) // 2, 208
t.over(im, np.float32([225, 240, 250]), halo)
t.over(im, src.astype(np.float32), fg)
p = Image.fromarray(cv2.cvtColor(np.uint8(np.clip(im, 0, 255)), cv2.COLOR_BGR2RGB))
d = ImageDraw.Draw(p)
d.rectangle((0, 0, W, TOP), fill=(196, 30, 36))
d.rectangle((0, TOP - 6, W, TOP + 6), fill=(12, 12, 14))
F = lambda n: ImageFont.truetype('C:/Windows/Fonts/impact.ttf', n)
d.text((W / 2, 50), 'EVERYTHING ABOUT', font=F(84), fill='white', stroke_width=6, stroke_fill=(12, 12, 14), anchor='mm')
d.text((W / 2, 150), 'HENRY FORD STORY', font=F(132), fill=(255, 215, 50), stroke_width=8, stroke_fill=(12, 12, 14), anchor='mm')
p.save('publish/henry-ford-thumbnail-full-story.jpg', quality=93)
b = Image.new('RGB', (1280, 940), 'white'); b.paste(p, (0, 0)); b.paste(p.resize((320, 180)), (20, 740)); b.paste(p.resize((168, 94)), (380, 740)); b.save('check/thumb2.png')
