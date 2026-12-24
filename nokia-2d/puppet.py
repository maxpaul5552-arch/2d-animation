"""Characters drawn on their own layer: the head, mouth and eyes move, the scene behind never does.
python puppet.py  ->  check/head_test.mp4 and a pixel check of the background."""
import math, os, subprocess
import cv2
import numpy as np

W, H, FPS = 1920, 1080, 30
INK = (12, 12, 12)
SHAPE = {'A': (1.0, 0), 'B': (.88, .3), 'C': (.82, .6), 'D': (.88, .9), 'E': (.6, .66), 'F': (.36, .42)}
# eyes: x, y, half width, half height; mouth: x, y, half width (pixels of the drawing)
CAST = {'boss': dict(eyes=[(753, 425, 24, 46), (961, 421, 24, 46)], mouth=(851, 597, 46))}


def ell(im, c, ax, col, th=-1):
    cv2.ellipse(im, (int(c[0] * 16), int(c[1] * 16)), (max(1, int(ax[0] * 16)), max(1, int(ax[1] * 16))), 0, 0, 360, col, th, cv2.LINE_AA, 4)


class Puppet:
    def __init__(self, name):
        a = cv2.imread(f'chars/{name}.png', -1)
        m = np.uint8(a[..., 3] > 127)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        q = CAST[name]
        self.q = q
        k = lab[int(q['mouth'][1]) + 40, int(q['mouth'][0])]
        near = cv2.dilate(np.uint8(lab == k), np.ones((5, 5), np.uint8))
        al = np.where(a[..., 3] > 60, a[..., 3], 0).astype(np.uint8)       # drops the faint glow round the drawing
        self.head = a[..., :3].copy()
        self.ha = al * near
        self.body, self.ba = a[..., :3].copy(), al * (1 - near)
        self.skin = tuple(int(v) for v in np.median(a[q['mouth'][1] + 30:q['mouth'][1] + 50, q['mouth'][0] - 30:q['mouth'][0] + 30, :3].reshape(-1, 3), 0))
        x, y, w, h = cv2.boundingRect(near)
        self.chin = (x + w / 2, y + h)

    def face(self, t, mouth):
        im, q = self.head.copy(), self.q
        if t % 3.1 < .13:
            for x, y, w, h in q['eyes']:
                ell(im, (x, y), (w + 5, h + 6), self.skin)
                cv2.line(im, (int(x - w * 1.2), int(y + 6)), (int(x + w * 1.2), int(y + 6)), INK, 11, cv2.LINE_AA)
        if mouth in SHAPE:
            x, y, w = q['mouth']
            ell(im, (x, y), (w * 1.35, 16), self.skin)
            a, b = SHAPE[mouth]
            if b:
                ell(im, (x, y + b * w * .35), (a * w, b * w), INK)
                if b > .55:
                    ell(im, (x, y + b * w * .85), (a * w * .55, b * w * .33), (70, 60, 190))
            else:
                cv2.line(im, (int(x - w), y), (int(x + w), y), INK, 11, cv2.LINE_AA)
        return im

    def draw(self, frame, x, feet, size, t, mouth=None):
        """Paint on the frame: x of the body's middle, y of the feet, height in pixels. Only the character's own pixels change."""
        s = size / 1536
        ang = 1.5 * math.sin(t * 1.7) + (1.2 * math.sin(t * 5.1) if mouth else 0)
        dy = 4 * math.sin(t * 2.3) + (7 * math.sin(t * 15) if mouth else 0)
        ox, oy = x - 771 * s, feet - 1519 * s
        flat = np.float32([[s, 0, ox], [0, s, oy]])
        r = cv2.getRotationMatrix2D(self.chin, ang, s)
        r[0, 2] += ox + self.chin[0] * (s - 1)
        r[1, 2] += oy + self.chin[1] * (s - 1) + dy * s
        for im, al, M in ((self.body, self.ba, flat), (self.face(t, mouth), self.ha, r)):
            c = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA)
            a = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_AREA)[..., None] / 255.0
            np.copyto(frame, np.uint8(frame * (1 - a) + c * a))
        return frame


def test():
    bg = cv2.resize(cv2.imread('../henry-ford-3d/scenes/q13c_empty.jpg'), (W, H))
    cues = [l.split() for l in open('../henry-ford-3d/audio/cues_14.tsv') if l.strip()]
    p, T0, D = Puppet('boss'), 60.4, 4.0
    out = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-ss', str(T0), '-t', str(D), '-i', '../henry-ford-3d/audio/vo_14.mp3',
                            '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'check/head_test.mp4'], stdin=subprocess.PIPE)
    moved, shots = np.zeros((H, W), np.uint8), []
    for i in range(int(D * FPS)):
        t = i / FPS
        v = [b for a, b in cues if float(a) - .03 <= T0 + t]
        f = p.draw(bg.copy(), 560, 1040, 1010, t, v[-1] if v and v[-1] != 'X' else None)
        moved = np.maximum(moved, np.abs(f.astype(int) - bg).max(2).astype(np.uint8))
        if i % 15 == 5:
            shots.append(cv2.resize(f, (480, 270)))
        out.stdin.write(f.tobytes())
    out.stdin.close()
    out.wait()
    ys, xs = np.where(moved > 0)
    print('pixels that ever change: x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), '| share of the picture untouched', round(float((moved == 0).mean()), 3))
    cv2.imwrite('check/head_test.jpg', np.vstack([np.hstack(shots[:4]), np.hstack(shots[4:8])]))


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    test()
