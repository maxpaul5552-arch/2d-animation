"""Captions as pictures. The caption font belongs to Windows and is not on GitHub's machines, so the PC draws every caption once.
python textpack.py [parts]  ->  textpack.npz (drawn captions and text widths; no font inside)"""
import io, json, os, sys
import cv2
import numpy as np
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textpack.npz')


def use(e):
    if os.path.exists(e.FONT) and not os.environ.get('TEXTPACK'):
        return
    z = np.load(io.BytesIO(open(FILE, 'rb').read()))       # from memory: on Linux the render workers would share one open file
    names, wide, cache = json.loads(str(z['names'])), json.loads(str(z['wide'])), {}

    class Font:
        def __init__(self, s):
            self.s = s

        def getlength(self, t):
            return wide[f'{self.s}|{t}']

    def sprite(txt, size, col):
        k = (txt, size, col)
        if k not in cache:
            if len(cache) > 160:
                cache.clear()
            i, s0 = names[f'{col[0]},{col[1]},{col[2]}|{txt}']
            a = cv2.imdecode(z[f'p{i}'], -1).astype(np.float32)
            if s0 != size:
                q = size / s0
                a[..., :3] *= a[..., 3:] / 255
                a = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
                a = np.clip(a, 0, 255)
                a[..., :3] = np.clip(a[..., :3] * 255 / np.maximum(a[..., 3:], 1), 0, 255)
            cache[k] = (a[..., :3], a[..., 3:] / 255)
        return cache[k]

    e.font, e.sprite = Font, sprite


def record(part):
    import film
    e = film.e
    wide, big, real, font = {}, {}, e.sprite, e.font

    class Font:
        def __init__(self, s):
            self.s = s

        def getlength(self, t):
            r = wide[f'{self.s}|{t}'] = font(self.s).getlength(t)
            return r

    def sprite(txt, size, col):
        k = f'{col[0]},{col[1]},{col[2]}|{txt}'
        if size > big.get(k, (0,))[0]:
            f0, e.font = e.font, font
            c, a = real(txt, size, col)
            e.font = f0
            big[k] = (size, cv2.imencode('.png', np.dstack([c, a * 255]).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])[1])
        return real_cached(txt, size, col)

    def real_cached(txt, size, col):
        f0, e.font = e.font, font
        r = real(txt, size, col)
        e.font = f0
        return r

    e.font, e.sprite = Font, sprite
    P = film.load()[0]                              # after the swap: placing the captions measures them too
    blank = np.zeros((film.H, film.W, 3), np.uint8)
    base = film.base
    film.base = lambda p, s, t: base(p, s, t) if s['img'] in film.SPECIAL else (blank.copy(), (0, 0, 1))
    e.particles = lambda im, *a: im
    _, t0, f0, f1 = film.spans()[part - 1]           # the film's own frame times, so a running counter shows the same numbers
    for s in P[part]:
        a, b = [min(f1, max(f0, int(np.ceil((t0 + x) * 30)))) for x in (s['t'], s['end'])]
        fr = range(a, b)
        if s['img'] not in film.SPECIAL and not any(c[2][0] == '#' for c in s['caps']):
            fr = sorted({n for c in s['caps'] for n in range(round((t0 + c[0]) * 30) - 3, round((t0 + c[0]) * 30) + 9) if a <= n < b} | {b - 1})
        for n in fr:
            film.frame(part, P[part], n / 30 - t0)
    return wide, big


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    wide, big, parts = {}, {}, range(1, 17)
    if sys.argv[1:]:                                 # redo some parts, keep the rest
        z, parts = np.load(FILE), [int(a) for a in sys.argv[1:]]
        wide, big = json.loads(str(z['wide'])), {k: (s, z[f'p{i}']) for k, (i, s) in json.loads(str(z['names'])).items()}
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:
        for w, b in ex.map(record, parts):
            wide.update(w)
            for k, v in b.items():
                if v[0] > big.get(k, (0,))[0]:
                    big[k] = v
    names = {k: (i, v[0]) for i, (k, v) in enumerate(big.items())}
    np.savez(FILE, names=json.dumps(names), wide=json.dumps(wide), **{f'p{i}': v[1] for i, v in enumerate(big.values())})
    print(len(big), 'captions', round(os.path.getsize(FILE) / 1e6, 1), 'MB')
