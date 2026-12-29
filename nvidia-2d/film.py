"""Nvidia film from shots.txt.  python film.py check | sheet | render | sound | join     (END = seconds of part 2 used by the test)"""
import functools, itertools, json, math, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, '..', 'henry-ford-3d'))      # last: that folder has a film.py too
import cv2
import numpy as np
import engine as e
from engine import W, H, SW, SH, FPS, YEL, CREAM, RED, INK
os.chdir(HERE)
from puppet import Puppet, over
import cards
cards.install()
import textpack
textpack.use(e)                             # drawn captions instead of the Windows font, when the font is missing
VO = dict(enumerate((52.349388, 62.249796, 85.968980, 95.268571, 49.371429, 88.372245, 63.216327, 49.162449, 81.266939, 63.477551, 88.293878, 88.032653, 93.413878, 142.602449, 44.486531, 57.808980), 1))
DUR = {**VO, 16: VO[16] + 2.5}          # the last picture holds a little, then fades
nrm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
SPECIAL = tuple(cards.KINDS)
rows = lambda p: [l.split() for l in open(p) if l.strip() and l[0] != '#'] if os.path.exists(p) else []
HEADS = {r[0]: [tuple(map(float, x.split(','))) for x in r[1:]] for r in rows('heads.txt')}          # drawn heads: x, y, half width
MOUTHS = {r[0]: tuple(map(float, r[1:])) for r in rows('mouths.txt')}
FACES = json.load(open('scenes/faces.json')) if os.path.exists('scenes/faces.json') else {}
KEEPOFF = {n: [((e.mid(q)[0]) / SW, (e.mid(q)[1]) / SH, 1.3 * q['d'] / SW) for q in v] for n, v in FACES.items()}      # where captions and banknotes may not go: every face
KEEPOFF.update({r[0]: [tuple(map(float, x.split(','))) for x in r[1:]] for r in rows('keepoff.txt')})
KEEPOFF.update(HEADS)
_pic, _pup = {}, {}


def picture(n):
    if n not in _pic:
        _pic[n] = cv2.resize(cv2.imread(f'scenes/{n}.jpg'), (SW, SH))
    return _pic[n]


def mouth(im, key, sh):
    """The drawn mouth is painted over with the skin around it, then drawn in the shape of the sound."""
    x, y, a, b = MOUTHS[key]
    r = HEADS[key[:-1]][0 if key[-1] == 'L' else -1][2]
    ring = np.array([im[int(y + (b + 5) * math.sin(q)), int(x + (a + 5) * math.cos(q))] for q in np.linspace(0, 6.28, 40)])
    g = ring.sum(1)
    e.wipe(im, (x, y), (a, b), np.median(ring[g >= np.percentile(g, 40)], 0))
    s = r * SW / 95
    w, h = e.SHAPE.get(sh, (17, 0))
    if h:
        e.ell(im, (x, y + h * s * .2), (w * s, h * s), INK)
        if h > 9:
            e.ell(im, (x, y + h * s * .7), (w * s * .55, h * s * .35), (70, 60, 190))
    else:
        e.line(im, [(x - 14 * s, y + 2 * s), (x, y), (x + 14 * s, y + 2 * s)], INK, 4 * s)


def alive(name, t, talk=None, sh=None):
    """The drawing at time t: eyes blink and the speaker's mouth follows the voice. The head stays put: a head painted on its scene cannot move without bending the wall behind it."""
    im = picture(name)
    if name not in HEADS:
        return im
    im = im.copy()
    if talk:
        mouth(im, talk, sh)
    for k, q in enumerate(FACES.get(name, [])):
        c = e.mid(q)
        hd = [i for i, (x, y, r) in enumerate(HEADS[name]) if math.hypot(c[0] - x * SW, c[1] - y * SH) < r * SW]
        if not hd:
            continue
        seed = (e.hash_(name) + k * 37) % 1000 / 1000
        if (t + seed * 9) % (2.3 + 1.7 * seed) < .13:
            for ex, ey, ew, eh in q['eyes']:
                e.wipe(im, (ex, ey), (ew + 2.5, eh + 2.5), q['skin'])
                e.line(im, [(ex - ew * 1.2, ey + eh * .1), (ex, ey + eh * .3), (ex + ew * 1.2, ey + eh * .1)], INK, max(2, eh * .26))
    return im


def puppet(n, flip):
    return _pup.setdefault((n, flip), Puppet(n, flip)) if (n, flip) in _pup else _pup.setdefault((n, flip), Puppet(n, flip))


@functools.lru_cache(1)
def load():
    P, bad, part, wd, last = {}, [], 0, [], -1
    for ln, l in enumerate(open('shots.txt', encoding='utf8'), 1):
        l = l.strip()
        if not l or l[0] == '#':
            continue
        if l.startswith('=='):
            part, last = int(l[2:]), -1
            P[part], wd = [], [(nrm(a), s) for a, s, _ in json.load(open(f'audio/words_{part:02d}.json', encoding='utf8'))]
            continue
        f = [x.strip() for x in l.split('|')]

        def when(w, after):
            if re.fullmatch(r'0|\d+\.\d+', w):
                return float(w)
            r = [s for a, s in wd if s >= after and a == nrm(w)]
            if not r:
                bad.append(f'line {ln}: "{w}" is not said after {after:.1f}')
            return r[0] if r else after

        t = when(f[0], last + .2)
        if t <= last:
            bad.append(f'line {ln}: starts before the shot above')
        drawn = f[1] in SPECIAL
        a, _, b = ('', '', '') if drawn else f[2].partition('>')
        spec = None
        if drawn:
            q = [x.strip().replace('\\n', '\n') for x in f[2].split(';')]
            spec = (q[0], [[y.strip() for y in x.split('~')] for x in q[1:] if x])
            for x in spec[1]:
                x[0] = str(when(x[0], t - .05))
                if not t - .06 <= float(x[0]):
                    bad.append(f'line {ln}: {x[1]!r} at {x[0]} is before the shot ({t:.2f})')
        act = [(m[1], float(m[2]) * W, float(m[3]), float(m[4]), bool(m[5])) for m in re.finditer(r'(\w+)@([\d.]+)\*(\d+)~(\d+)(<?)', f[3])]
        talk = f[3][5:] if f[3].startswith('talk@') else None
        if talk and talk not in MOUTHS:
            bad.append(f'line {ln}: no mouth {talk}')
        if act and b:
            bad.append(f'line {ln}: the camera moves while characters move')
        if f[1] not in SPECIAL and not os.path.exists(f'scenes/{f[1]}.jpg'):
            bad.append(f'line {ln}: no picture {f[1]}')
        caps = []
        for c in filter(None, (x.strip() for x in f[5].split(' & '))):
            w, _, r = c.partition('::')
            st, _, tx = r.partition(':')
            caps.append((when(w, t - .05), st, tx.replace('\\n', '\n')))
        P[part].append(dict(t=t, img=f[1], a=a or 'w*1', b=b or a or 'w*1', act=act, talk=talk, fx=set(filter(None, (x.strip() for x in f[4].split(',')))), caps=caps, ln=ln, spec=spec))
        last = t
    i = 0
    for n, S in P.items():
        for j, s in enumerate(S):
            s['end'] = S[j + 1]['t'] if j + 1 < len(S) else DUR[n]
            s['whip'] = (0, 1, 0, -1, 0)[i % 5] if not s['act'] and not s['talk'] else 0
            i += 1
            for x in (s['spec'] or ('', []))[1]:
                if float(x[0]) > s['end'] - .25:
                    bad.append(f"line {s['ln']}: {x[1]!r} at {x[0]} is after the shot ({s['end']:.2f})")
            for c in s['caps']:
                if not s['t'] - .06 <= c[0] < s['end'] - .3:
                    bad.append(f"line {s['ln']}: caption {c[2]!r} at {c[0]:.2f} is outside {s['t']:.2f}-{s['end']:.2f}")
    place(P)
    return P, bad


def cam(s, t):
    """Centre and zoom of the camera at time t, and the matching picture corner and scale."""
    a, b = e.view(s['a'], ''), e.view(s['b'], '')
    k = min(1, max(0, (t - s['t']) / (s['end'] - s['t'])))
    k += .5 * (k * k * (3 - 2 * k) - k)
    z = max(1, a[2] * (b[2] / a[2]) ** k)
    v = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, z
    w, h = SW / z, SH / z
    return v, (min(max(0, v[0] - w / 2), SW - w), min(max(0, v[1] - h / 2), SH - h), W / w)


def wraps(tx):
    """A spoken line as written, then in one to four lines of even length: the one that leaves the faces free is used."""
    w = tx.replace('\n', ' ').split()
    out = [tx]
    for n in range(1, min(4, len(w)) + 1):
        out.append(min(('\n'.join(' '.join(w[a:b]) for a, b in zip((0, *c), (*c, len(w)))) for c in itertools.combinations(range(1, len(w)), n - 1)), key=lambda t: max(map(len, t.split('\n')))))
    return out


def place(P):
    """Henry Ford captions: one at a time, on the side of the picture that is free of faces; one white line in three is typed."""
    i = 0
    for S in P.values():
        for s in S:
            i += 1
            s['typed'], s['pos'] = i % 3 == 0, []
            for j, (t0, st, tx) in enumerate(s['caps']):
                if '+' in st and s['pos']:
                    x, y, mw, size, n = s['pos'][-1]
                    m = tx.count('\n') + 1
                    s['pos'].append((x, y + (size * n + 100 * m) * .7, mw, 100, m))
                    continue
                tr = cam(s, min(t0 + 1, s['end']))[1] if s['img'] not in SPECIAL else (0, 0, 1)
                heads = [((x * SW - tr[0]) * tr[2], (y * SH - tr[1]) * tr[2], q * SW * tr[2]) for x, y, q in KEEPOFF.get(s['img'], [])]
                if re.fullmatch(r's\d', st):
                    me = heads.pop(0 if s['talk'][-1] == 'L' else -1)
                    best = None
                    for tx2 in wraps(tx):
                        q = e.speech_layout(tx2, me, heads, 100)
                        w, h = max(e.font(q[2]).getlength(l) for l in tx2.split('\n')) + 30, (tx2.count('\n') + 1) * q[2] * 1.35
                        sc = (1 - q[2] / 100) * 1.5 + .12 * (tx2 != tx) + sum(4 * max(0, min(q[0] + w / 2, x + r) - max(q[0] - w / 2, x - r)) * max(0, min(q[1] + h / 2, y + 1.25 * r) - max(q[1] - h / 2, y - 1.4 * r)) / (w * h) for x, y, r in [me] + heads)
                        if q[1] + h / 2 > H - 8 or q[1] - h / 2 < 0:
                            sc += 2
                        if best is None or sc < best[0]:
                            best = sc, q, tx2
                    s['pos'].append(best[1])
                    s['caps'][j] = (t0, st, best[2])
                    continue
                size = 165 if 'B' in st else 100
                num = re.fullmatch(r'#(\d+)>(\d+)#(.*)', tx)
                txt = num[3].replace('{:,}', f'{int(num[2]):,}').replace('{}', num[2]) if num else tx
                n = txt.count('\n') + 1
                more = s['caps'][j + 1][2].count('\n') + 1 if j + 1 < len(s['caps']) and '+' in s['caps'][j + 1][1] else 0
                best = None
                for q, (cx, top, mw) in enumerate(((960, 1, 1640), (960, 0, 1640), (490, .5, 800), (1430, .5, 800))):
                    z = e.fit(txt, size, mw)
                    h1, h = n * z * 1.35, n * z * 1.35 + more * 135
                    y0 = 36 if top == 1 else H - 36 - h if top == 0 else 400 - h / 2
                    w = max(e.font(z).getlength(l) for l in txt.split('\n')) + 40
                    hit = sum(max(0, min(cx + w / 2, x + 1.1 * r) - max(cx - w / 2, x - 1.1 * r)) * max(0, min(y0 + h, y + 1.3 * r) - max(y0, y - 1.6 * r)) for x, y, r in heads if r > 30) / (w * h)
                    sc = hit * 10 + q * .12 + (1 - z / size) * 1.6
                    if best is None or sc < best[0]:
                        best = sc, (cx, y0 + h1 / 2, mw, z, n)
                s['pos'].append(best[1])


CUES = {n: [(float(a), b) for a, b in (l.split() for l in open(f'audio/cues_{n:02d}.tsv') if l.strip())] if os.path.exists(f'audio/cues_{n:02d}.tsv') else [] for n in DUR}


_loud = {}


def voiced(part, t):
    """Is the narrator making a sound right now? Closes the mouth in the short pauses the mouth cues miss."""
    if part not in _loud:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/vo_{part:02d}.mp3', '-f', 'f32le', '-ac', '1', '-ar', '8000', '-'], capture_output=True).stdout
        v = np.abs(np.frombuffer(r, np.float32))
        _loud[part] = v[:len(v) // 80 * 80].reshape(-1, 80).max(1) > .03          # one value per hundredth of a second
    i = int(t * 100)
    return bool(_loud[part][max(0, i - 3):i + 6].any())


def viseme(part, t):
    if not voiced(part, t):
        return 'A'
    r = [b for a, b in CUES[part] if a - .03 <= t]
    return r[-1] if r and r[-1] != 'X' else None


def stick(im, spr, cx, cy, h, ang=0):
    a, al = spr
    s = h / a.shape[0]
    if s <= .01:
        return
    small = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.resize(al, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    M = cv2.getRotationMatrix2D((small[0].shape[1] / 2, small[0].shape[0] / 2), ang, 1)
    M[:, 2] += (cx - small[0].shape[1] / 2, cy - small[0].shape[0] / 2)
    over(im, cv2.warpAffine(small[0], M, (W, H), borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(small[1], M, (W, H)))


def stamp(im, txt, v):
    k = ('stamp', txt)
    if k not in _pic:
        c, a = e.sprite(txt, 190, RED)
        h, w = a.shape[:2]
        A = np.zeros((h + 90, w + 130), np.uint8)
        C = np.zeros((h + 90, w + 130, 3), np.uint8)
        for g, col in ((26, INK), (14, RED)):
            cv2.rectangle(A, (22, 22), (w + 108, h + 68), 255, g, cv2.LINE_AA)
            cv2.rectangle(C, (22, 22), (w + 108, h + 68), col, g, cv2.LINE_AA)
        m = np.uint8(a[..., 0] * 255)
        A[45:45 + h, 65:65 + w] = np.maximum(A[45:45 + h, 65:65 + w], m)
        C[45:45 + h, 65:65 + w] = np.where(m[..., None] > 0, c, C[45:45 + h, 65:65 + w])
        _pic[k] = (C, A)
    z = 1 + 1.3 * max(0, 1 - v / .13)
    stick(im, _pic[k], 960, 560, min(330, 330 * 1600 / (_pic[k][0].shape[1] * 330 / _pic[k][0].shape[0])) * z, 9)


# ------------------------------------------------------------ one frame
def base(part, s, t):
    """Picture and characters, before captions."""
    u, dur = t - s['t'], s['end'] - s['t']
    if s['img'] in SPECIAL:
        return cards.draw(s['img'], s['spec'], t, s['t'], s['end']), (0, 0, 1)
    (x, y, z), _ = cam(s, t)
    dx = dy = 0
    if 'shake' in s['fx'] and u < .55:
        q = 26 * (1 - u / .55) / z
        dx, dy, z = q * math.sin(u * 71), q * math.cos(u * 57), z * 1.02
    say = [c for c in s['caps'] if c[0] - .05 <= t and re.fullmatch(r's\d', c[1])]
    im, tr = e.camera(alive(s['img'], t, s['talk'] if say else None, viseme(part, t) if say and s['talk'] else None), (x, y, z), dx, dy)
    for i, (n, x, size, feet, flip) in enumerate(s['act']):
        puppet(n, flip).draw(im, x, feet, size, t, viseme(part, t) if say and int(say[-1][1][1]) == i else None)
    return im, tr


def typed(im, tx, x, y, size, col, v, mw, left):
    """The line appears letter by letter: the finished caption, cut after the last typed letter."""
    size = e.fit(tx, size, mw)
    ends = [e.font(size).getlength(tx[:i]) for i in range(len(tx) + 1)]
    n = int(v * max(26, len(tx) / max(.3, .5 * left)))
    c, a = e.sprite(tx, size, col)
    if n >= len(tx):
        return e.put(im, (c, a), x, y)
    if n > 0:
        k = min(a.shape[1], int((a.shape[1] - ends[-1]) / 2 + ends[n]))
        x0 = x - a.shape[1] / 2
        e.put(im, (c[:, :k], a[:, :k]), 0, y, left=x0)
        e.line(im, [(x0 + k + 6, y - size * .42), (x0 + k + 6, y + size * .42)], INK, 13)
        e.line(im, [(x0 + k + 6, y - size * .42), (x0 + k + 6, y + size * .42)], col, 6)


def frame(part, S, t):
    s = next((x for x in reversed(S) if x['t'] <= t + 1e-6), S[0])
    u, dur = t - s['t'], s['end'] - s['t']
    im, tr = base(part, s, t)
    im = e.particles(im, s['fx'], t, u, dur, [((x * SW - tr[0]) * tr[2], (y * SH - tr[1]) * tr[2], r * SW * tr[2]) for x, y, r in KEEPOFF.get(s['img'], [])] if 'bills' in s['fx'] else ())
    if u < .13 and s['whip'] and t > .2:
        q = 1 - u / .13
        im = cv2.blur(np.roll(im, int(260 * q * q) * s['whip'], axis=1), (int(20 + 130 * q), 1))
    live = []
    for c, p in zip(s['caps'], s['pos']):
        if c[0] - .05 <= t:
            live = live + [(c, p)] if '+' in c[1] else [(c, p)]          # a new caption takes the place of the one before
    for (t0, st, tx), p in live:
        v = t - t0 + .05
        if re.fullmatch(r's\d', st):
            e.speech(im, tx, p, v)
            continue
        x, y, mw, size, _ = p
        col = RED if 'r' in st else YEL if 'y' in st else CREAM
        m = re.fullmatch(r'#(\d+)>(\d+)#(.*)', tx)
        if m:
            e.put(im, e.sprite(e.count(int(m[1]), int(m[2]), m[3], v, .9 if m[2] == '200' else .7), size, col), x, y)
        elif st[0] == 'w' and s['typed'] and '\n' not in tx:
            typed(im, tx, x, y, size, col, v, mw, s['end'] - t0)
        else:
            e.pop(im, tx, x, y, size, col, v, mw)
    if part == 16 and t > DUR[16] - .8:
        im = np.uint8(im * max(0, (DUR[16] - t) / .8))
    return im


def spans():
    r, a = [], 0.0
    for n, d in DUR.items():
        r.append((n, a, round(a * FPS), round((a + d) * FPS)))
        a += d
    return r


def seg(job):
    part, t0, a, b, i = job
    P, _ = load()
    out = f'out/seg_{i:03d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '1', '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(np.ascontiguousarray(frame(part, P[part], n / FPS - t0)).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return out


def render(t0_=0, t1_=1e9, workers=6, only=0):
    jobs = []
    for part, t0, a, b in spans():
        for x in range(a, b, 150):
            jobs.append((part, t0, x, min(b, x + 150), len(jobs)))
    with ProcessPoolExecutor(workers) as ex:
        list(ex.map(seg, [j for j in jobs if j[3] / FPS > t0_ and j[2] / FPS < t1_ and only in (0, j[0])]))       # only the pieces that changed
    fs = [f'out/seg_{j[4]:03d}.mp4' for j in jobs]
    open('out/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in fs))
    print(len(fs), 'pieces', spans()[-1][3], 'frames')


def sound():
    import sfx
    P, _ = load()
    SR = sfx.SR
    st = {n: a for n, a, _, _ in spans()}
    N = round(sum(DUR.values()) * SR)
    voice, fx = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
    cache = {}

    def add(n, at, vol, mx=4):
        if n not in cache:
            x = sfx.decode(sfx.find(n))
            x = x[np.nonzero(np.abs(x).max(1) > .02 * np.abs(x).max())[0][0]:]
            cache[n] = x / np.abs(x).max() * .6
        i = max(0, int(at * SR))
        x = cache[n][:int(mx * SR)].copy()
        f = min(len(x) // 3, int(.4 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        x = x[:max(0, N - i)]
        fx[i:i + len(x)] += x * vol

    for n in DUR:
        v = sfx.decode(f'audio/vo_{n:02d}.mp3')[:round(VO[n] * SR)]
        i = round(st[n] * SR)
        v = v[:N - i]
        voice[i:i + len(v)] += v
    ev, bad = sfx.load()
    assert not bad, bad
    k = 0
    for n, t, name_, vol, mx in ev:
        if n in DUR and t < DUR[n]:
            add(name_, st[n] + t - .04, vol, mx)
            k += 1
    for n, S in P.items():
        for s in S:
            if s['whip']:
                add('whoosh', st[n] + s['t'] - .08, .16)
            for x in (s['spec'] or ('', []))[1]:       # the drawn shots make their own small sounds
                n_, vol, mx = dict(DOC=('pen_scratch', .3, 1.1), CARD=('pen_scratch', .25, .9), TAG=('coin_clink', .3, 1.5), CASH=('paper_slap', .3, 1), MAP=('pop', .22, 1), LIST=('ding', .16, 1), FLOW=('pop', .22, 1), CAL=('card_flick', .4, 1),
                                   NEWS=('paper_slap', .45, 1), GROW=('coin_clink', .35, 1.2), BARS=('pop', .2, 1), PIE=('pop', .2, 1), SPLIT=('pop', .22, 1), TIME=('pop', .22, 1), DIAL=('switch_off', .35, 1), PANEL=('pop', .25, 1), POST=('ding', .3, 1), CLOCK=('pop', .2, 1), LINE=('pop', .15, 1))[s['img']]
                if s['img'] == 'DOC' and x[1][0] == '!':
                    n_, vol, mx = 'stamp_thud', .5, 2
                if s['img'] == 'LIST' and x[2] == 'n':
                    n_, vol, mx = 'buzzer', .14, .5
                if x[1] or s['img'] != 'LINE':
                    add(n_, st[n] + float(x[0]) - .02, vol, mx)
            for c in s['caps']:
                if 'k' in c[1]:
                    add('stamp_thud', st[n] + c[0] - .02, .45)
                elif c[1][0] != 's':
                    add('pop', st[n] + c[0] - .03, .18)
    m = sfx.decode('D:/henry_ford_video/public/audio/bg_music.mp3')
    m = np.tile(m, (N // len(m) + 1, 1))[:N] * .16
    m[-2 * SR:] *= np.linspace(1, 0, 2 * SR)[:, None]
    mix = (voice * 1.15 + fx * .8 + m).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', 'out/mix.wav'], input=mix.tobytes(), check=True)
    print('listed effects', k)


def join(out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/list.txt', '-i', 'out/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out)


def one(j):
    part, t, tag = j
    P, _ = load()
    im = cv2.resize(frame(part, P[part], t), (480, 270), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f'{part}:{t:.1f} {tag}', (4, 264), 0, .45, (0, 0, 255), 1, cv2.LINE_AA)
    return im


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'part' or c == 'render' and (len(sys.argv) < 4 or float(sys.argv[3]) - float(sys.argv[2]) > 180):     # tests of up to 3 minutes stay free
        sys.path.append(os.path.join(HERE, '..'))
        import gate
        gate.require(HERE)
    if c == 'check':
        P, bad = load()
        bad += [f'no mouth cues for part {n}' for n in DUR if not CUES[n]]
        n = sum(map(len, P.values()))
        print(n, 'shots, average', round(sum(DUR.values()) / n, 2), 's')
        print('\n'.join(bad) or 'no problems')
    elif c == 'sheet':
        P, _ = load()
        J = [(n, s['end'] - .12 if s['end'] - s['t'] < 1.5 or len(s['caps']) < 2 else x, f"L{s['ln']}") for n, S in P.items() for s in S for x in ([s['end'] - .12] if len(s['caps']) < 2 else [s['caps'][-1][0] - .1 if s['caps'][-1][0] - .1 > s['t'] else s['t'] + .4, s['end'] - .12])]
        with ProcessPoolExecutor(5) as ex:
            T = list(ex.map(one, J, chunksize=6))
        while len(T) % 4:
            T.append(T[0] * 0)
        for i in range(0, len(T), 28):
            cv2.imwrite(f'check/film_{i // 28}.jpg', np.vstack([np.hstack(T[j:j + 4]) for j in range(i, min(len(T), i + 28), 4)]))
        print(len(J), 'stills')
    elif c == 'talk':                       # every spoken line, once
        P, _ = load()
        with ProcessPoolExecutor(5) as ex:
            T = list(ex.map(one, [(n, min(s['end'] - .1, x[0] + .7), f"L{s['ln']}") for n, S in P.items() for s in S if s['talk'] for x in s['caps']]))
        T += [T[0] * 0] * (-len(T) % 6)
        cv2.imwrite('check/talk.jpg', np.vstack([np.hstack(T[i:i + 6]) for i in range(0, len(T), 6)]))
    elif c == 'render':
        render(*map(float, sys.argv[2:4]))
    elif c == 'part':                       # used by the GitHub workflow: one part per machine
        render(workers=os.cpu_count(), only=int(sys.argv[2]))
    elif c == 'sound':
        sound()
    elif c == 'join':
        join(sys.argv[2])
