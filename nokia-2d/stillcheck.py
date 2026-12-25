"""In every shot with characters: does anything move outside the heads? And does the speaker's mouth follow the voice?"""
import re, cv2, numpy as np, film, sfx
P, _ = film.load()
for n, S in P.items():
    v = np.abs(sfx.decode(f'audio/vo_{n:02d}.mp3')).max(1)
    for s in S:
        if not s['act']:
            continue
        T = np.arange(s['t'], s['end'], .1)
        F = [film.base(n, s, t)[0] for t in T]
        moved = np.max([np.abs(f.astype(np.int16) - F[0]).max(2) for f in F], 0) > 0
        far = np.ones(moved.shape, bool)
        for name, x, size, feet, flip in s['act']:
            hx, hy, r = film.puppet(name, flip).head_at(x, feet, size)
            yy, xx = np.ogrid[:film.H, :film.W]
            far &= (xx - hx) ** 2 + (yy - hy) ** 2 > (r * 1.45) ** 2
        msg = f"part {n} {s['t']:.1f}s {s['img']}: pixels moving away from the heads {int((moved & far).sum())}, picture untouched {100 * (1 - moved.mean()):.0f}%"
        if any(re.fullmatch(r's\d', c[1]) for c in s['caps']):
            t0 = min(c[0] for c in s['caps'])
            q = np.arange(t0, min(s['end'], 47.2), 1 / 30)
            op = np.array([film.viseme(n, t) not in (None, 'A') for t in q])
            loud = np.array([v[int(t * 48000):int((t + 1 / 30) * 48000)].max() > .06 for t in q])
            msg += f", mouth open while the voice sounds {100 * op[loud].mean():.0f}%, during silence {100 * op[~loud].mean():.0f}%"
        print(msg)
