"""Sound effects on the narration.  python sfx.py check | python sfx.py mix  (-> out/voice_sfx.mp3)"""
import difflib, glob, json, os, re, subprocess, sys
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
LINES = [' '.join(l['text'] for l in json.load(open('audio/lines.json', encoding='utf8')) if l['ch'] == c) for c in range(1, 17)]
nrm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace('-', ' ').replace('\n', ' ')).split()


def find(n):
    r = [g for p in (f'sfx/{n}.wav', f'../nokia-2d/sfx/{n}.wav', f'D:/henry_ford_video/public/audio/sfx/{n}.wav', f'../what-if-studio/sfx/{n}.mp3', f'../what-if-studio/library/sfx/{n}-*.mp3') for g in glob.glob(p)]
    return r[0] if r else None


def decode(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)


def timing(n):
    """script words of part n, each with the second at which it is spoken"""
    a, b, t = nrm(LINES[n - 1]), [], []
    for w, s, _ in json.load(open(f'audio/words_{n:02d}.json')):
        for x in nrm(w):
            b.append(x)
            t.append(s)
    at = [None] * len(a)
    for i, j, k in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks():
        for q in range(k):
            at[i + q] = t[j + q]
    return a, at


def load():
    out, bad, T = [], [], {}
    for ln, l in enumerate(open('sfx.txt', encoding='utf8'), 1):
        if l[0] == '#' or not l.strip():
            continue
        f = [x.strip() for x in l.split('|')]
        n, p = int(f[0]), nrm(f[1])
        if n not in T:
            T[n] = timing(n)
        a, at = T[n]
        hit = [i for i in range(len(a)) if a[i:i + len(p)] == p]
        if len(hit) != 1:
            bad.append(f'line {ln}: phrase found {len(hit)} times: {f[1]}')
            continue
        s = next((x for x in at[hit[0]:hit[0] + 4] if x is not None), None)
        if s is None or not find(f[2]):
            bad.append(f'line {ln}: no {"time" if s is None else "sound"}: {l.strip()}')
            continue
        out.append((n, s, f[2], float(f[3]), float(f[4]) if len(f) > 4 else 4))
    return out, bad


def mix():
    ev, bad = load()
    assert not bad, bad
    V = [decode(f'audio/vo_{n:02d}.mp3') for n in range(1, 17)]
    st = np.cumsum([0] + [len(v) for v in V]) / SR
    voice = np.concatenate(V)
    fx, cache = np.zeros_like(voice), {}
    for n, t, name, vol, mx in ev:
        if name not in cache:
            x = decode(find(name))
            z = np.nonzero(np.abs(x).max(1) > .01)[0]
            x = x[z[0]:]
            cache[name] = x / np.abs(x).max() * .6
        x = cache[name][:int(mx * SR)].copy()
        f = min(len(x) // 3, int(.4 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        i = max(0, int((st[n - 1] + t - .04) * SR))
        x = x[:len(fx) - i]
        fx[i:i + len(x)] += x * vol
    os.makedirs('out', exist_ok=True)
    m = (voice * 1.1 + fx * .8).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-b:a', '160k', 'out/voice_sfx.mp3'], input=m.tobytes(), check=True)
    act = np.abs(fx).max(1) > .02
    rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()))
    print('seconds', round(len(m) / SR, 1), 'effects', len(ev), '| voice under effects', round(float(rms(voice[act] * 1.1)), 1), 'dB, effects', round(float(rms(fx[act] * .8)), 1), 'dB')


if __name__ == '__main__':
    if sys.argv[1:] == ['mix']:
        mix()
    else:
        ev, bad = load()
        print(len(ev), 'effects placed,', len({e[2] for e in ev}), 'different sounds')
        print('\n'.join(bad) or 'no problems')
