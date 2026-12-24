"""python sheet.py check/axe out.jpg  - contact sheet of the check stills"""
import glob
import sys

from PIL import Image
F = sorted(glob.glob(sys.argv[1] + '/f[0-9]*.jpg'))
S = Image.new('RGB', (1920, 360 * ((len(F) + 2) // 3)))
for i, f in enumerate(F):
    S.paste(Image.open(f).resize((640, 360)), (i % 3 * 640, i // 3 * 360))
S.save(sys.argv[2], quality=88)
