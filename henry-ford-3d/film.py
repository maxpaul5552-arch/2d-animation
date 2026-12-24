"""Builds the whole Henry Ford film from shots.txt.  python film.py check | sheet 3 5 | render | sound"""
import glob, json, math, os, re, subprocess, sys
import cv2
import numpy as np
import engine as e
from engine import W, H, SW, SH, FPS, YEL, CREAM, RED, INK, FACES

DUR = [24.84, 46.45, 57.16, 70.84, 72.59, 92.92, 96.84, 115.49, 76.12, 76.04, 80.04, 54.60, 61.65, 64.37]
TAIL = 2.5
GREEN = (96, 170, 90)
nrm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def durations():
    d = []
    for i in range(1, 15):
        d.append(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/vo_{i:02d}.mp3'], capture_output=True, text=True).stdout))
    return d


def parse():
    P, bad, wd, last = {}, [], None, 0
    for ln, l in enumerate(open('shots.txt', encoding='utf8'), 1):
        l = l.rstrip('\n')
        if not l.strip() or l[0] == '#':
            continue
        if l.startswith('=='):
            n = int(l[2:])
            wd = [(nrm(a), s) for a, s, _ in json.load(open(f'audio/words_{n:02d}.json', encoding='utf8'))]
            P[n], last, img = [], -1, None
            continue
        f = [x.strip() for x in l.split('|')]
        f += [''] * (6 - len(f))

        def find(w, after):
            for a, s in wd:
                if s >= after and a == nrm(w):
                    return s
            try:
                return float(w)
            except ValueError:
                bad.append(f'line {ln}: "{w}" not said after {after:.1f}')
                return after

        t = find(f[0], last + .3) if not re.fullmatch(r'[\d.]+', f[0]) or f[0] in ('12', '10', '1812') else float(f[0])
        if t <= last:
            bad.append(f'line {ln}: {t} not after {last}')
        img = f[1] if f[1] != '.' else img
        va, _, vb = (f[2] or 'w*1>w*1').partition('>')
        caps = []
        for c in filter(None, (x.strip() for x in f[5].split(' & ')) if '::' in f[5] else []):
            if '::' not in c:       # an ampersand inside a caption
                caps[-1][2] += ' & ' + c
                continue
            w, _, r = c.partition('::')
            st, _, tx = r.partition(':')
            caps.append([float(w) if re.fullmatch(r'[\d.]+', w) and w not in ('1875', '12', '15', '16', '1901', '1903', '1911', '1908', '1913', '1914', '1916', '1919', '1921', '1930', '1943', '1945', '1812', '83', '26') else find(w, t - .05), st, tx.replace(' / ', '\n')])
        for c in caps:
            for ch in c[2]:
                pass
        P[n].append(dict(t=t, img=img, a=va.strip(), b=(vb or va).strip(), fx=set(x.strip() for x in f[3].split(',') if x.strip()), sfx=[x.strip() for x in f[4].split(',') if x.strip()], caps=caps, ln=ln))
        last = t
    for n, S in P.items():
        for i, s in enumerate(S):
            s['end'] = S[i + 1]['t'] if i + 1 < len(S) else DUR[n - 1] + (TAIL if n == 14 else 0)
            for j, c in enumerate(s['caps']):
                if not s['t'] - .06 <= c[0] < s['end'] - .25:
                    bad.append(f"line {s['ln']}: caption '{c[2][:25]}' at {c[0]:.1f} outside {s['t']:.1f}-{s['end']:.1f}")
            if s['img'] not in ('SHED', 'PANEL', 'USA', 'SA', 'EARTH') and not s['img'].startswith('BARS') and not os.path.exists(f"scenes/{s['img']}.jpg"):
                bad.append(f"line {s['ln']}: no picture {s['img']}")
            for v in (s['a'], s['b']):
                if v[0] == 'f' and int(v[1:v.index('*')]) >= len(FACES[s['img']]):
                    bad.append(f"line {s['ln']}: no face {v} in {s['img']}")
            for c in s['caps']:
                if re.fullmatch(r's\d', c[1]) and (s['img'], int(c[1][1])) not in e.MOUTH:
                    bad.append(f"line {s['ln']}: no mouth for {c[1]}")
            for x in s['sfx']:
                if not sound_file(x.split('*')[0]) and not x.endswith('*.0'):
                    bad.append(f"line {s['ln']}: no sound {x}")
    return P, bad


def sound_file(n):
    for g in (f'D:/henry_ford_video/public/audio/sfx/{n}.wav', f'../what-if-studio/sfx/{n}.mp3', f'../what-if-studio/library/sfx/{n}-*.mp3'):
        r = glob.glob(g)
        if r:
            return r[0]


def look(v, img):
    m = re.fullmatch(r'(.*)\*([cm])([\d.]*)', v)
    if m:
        h = FACES[img][int(m[1][1:])]['h']
        z = min(4.2, max(1.12, (33 if m[2] == 'c' else 20) / h)) * float(m[3] or 1)
        v = f'{m[1]}*{z}'
    return e.view(v, img) if v[0] in 'wf' or img in FACES else e.view(v, img)


def place(s, c, tr):
    """Pick the free spot for a caption: top, bottom, left or right, away from the faces."""
    if 'pos' in c[3:4]:
        return c[4]
    x0, y0, k = tr
    size = 168 if 'B' in c[1] else 100
    boxes = []
    if s['img'] in FACES:
        for q in FACES[s['img']]:
            if q['h'] * k * 16 < 70:
                continue
            x, y = e.mid(q)
            boxes.append(((x - 7 * q['h'] - x0) * k, (y - 8.5 * q['h'] - y0) * k, (x + 7 * q['h'] - x0) * k, (y + 7 * q['h'] - y0) * k))
    best = None
    txt = c[2].split('#')[-1].replace('{:,.2f}', '28,000.00').replace('{:,}', '15,000,000' if '15000000' in c[2] else '28,000').replace('{}', '100')
    n = txt.count('\n') + 1
    for i, (cx, cy, mw) in [z for z in enumerate(((960, 60 + size * .62 * n, 1640), (960, 1030 - size * .62 * n, 1640), (480, 420, 800), (1440, 420, 800))) if not ('v' in c[1] and z[0] != 1 or '^' in c[1] and z[0] != 0)]:
        sz = e.fit(txt, size, mw)
        w = max(e.font(sz).getlength(l) for l in txt.split('\n')) + 40
        h = n * sz * 1.35
        hit = sum(max(0, min(cx + w / 2, b[2]) - max(cx - w / 2, b[0])) * max(0, min(cy + h / 2, b[3]) - max(cy - h / 2, b[1])) for b in boxes) / (w * h)
        sc = hit * 10 + i * .12 + (1 - sz / size) * 1.6
        if best is None or sc < best[0]:
            best = (sc, (cx, cy, mw))
    return best[1]


def globe(t):
    im = e.panel()
    c, r = (960, 560), 330
    e.ell(im, c, (r + 9, r + 9), INK)
    e.ell(im, c, (r, r), (150, 105, 60))
    for i in range(6):
        a = (t * .35 + i / 6) % 1 * math.pi
        cv2.ellipse(im, c, (int(abs(math.cos(a)) * r), r), 0, 90 if math.cos(a) > 0 else -90, 270 if math.cos(a) > 0 else 90, (190, 150, 105), 5, cv2.LINE_AA)
    for k in (-.55, 0, .55):
        w = int(r * math.sqrt(1 - k * k))
        cv2.ellipse(im, (960, int(560 + r * k)), (w, int(w * .12)), 0, 0, 180, (190, 150, 105), 5, cv2.LINE_AA)
    car = e.picture('sc01_hook')
    for i in range(9):
        a = i * math.tau / 9 + t * .45
        x, y = 960 + math.cos(a) * 590, 560 + math.sin(a) * 400
        s = cv2.resize(car[230:1010, 640:2010], (270, 154), interpolation=cv2.INTER_AREA)
        X, Y = int(x - 135), int(y - 77)
        a0, b0, a1, b1 = max(0, X), max(0, Y), min(W, X + 270), min(H, Y + 154)
        if a1 > a0 and b1 > b0:
            sub = s[b0 - Y:b1 - Y, a0 - X:a1 - X]
            m = np.uint8(np.abs(sub.astype(int) - car[240, 660].astype(int)).max(2) > 14)[..., None]
            im[b0:b1, a0:a1] = im[b0:b1, a0:a1] * (1 - m) + sub * m
    return im


ROUGE = [(x, y, .8) for x, y in ((.46, .17), (.5, .145), (.537, .14), (.576, .125), (.622, .105), (.676, .09), (.733, .075), (.784, .052))]


def heads(img, tr, skip=None):
    x0, y0, k = tr
    out = []
    for i, q in enumerate(FACES.get(img, [])):
        if i != skip and q['h'] * k > 9:
            x, y = e.mid(q)
            out.append(((x - x0) * k, (y + .5 * q['h'] - y0) * k, 7.6 * q['h'] * k))
    return out


def frame(part, S, t):
    s = next((x for x in reversed(S) if x['t'] <= t + 1e-6), S[0])
    u, dur = t - s['t'], s['end'] - s['t']
    img, fx = s['img'], s['fx']
    if img == 'SHED':
        import shed_scene
        return shed_scene.frame(min(t, 36.55))
    caps = [c for c in s['caps'] if c[0] - .05 <= t]
    say = None
    if caps and re.fullmatch(r's\d', caps[-1][1]):
        say = int(caps[-1][1][1])
    tr, proj = (0, 0, 1), None
    if img == 'PANEL':
        im = e.motes(e.panel(), t)
    elif img == 'EARTH':
        im = globe(t)
    elif img.startswith('BARS'):
        cols = {'r': (70, 80, 205), 'g': GREEN}
        it = []
        for c in s['caps']:
            a, b, r = c[2].split('=')
            it.append((c[0], a, b, float(r), cols[c[1][-1]]))
        im = e.bars(it, t, img[5:], s['t'], dur)
        caps = []
    else:
        if img in ('USA', 'SA'):
            base, proj = e.usa() if img == 'USA' else e.samerica()
            if base.shape[:2] != (SH, SW):
                base = cv2.copyMakeBorder(base, 0, max(0, SH - base.shape[0]), 0, max(0, SW - base.shape[1]), cv2.BORDER_REPLICATE)
        else:
            base = e.alive(img, t, part, say)
        a, b = look(s['a'], img), look(s['b'], img)
        k = u / dur
        k = k + .5 * (k * k * (3 - 2 * k) - k)
        z = a[2] * (b[2] / a[2]) ** k
        dx = dy = 0
        if 'shake' in fx and u < .55:
            q = 26 * (1 - u / .55) / z
            dx, dy = q * math.sin(u * 71), q * math.cos(u * 57)
        if 'bump' in fx:
            dy += 5 * math.sin(t * 19) * abs(math.sin(t * 5))
            z *= 1.015
        im, tr = e.camera(base, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, z), dx, dy)
    if 'smoke' in fx and img == 'p8b_rouge':
        e.smoke(im, ROUGE, t, tr)
    im = e.particles(im, fx, t, u, dur, heads(img, tr) if 'bills' in fx else ())
    if u < .13 and s['whip']:
        q = (1 - u / .13)
        n = int(20 + 130 * q)
        im = np.roll(im, int(260 * q * q) * s['whip'], axis=1)
        im = cv2.blur(im, (n, 1))
    stack = []
    for c in caps:
        if '+' not in c[1]:
            stack = [x for x in stack if x[1] in ('pin', 'route') and c[1] not in ('pin',)] if proj else []
        stack.append(c)
    for c in stack:
        v = max(0, t - c[0] + .05)
        st = c[1].replace('+', '')
        if st == 'route':
            p, q = [tuple(map(float, z.split(','))) for z in c[2].split('>')]
            f = lambda p: tuple(((np.array(proj(*p)) - tr[:2]) * tr[2]).tolist())
            e.route(im, f(p), f(q), v / 1.1)
    for c in stack:
        v = max(0, t - c[0] + .05)
        st = c[1].replace('+', '')
        if st == 'route':
            continue
        if st == 'pin':
            lab, xy = c[2].split('@')
            p = (np.array(proj(*map(float, xy.split(',')))) - tr[:2]) * tr[2]
            e.pin(im, p, v)
            if v > .15:
                e.pop(im, lab, p[0], p[1] + 62, 74, CREAM, v - .15)
            continue
        if re.fullmatch(r's\d', st):
            e.speech(im, c[2], c[4], v)
            continue
        x, y, mw = c[4]
        col = RED if 'r' in st else YEL if 'y' in st else CREAM
        size = 168 if 'B' in st else 100
        m = re.fullmatch(r'#([\d.]+)>([\d.]+)#(.*)', c[2], re.S)
        if m:
            fl = '.' in m[2]
            tx = e.count(float(m[1]) if fl else int(m[1]), float(m[2]) if fl else int(m[2]), m[3], v, 1.3)
            e.put(im, e.sprite(tx, e.fit(tx, size, mw), col), x, y)
        elif st[0] == 'w' and s['typed'] and '\n' not in c[2]:
            e.typed(im, c[2], x, y, size, col, v, mw, s['end'] - c[0])
        else:
            e.pop(im, c[2], x, y, size, col, v, mw)
    if part == 14 and t > DUR[13] + .9:
        k = min(1, (t - DUR[13] - .9) / 1.4)
        im = np.uint8(im * (1 - k))
    return im


def load():
    P, bad = parse()
    i = 0
    for n, S in P.items():
        for s in S:
            i += 1
            s['typed'] = i % 3 == 0
            s['whip'] = (0, 1, 0, 0, -1)[i % 5]
            panels = [c for c in s['caps']]
            for j, c in enumerate(s['caps']):
                c += ['pos', None]
                if s['img'] in ('PANEL', 'EARTH', 'USA', 'SA'):
                    if s['img'] == 'PANEL':
                        c[4] = (960, 330 if j == 0 and len(panels) > 1 and '+' in panels[-1][1] else (640 if '+' in c[1] else 500), 1640)
                    else:
                        c[4] = (960, 130 if j == 0 or s['img'] != 'EARTH' else 560, 1640)
                elif not s['img'].startswith('BARS') and s['img'] != 'SHED':
                    k = min(1, max(0, (min(c[0] + 1.0, s['end']) - s['t']) / (s['end'] - s['t'])))
                    a, b = look(s['a'], s['img']), look(s['b'], s['img'])
                    z = max(1, a[2] * (b[2] / a[2]) ** k)
                    w, h = SW / z, SH / z
                    tr = (min(max(0, a[0] + (b[0] - a[0]) * k - w / 2), SW - w), min(max(0, a[1] + (b[1] - a[1]) * k - h / 2), SH - h), W / w)
                    if re.fullmatch(r's\d', c[1]):
                        me = int(c[1][1])
                        q = FACES[s['img']][me]
                        xl, xr = e.head_span(s['img'], q)
                        x, y = (xl + xr) / 2, e.mid(q)[1]
                        c[4] = e.speech_layout(c[2], ((x - tr[0]) * tr[2], (y + .5 * q['h'] - tr[1]) * tr[2], max(6 * q['h'], (xr - xl) / 2 + .8 * q['h']) * tr[2]), heads(s['img'], tr, me))
                        continue
                    c[4] = place(s, [c[0], c[1], c[2]], tr)
                    if '+' in c[1] and j and s['caps'][j - 1][4]:
                        p = s['caps'][j - 1][4]
                        c[4] = (p[0], p[1] + (165 if p[1] < 540 else -165), p[2])
    return P, bad


def spans():
    st = np.concatenate([[0], np.cumsum(DUR)])
    st[-1] += TAIL
    return [(n + 1, float(st[n]), round(st[n] * FPS), round(st[n + 1] * FPS)) for n in range(14)]


def render(job):
    part, t0, a, b, idx = job
    P, _ = load()
    out = f'out/seg_{idx:03d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-threads', '2',
                          '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out], stdin=subprocess.PIPE)
    for n in range(a, b):
        im = frame(part, P[part], n / FPS - t0)
        p.stdin.write(np.ascontiguousarray(im).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return out


def decode(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2)


def sound(out='out/mix.wav'):
    P, _ = load()
    SR = 48000
    st = [x[1] for x in spans()]
    N = int((sum(DUR) + TAIL) * SR)
    mix = np.zeros((N, 2), np.float32)
    cache = {}

    def add(name, at, vol, maxd=None):
        if vol <= 0:
            return
        if name not in cache:
            x = decode(sound_file(name))
            nz = np.nonzero(np.abs(x).max(1) > .01)[0]
            x = x[nz[0]:] if len(nz) else x
            cache[name] = x / max(.05, np.abs(x).max()) * .6
        x = cache[name]
        if name.startswith('amb_') and maxd:
            n = int(maxd * SR)
            x = np.tile(x, (n // len(x) + 1, 1))[:n]
        elif maxd:
            x = x[:int(max(1.2, min(maxd + .4, 4)) * SR)]
        x = x.copy()
        f = min(len(x) // 3, int(.25 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        if name.startswith('amb_'):
            x[:f] *= np.linspace(0, 1, f)[:, None]
        i = max(0, int(at * SR))
        x = x[:max(0, N - i)]
        mix[i:i + len(x)] += x * vol

    ev = 0
    for n, S in P.items():
        for s in S:
            if s['img'] == 'SHED':
                o = st[n - 1]
                for nm, a, v in [('watch_tick', 15.8, .6), ('pop', 16.75, .4), ('pop', 17.1, .4), ('whoosh', 18.8, .4), ('pop', 19.6, .5), ('whoosh', 20.95, .4), ('pop', 21.45, .5), ('pop', 22.05, .5), ('bonk', 22.4, .35),
                                 ('pop', 23.72, .4), ('pop', 26.52, .4), ('whoosh', 27.68, .3), ('pop', 27.88, .4), ('pop', 29.34, .5), ('whoosh', 30.38, .5), ('bonk', HIT[0], .8), ('brick_smash', HIT[1], .9), ('whoosh', 34.7, .4)]:
                    add(nm, o + a, v)
                    ev += 1
                r = np.random.default_rng(7).standard_normal((int(5.4 * SR), 2)).astype(np.float32)
                r = r - np.concatenate([np.zeros((1, 2), np.float32), r[:-1]]) * .6
                i = int((o + 31.2) * SR)
                mix[i:i + len(r)] += r * .022
                continue
            for x in s['sfx']:
                nm, _, v = x.partition('*')
                add(nm, st[n - 1] + s['t'] - .04, float(v or .5) * .8, s['end'] - s['t'])
                ev += 1
            if s['whip'] and 'whoosh' not in ' '.join(s['sfx']):
                add('whoosh', st[n - 1] + s['t'] - .08, .2)
                ev += 1
            for c in s['caps']:
                if not re.fullmatch(r's\d', c[1]):
                    add('pop', st[n - 1] + c[0] - .03, .24)
                    ev += 1
    voice = np.concatenate([decode(f'audio/vo_{n:02d}.mp3')[:int(round(DUR[n - 1] * SR))] if False else fixed(decode(f'audio/vo_{n:02d}.mp3'), n, SR) for n in range(1, 15)])
    mix[:len(voice)] += voice[:N] * 1.15
    m = decode('D:/henry_ford_video/public/audio/bg_music.mp3')
    X = int(1.5 * SR)                       # crossfade the loop
    loop = m[:-X].copy()
    loop[:X] = loop[:X] * np.linspace(0, 1, X)[:, None] + m[-X:] * np.linspace(1, 0, X)[:, None]
    mus = np.tile(loop, (N // len(loop) + 1, 1))[:N].copy()
    g = np.full(N, .2, np.float32)
    for n, a, b, v in ((9, 71, 77, .1), (12, 0, 55, .09), (13, 0, 24, .15), (13, 31, 48, .06), (14, 0, 25, .07), (14, 25, 58, .16)):
        g[int((st[n - 1] + a) * SR):int((st[n - 1] + b) * SR)] = v
    k = SR // 2
    c = np.cumsum(np.concatenate([np.full(k, g[0]), g, np.full(k, g[-1])]).astype(np.float64))
    g = ((c[2 * k:] - c[:-2 * k]) / (2 * k))[:N]
    g = np.pad(g, (0, N - len(g)), mode='edge')
    g[-int(2 * SR):] *= np.linspace(1, 0, int(2 * SR))
    mix += mus * g[:, None].astype(np.float32)
    p = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'pcm_s16le', out], input=mix.tobytes())
    assert p.returncode == 0
    print('sound events', ev)


def fixed(x, n, SR):
    a, b = round(sum(DUR[:n - 1]) * SR), round(sum(DUR[:n]) * SR)
    x = x[:b - a]
    return np.concatenate([x, np.zeros((b - a - len(x), 2), np.float32)])


HIT = (31.62, 32.22)
if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    cmd = sys.argv[1]
    P, bad = load()
    if cmd == 'check':
        print('\n'.join(bad) or 'no errors')
        L = [s['end'] - s['t'] for S in P.values() for s in S if s['img'] != 'SHED']
        print(len(L), 'shots, mean', round(np.mean(L), 2), 'longest', round(max(L), 1), 'shortest', round(min(L), 2), 'captions', sum(len(s['caps']) for S in P.values() for s in S))
        print('real durations', [round(a - b, 2) for a, b in zip(durations(), DUR)])
        for n, S in P.items():
            for s in S:
                if s['end'] - s['t'] > 5.2 and s['img'] != 'SHED' or s['end'] - s['t'] < .8:
                    print(n, 'line', s['ln'], round(s['t'], 1), round(s['end'] - s['t'], 1), s['img'])
    if cmd == 'sheet':
        from multiprocessing import Pool
        for n in map(int, sys.argv[2:]):
            v = []
            for s in P[n]:
                t = max(s['t'] + (s['end'] - s['t']) * .75, min(s['end'] - .05, (s['caps'][-1][0] + .8) if s['caps'] else 0))
                f = cv2.resize(frame(n, P[n], t), (640, 360), interpolation=cv2.INTER_AREA)
                cv2.putText(f, f"L{s['ln']}", (4, 355), 0, .6, (0, 255, 0), 2)
                v.append(f)
            while len(v) % 5:
                v.append(np.zeros_like(v[0]))
            cv2.imwrite(f'check/part_{n:02d}.jpg', np.vstack([np.hstack(v[i:i + 5]) for i in range(0, len(v), 5)]))
    if cmd == 'sound':
        sound()
    if cmd == 'render':
        from multiprocessing import Pool
        J, i = [], 0
        for n, t0, a, b in spans():
            for c in range(a, b, 600):
                J.append((n, t0, c, min(b, c + 600), i))
                i += 1
        todo = J
        if sys.argv[2:]:        # render charts : only the segments that show one of these pictures
            hit = [(n, t0 + s['t'], t0 + s['end']) for n, t0, a, b in spans() for s in P[n] if any(s['img'].startswith(x) for x in sys.argv[2:])]
            todo = [j for j in J if any(n == j[0] and x * FPS < j[3] + 1 and y * FPS > j[2] - 1 for n, x, y in hit)]
        with Pool(8) as pool:
            for k, o in enumerate(pool.imap(render, todo, chunksize=1)):
                print(k + 1, '/', len(todo), o, flush=True)
        open('out/list.txt', 'w').write(''.join(f"file 'seg_{j[4]:03d}.mp4'\n" for j in J))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-i', 'out/list.txt', '-i', 'out/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/henry_ford_full.mp4'], check=True)
        print('done')
