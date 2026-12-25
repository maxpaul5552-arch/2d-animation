"""Characters drawn on their own layer: the head, mouth and eyes move, the scene behind never does.
python puppet.py  ->  check/head_test.mp4 and a pixel check of the background."""
import json, math, os, subprocess
import cv2
import numpy as np

W, H, FPS = 1920, 1080, 30
INK = (12, 12, 12)
SHAPE = {'A': (1.0, 0), 'B': (.88, .3), 'C': (.82, .6), 'D': (.88, .9), 'E': (.6, .66), 'F': (.36, .42)}
CAST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cast.json')))     # made by cast.py: eyes and mouth as x, y, half width, half height


def ell(im, c, ax, col, th=-1):
    cv2.ellipse(im, (int(c[0] * 16), int(c[1] * 16)), (max(1, int(ax[0] * 16)), max(1, int(ax[1] * 16))), 0, 0, 360, col, th, cv2.LINE_AA, 4)


def over(frame, im, al):
    """Lay a picture on the frame, touching only the box that holds it."""
    x, y, w, h = cv2.boundingRect(al)
    if w:
        q = (slice(y, y + h), slice(x, x + w))
        a = al[q][..., None].astype(np.float32) / 255
        frame[q] = np.uint8(frame[q] * (1 - a) + im[q] * a + .5)


class Puppet:
    def __init__(self, name, flip=False):
        a = cv2.imread(f'chars/{name}.png', -1)
        q = json.loads(json.dumps(CAST[name]))
        if flip:
            a = a[:, ::-1].copy()
            for p in q['eyes'] + [q['mouth']]:
                p[0] = a.shape[1] - 1 - p[0]
        _, lab = cv2.connectedComponents(np.uint8(a[..., 3] > 127))
        self.q = q
        mx, my = int(q['mouth'][0]), int(q['mouth'][1])
        near = cv2.dilate(np.uint8(lab == lab[my + 40, mx]), np.ones((5, 5), np.uint8))
        al = np.where(a[..., 3] > 60, a[..., 3], 0).astype(np.uint8)       # drops the faint glow round the drawing
        self.im, self.ha, self.ba = a[..., :3].copy(), al * near, al * (1 - near)
        self.skin = tuple(int(v) for v in np.median(a[my + 30:my + 50, mx - 30:mx + 30, :3].reshape(-1, 3), 0))
        x, y, w, h = cv2.boundingRect(near)
        self.box, self.chin = (x, y, w, h), (x + w / 2, y + h)
        x, y, w, h = cv2.boundingRect(self.ba)
        self.foot = (x + w / 2, y + h)
        self.seed = sum(map(ord, name)) % 17
        self.small = {}

    def face(self, t, mouth):
        im, q = self.im.copy(), self.q
        if (t + self.seed * .37) % 3.1 < .13 and not q.get('noblink'):
            for x, y, w, h in q['eyes']:
                ell(im, (x, y), (w + 5, h + 6), self.skin)
                cv2.line(im, (int(x - w * 1.2), int(y + 6)), (int(x + w * 1.2), int(y + 6)), INK, 11, cv2.LINE_AA)
        if mouth in SHAPE:
            x, y, w, h = q['mouth']
            ell(im, (x, y), (w * 1.35, max(16, h + 9)), self.skin)
            w = min(52, max(40, w))
            a, b = SHAPE[mouth]
            if b:
                ell(im, (x, y + b * w * .35), (a * w, b * w), INK)
                if b > .55:
                    ell(im, (x, y + b * w * .85), (a * w * .55, b * w * .33), (70, 60, 190))
            else:
                cv2.line(im, (int(x - w), int(y)), (int(x + w), int(y)), INK, 11, cv2.LINE_AA)
        return im

    def head_at(self, x, feet, size):
        """Middle and radius of the head on the screen."""
        s = size / 1536
        bx, by, bw, bh = self.box
        return x + (bx + bw / 2 - self.foot[0]) * s, feet + (by + bh / 2 - self.foot[1]) * s, max(bw, bh) / 2 * s

    def draw(self, frame, x, feet, size, t, mouth=None):
        """Paint on the frame: x of the body's middle, y of the feet, height in pixels. Only the character's own pixels change."""
        s, tt = size / 1536, t + self.seed
        ang = 1.5 * math.sin(tt * 1.7) + (1.2 * math.sin(t * 5.1) if mouth else 0)
        dy = 4 * math.sin(tt * 2.3) + (7 * math.sin(t * 15) if mouth else 0)
        ox, oy = x - self.foot[0] * s, feet - self.foot[1] * s
        n = round(1536 * s)
        fit = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        key = (n, x, feet)
        if key not in self.small:
            M = np.float32([[1, 0, ox], [0, 1, oy]])
            self.small[key] = (fit(self.ha), cv2.warpAffine(fit(self.im), M, (W, H)), cv2.warpAffine(fit(self.ba), M, (W, H)))
        ha, body, ba = self.small[key]
        over(frame, body, ba)
        r = cv2.getRotationMatrix2D((self.chin[0] * s, self.chin[1] * s), ang, 1)
        r[0, 2] += ox
        r[1, 2] += oy + dy * s
        over(frame, cv2.warpAffine(fit(self.face(t, mouth)), r, (W, H)), cv2.warpAffine(ha, r, (W, H)))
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
