"""Cuts an episode the way the Henry Ford film is cut.   cd <episode>-2d; python ../henry-ford-3d/recut.py T      (T = prefix of the picture names)
shots_v1.txt (timing and words) + remap.txt (picture and framing of every shot) + heads.txt + mouths.txt -> shots.txt
Measured on Henry Ford: wide 1/3, face 1/3, detail 1/3; a wide often pushes into a face; medium first, then close; the speaker is framed medium, then close;
one caption on screen at a time, in sentence case; big capitals for one caption in four; red for one in four (bad news)."""
import collections, glob, json, os, re, sys
P = sys.argv[1]
rows = lambda p: [l.split() for l in open(p) if l.strip() and l[0] != '#']
H = {r[0]: [tuple(map(float, x.split(','))) for x in r[1:]] for r in rows('heads.txt')}
MO = {r[0] for r in rows('mouths.txt')}
M = [w for r in rows('remap.txt') for w in r]
OUT = dict(I=dict(snow=('I005', 'I028', 'I029', 'I030', 'I097', 'I098', 'I119'), rain=('I025', 'I048', 'I071')), T={})[P]
INDOOR = ('T110', 'T113', 'T094', 'T112')
KEEP = {k.upper(): k for k in """Nvidia ChatGPT OpenAI DeepSeek GeForce AI GPU CPU CUDA SEC CEO CIA DGX NV NV1 NVision Invidia RIVA Xbox 3D 3dfx US HP TV GEICO Jensen Huang Denny's Kentucky Chris Malachowsky Curtis Priem Don Valentine Sequoia
Shoichiro Irimajiri Sega Alex Krizhevsky Elon Musk San Francisco Colette Kress Megaspeed Jetson Washington China Christmas Eve Justice Department Commerce November December September August Nvidia's Warren Doris Coke
Benjamin Graham Lorimer Davidson Susan Berkshire Hathaway Buffett Buffett's Seabury Stanton Charlie Munger See's Candies Coca-Cola Dexter Salomon Brothers Sunday Saturday Lehman Goldman Sachs Astrid Apple Greg Abel Howard May I'll I Pledge
Giving""".split()}
KEEP['DGX-1'], KEEP['ON WALL STREET'] = 'DGX-1', 'On Wall Street'
BAD = re.compile(r"\b(lost|lose|losing|hated?|never again|nobody|gone|wrong|problem|worse|worst|danger|dangerous|banned|crushed|collapse[sd]?|dying|died|dead|failed|fails|failing|refused|refuses to|fired|quit|quits|mistake|silence|zero orders|bankrupt|accident|suspicious|trial|worthless|"
                 r"too late|too high|sold too early|can't|couldn't|isn't there|out of|sink|sinks|falls?|falling|crash|crashes|panic|weapons?|attack|target|raid|spy|alleged|subpoena|charged|dumbest|ruthless|terrified|stops?|warning|scared|afraid|angry|furious|knife|down|cheated|lied|lies|secretly|broke|debt|closing|disgusting|not enough|no public proof)\b", re.I)
GOOD = re.compile(r"not charged|never stops|never sold|nobody (does|expected|wants)|refuses to stop|can't keep it|stock|sit down|step|in love|crushed everyone|knife|^yes$", re.I)


def sentence(t):
    if t in KEEP:
        return KEEP[t]

    def one(m):
        w = m[0]
        return KEEP.get(w, KEEP[w[:-2]] + "'s" if w.endswith("'S") and w[:-2] in KEEP else w.lower())
    t = re.sub(r"[A-Z0-9][A-Z0-9'\-]*[A-Z0-9]|[A-Z]", one, t)
    return re.sub(r'(^["(#.+\-$\d ]*|[.?!] +)([a-z])', lambda m: m[1] + m[2].upper() if not re.match(r'.*\d', m[1]) or m[1][-1] == ' ' and m[1][0] in '.?!' else m[0], t)


def words(caps, first, log):
    """One caption after the other; sentence case; big capitals only for the real punches."""
    r = []
    for c in filter(None, (x.strip() for x in caps.split(' & '))):
        w, _, x = c.partition('::')
        st, _, tx = x.partition(':')
        if re.fullmatch(r's\d', st):
            r.append(c)
            continue
        stamp, plus = 'k' in st, '+' in st
        col = 'y' if tx == 'YES' else 'r' if stamp or 'r' in st else 'y' if 'y' in st else 'w'
        up = tx.upper() == tx and re.search('[A-Z]{2}', tx) is not None
        n = len(tx.split())
        money = re.search(r'[$#]|\d%', tx) and n <= 3
        if col != 'r' and BAD.search(tx) and not GOOD.search(tx):
            col = 'r'
        big = stamp or (up or 'B' in st) and (first or money or col == 'r' and n <= 2 or n == 1 and tx.strip('"?!.').upper() not in ('ROBOTS', 'CARS', 'SCIENCE', 'WEATHER', 'MEDICINE', 'AUGUST', 'CASH'))
        if not big and 'B' in st and n <= 3 and len(log) % 3 == 0:
            big, tx = True, sentence(tx) if up else tx
        if up and not big and tx[0] != '#':
            tx = sentence(tx)
        first = False
        r.append(f"{w}::{col}{'B' * bool(big)}{'k' * stamp}{'+' * plus}:{tx}")
        log.append((col, bool(big), tx))
    return ' & '.join(r)


L = [l for l in open('shots_v1.txt', encoding='utf8').read().split('\n')]
S = [i for i, l in enumerate(L) if l.strip() and l[0] not in '#=']
assert len(S) == len(M), (len(S), len(M))
num = lambda i: float(L[i].split('|')[0]) if re.fullmatch(r'[\d.]+', L[i].split('|')[0].strip()) else None
code = [re.fullmatch(r'(\d+)(w|W|f|L|R|@([\d.]+),([\d.]+)\*([\d.]+))|=', w) for w in M]
seen, face, log, wides, talked = collections.Counter(), collections.Counter(), [], 0, None
kind = collections.Counter()
for k, i in enumerate(S):
    f = [x.strip() for x in L[i].split('|')]
    f += [''] * (6 - len(f))
    first = k == 0 or i and any(l.startswith('==') for l in L[S[k - 1]:i])
    if M[k] == '=':
        talked = None
        kind['card'] += 1
        continue
    m, n = code[k], f'{P}{int(code[k][1]):03d}'
    prev = code[k - 1][1] == m[1] if k and M[k - 1] != '=' else False
    nxt = code[k + 1] if k + 1 < len(S) and M[k + 1] != '=' else None
    nxt = nxt[2][0] if nxt and nxt[1] == m[1] else ''
    a, b = num(i), num(S[k + 1]) if k + 1 < len(S) else None
    dur = b - a if a is not None and b is not None and b > a else 2.5
    lr, seen[n] = H.get(n, []), seen[n] + 1
    sp = [int(x) for x in re.findall(r'::s(\d)', f[5])]
    if not prev:
        face = collections.Counter()

    def on(q, w, off=0):
        """A head at medium (m) or close (c) size, as in Henry Ford."""
        z = min(2.7, max(1.12, {'m': .1, 'M': .108, 'c': .145, 'C': .16}[w] / q[2]))
        return f"{min(1, max(0, q[0] + off / z)):.3f},{min(1, q[1] + .03 / z):.3f}*{z:.2f}"

    spk, cam = '', None
    caps = f[5]
    if sp:
        ac = re.findall(r'(\w+)@([\d.]+)\*(\d+)', f[3])[sp[0]]
        side = m[2] if m[2] in 'LR' else 'L' if len(lr) < 2 or float(ac[1]) < .5 else 'R'
        if n + side in MO:
            q, spk = lr[0] if side == 'L' else lr[-1], f'talk@{n}{side}'
            caps = re.sub(r'::s\d', '::s0', caps)
            off = .1 if side == 'L' else -.1
            if m[2] == 'W' and talked is None:
                cam = 'w*1.0>w*1.05'
                kind['talk wide'] += 1
            else:
                close = face[side] % 2
                cam = on(q, 'mc'[close], off) + '>' + on(q, 'MC'[close], off)
                face[side] += 1
                kind['talk face'] += 1
    talked = n if spk else None
    if not cam:
        c = m[2][0]
        if c in 'fLR' and not lr:
            c = 'w'
        if c in 'wW':
            wides += 1
            big = max(lr, key=lambda q: q[2]) if lr else None
            if big and dur > 2 and wides % 5 in (1, 3) and nxt not in ('f', 'L', 'R') and big[2] < .1:
                cam = 'w*1.0>' + on(big, 'm')
            else:
                cam = 'w*1.14>w*1.0' if prev else ('w*1.0>w*1.12', 'w*1.0>w*1.15', 'w*1.3>w*1.0', 'w*1.0>w*1.1')[wides % 4]
            kind['wide'] += 1
        elif c == '@':
            x, y, z = map(float, m.groups()[2:])
            p = kind['detail'] % 4
            cam = f'{x},{y}*{z * .92:.2f}>{x},{y}*{z * 1.12:.2f}' if p < 2 else f'{max(0, x - .04):.2f},{y}*{z:.2f}>{min(1, x + .04):.2f},{y}*{z:.2f}' if p == 2 else f'{x},{y}*{z * 1.1:.2f}>{x},{y}*{z * .92:.2f}'
            kind['detail'] += 1
        else:
            j = (lr.index(max(lr, key=lambda q: q[2])) if c == 'f' else 0 if c == 'L' else len(lr) - 1)
            cam = (on(lr[j], 'm') + '>' + on(lr[j], 'c' if dur > 2.2 else 'M')) if not face[j] else on(lr[j], 'c') + '>' + on(lr[j], 'C')
            face[j] += 1
            kind['face'] += 1
    fx = [x.strip() for x in f[4].split(',') if x.strip()]
    fx = [x for x in fx if (x not in OUT or n in OUT[x]) and not (x == 'snow' and n in INDOOR)]
    if '::k:' in caps and 'shake' not in fx:
        fx.append('shake')
    L[i] = f"{f[0]} | {n} | {cam} | {spk} | {','.join(fx)} | {words(caps, first, log)}"
open('shots.txt', 'w', encoding='utf8', newline='\n').write('\n'.join(L))
N = len(log)
print(len(S), 'shots', dict(kind), '; captions', N, 'big', round(sum(b for _, b, _ in log) / N, 2), 'red', round(sum(c == 'r' for c, _, _ in log) / N, 2), 'white', round(sum(c == 'w' for c, _, _ in log) / N, 2))
if 'list' in sys.argv:
    print('\n'.join(f"{c}{'B' * b}|{t}" for c, b, t in log if c != 'w'))
