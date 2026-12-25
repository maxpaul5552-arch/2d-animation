"""In every shot with characters: does anything move outside the heads? And does the speaker's mouth follow the voice?"""
import re, cv2, numpy as np, film, sfx
from concurrent.futures import ProcessPoolExecutor


def part(n):
    S, out = film.load()[0][n], []
    v = np.abs(sfx.decode(f'audio/vo_{n:02d}.mp3')).max(1)
    for s in S:
        if not s['act']:
            continue
        T = np.linspace(s['t'], s['end'] - .02, 12)
        F = [film.base(n, s, t)[0] for t in T]
        moved = np.max([np.abs(f.astype(np.int16) - F[0]).max(2) for f in F], 0) > 0
        far = np.ones(moved.shape, bool)
        for name, x, size, feet, flip in s['act']:
            hx, hy, r = film.puppet(name, flip).head_at(x, feet, size)
            yy, xx = np.ogrid[:film.H, :film.W]
            far &= (xx - hx) ** 2 + (yy - hy) ** 2 > (r * 1.45) ** 2
        away, talk = int((moved & far).sum()), None
        if any(re.fullmatch(r's\d', c[1]) for c in s['caps']):
            q = np.arange(min(c[0] for c in s['caps']), s['end'], 1 / 30)
            op = np.array([film.viseme(n, t) not in (None, 'A') for t in q])
            loud = np.array([v[int(t * 48000):int((t + 1 / 30) * 48000)].max(initial=0) > .06 for t in q])
            talk = (float(op[loud].mean()), float(op[~loud].mean()) if (~loud).any() else 0, float(loud.mean()))
        out.append((n, s['ln'], round(s['t'], 1), away, talk))
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        R = [r for p in ex.map(part, sorted(film.DUR, key=lambda n: -film.DUR[n])) for r in p]
    print(len(R), 'shots with characters; shots where something moves away from the heads:', [r[:4] for r in R if r[3]])
    for n, ln, t, _, k in sorted(R):
        if k:
            print(f'part {n} {t:5.1f}s line {ln}: mouth open while the voice sounds {100 * k[0]:.0f}%, during silence {100 * k[1]:.0f}%, voice present {100 * k[2]:.0f}%')
