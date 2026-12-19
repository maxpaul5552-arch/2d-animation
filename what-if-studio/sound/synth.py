"""A small sound synthesizer: every effect is generated in code (numpy), nothing is downloaded or paid for.

Each function returns a float array at SR, peak-normalised to 1; the mixer applies the gain. Randomness is seeded by the
name so a rebuild gives the same sounds.
"""
import zlib

import numpy as np

SR = 44100


def _rng(name, k=0):
    return np.random.default_rng(zlib.crc32(name.encode()) + k)


def t_(dur):
    return np.arange(int(round(dur * SR))) / SR


def norm(x, peak=1.0):
    m = np.abs(x).max()
    return x * (peak / m) if m > 1e-9 else x


def fade(x, a=0.005, b=0.01):
    n = len(x)
    ia, ib = min(n // 2, int(a * SR)), min(n // 2, int(b * SR))
    if ia:
        x[:ia] *= np.linspace(0, 1, ia)
    if ib:
        x[-ib:] *= np.linspace(1, 0, ib)
    return x


def bp_noise(dur, lo, hi, name='n', k=0):
    """White noise band-limited to lo..hi Hz (FFT mask)."""
    n = int(round(dur * SR))
    x = _rng(name, k).standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return norm(np.fft.irfft(X, n))


def decay(dur, tau):
    return np.exp(-t_(dur) / tau)


def sine(f, dur, ph=0.0):
    return np.sin(2 * np.pi * f * t_(dur) + ph)


def glide(f0, f1, dur, expo=True):
    t = t_(dur)
    f = f0 * (f1 / f0) ** (t / dur) if expo else np.linspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def smooth_am(dur, rate, depth=1.0, name='am'):
    """A slow random amplitude wobble in 0..1 (for babble, wind, sea)."""
    n = int(dur * SR)
    pts = max(4, int(dur * rate) + 2)
    v = _rng(name).random(pts)
    x = np.interp(np.linspace(0, pts - 1, n), np.arange(pts), v)
    return 1 - depth + depth * x


# ---------------------------------------------------------------- one-shots
def tick(name='tick'):
    return fade(norm(bp_noise(0.04, 1800, 7000, name) * decay(0.04, 0.006)), 0.0005, 0.005)


def click(name='click'):
    return fade(norm(bp_noise(0.05, 800, 5000, name) * decay(0.05, 0.008) + 0.6 * sine(220, 0.05) * decay(0.05, 0.01)), 0.0005, 0.005)


def thud(name='thud'):
    return fade(norm(glide(110, 45, 0.35) * decay(0.35, 0.09) + 0.35 * bp_noise(0.35, 60, 600, name) * decay(0.35, 0.03)), 0.001, 0.02)


def knock(name='knock'):
    return fade(norm(glide(260, 130, 0.14) * decay(0.14, 0.035) + 0.3 * bp_noise(0.14, 400, 2500, name) * decay(0.14, 0.012)), 0.0005, 0.01)


def stamp(name='stamp'):
    return norm(thud(name) * 0.9 + np.pad(bp_noise(0.12, 1500, 6000, name) * decay(0.12, 0.02), (0, int(0.35 * SR) - int(0.12 * SR))) * 0.5)


def gavel(name='gavel'):
    k, t = knock(name), thud(name)
    out = np.zeros(max(len(k), len(t)))
    out[: len(k)] += k
    out[: len(t)] += 0.6 * t
    return norm(out)


def whoosh(name='whoosh', dur=0.7):
    n = bp_noise(dur, 300, 6000, name)
    t = t_(dur)
    env = np.sin(np.pi * t / dur) ** 2
    return fade(norm(n * env), 0.01, 0.05)


def swish(name='swish'):
    return whoosh(name, 0.35)


def pop(name='pop'):
    return fade(norm(glide(700, 220, 0.12) * decay(0.12, 0.03) + 0.2 * bp_noise(0.12, 1000, 6000, name) * decay(0.12, 0.01)), 0.0005, 0.01)


def coin(name='coin'):
    d = 0.5
    x = (sine(3200, d) + 0.7 * sine(4300, d) + 0.4 * sine(5400, d)) * decay(d, 0.09)
    x[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return norm(x)


def coins(name='coins', n=9, dur=1.4):
    out = np.zeros(int(dur * SR))
    r = _rng(name)
    for i in range(n):
        s = int(r.random() * (dur - 0.5) * SR)
        c = coin(name + str(i)) * (0.4 + 0.6 * r.random())
        out[s: s + len(c)] += c[: len(out) - s]
    return norm(out)


def bell(name='bell', dur=3.0, f=330.0):
    x = np.zeros(int(dur * SR))
    for k, (m, a, tau) in enumerate([(1, 1, 1.4), (2.76, 0.6, 0.9), (5.4, 0.35, 0.5), (8.9, 0.2, 0.3)]):
        x += a * sine(f * m, dur) * decay(dur, tau)
    return fade(norm(x), 0.002, 0.2)


def ring(name='ring', n=2):
    d = 0.9
    t = t_(d)
    base = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
    one = fade(norm(base), 0.01, 0.02)
    return np.concatenate([np.pad(one, (0, int(0.5 * SR))) for _ in range(n)])


def horn(name='horn', dur=1.8):
    t = t_(dur)
    x = sine(98, dur) + 0.6 * sine(147, dur) + 0.4 * sine(196, dur)
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.4)
    return norm(x * env)


def whistle(name='whistle', dur=1.2):
    t = t_(dur)
    f = 1000 + 150 * np.sin(2 * np.pi * 6 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.3)
    return norm(x)


def clang(name='clang'):
    d = 1.2
    x = sum(a * sine(f, d) * decay(d, tau) for f, a, tau in [(420, 1, 0.5), (1130, 0.6, 0.35), (1790, 0.4, 0.25), (2630, 0.2, 0.15)])
    x = x + 0.8 * bp_noise(d, 800, 6000, name) * decay(d, 0.03)
    return norm(fade(x, 0.0005, 0.1))


def rattle(name='rattle', dur=0.9):
    n = bp_noise(dur, 1200, 7000, name)
    am = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * t_(dur)))) * decay(dur, 0.5)
    return fade(norm(n * am + 0.3 * clang(name)[: len(n)]), 0.002, 0.1)


def clunk(name='clunk'):
    d = 0.5
    x = glide(160, 70, d) * decay(d, 0.08) + 0.5 * (sine(640, d) + 0.5 * sine(910, d)) * decay(d, 0.05)
    return fade(norm(x + 0.3 * bp_noise(d, 500, 3000, name) * decay(d, 0.01)), 0.0005, 0.03)


def creak(name='creak', dur=1.1):
    t = t_(dur)
    f = 190 + 120 * (t / dur) + 14 * np.sin(2 * np.pi * 17 * t) * np.sin(2 * np.pi * 2 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    x = x * (0.6 + 0.4 * bp_noise(dur, 5, 30, name)) + 0.3 * bp_noise(dur, 800, 3000, name)
    return fade(norm(x * np.sin(np.pi * t / dur) ** 0.6), 0.02, 0.1)


def paper(name='paper', dur=0.55):
    n = bp_noise(dur, 2500, 9000, name)
    r = _rng(name).random(int(dur * 25) + 2)
    am = np.interp(np.linspace(0, len(r) - 1, len(n)), np.arange(len(r)), (r > 0.35) * r) * np.sin(np.pi * t_(dur) / dur)
    return fade(norm(n * am), 0.005, 0.05)


def card(name='card'):
    return fade(norm(bp_noise(0.12, 1500, 9000, name) * decay(0.12, 0.025)), 0.001, 0.02)


def scribble(name='scribble', dur=0.7):
    n = bp_noise(dur, 3000, 8000, name)
    am = 0.55 + 0.45 * np.sin(2 * np.pi * 13 * t_(dur) + 2 * np.sin(2 * np.pi * 3 * t_(dur)))
    return fade(norm(n * am * np.sin(np.pi * t_(dur) / dur) ** 0.5), 0.02, 0.06)


def zap(name='zap', dur=0.5):
    n = bp_noise(dur, 1500, 9000, name)
    am = np.abs(np.sin(2 * np.pi * 55 * t_(dur))) * (np.random.default_rng(3).random(len(n)) > 0.35) * decay(dur, 0.25)
    return fade(norm(n * am), 0.001, 0.05)


def shine(name='shine'):
    d = 1.4
    x = np.zeros(int(d * SR))
    for i, f in enumerate([1318, 1760, 2093, 2637, 3520]):
        s = int(i * 0.07 * SR)
        n = sine(f, d - i * 0.07) * decay(d - i * 0.07, 0.35)
        x[s: s + len(n)] += n
    return fade(norm(x), 0.002, 0.2)


def boom(name='boom'):
    d = 2.4
    x = glide(70, 38, d) * decay(d, 0.7) + 0.4 * bp_noise(d, 30, 220, name) * decay(d, 0.5)
    return fade(norm(x), 0.002, 0.3)


def kaching(name='kaching'):
    d = 1.3
    out = np.zeros(int(d * SR))
    cha = bp_noise(0.12, 2000, 9000, name) * decay(0.12, 0.03)
    out[: len(cha)] += 0.6 * cha
    ching = bell(name, 1.1, 1500) * 0.9
    s0 = int(0.12 * SR)
    out[s0: s0 + len(ching)] += ching[: len(out) - s0]
    return norm(out)


def glass(name='glass'):
    d = 1.2
    x = bp_noise(0.25, 2000, 10000, name) * decay(0.25, 0.04)
    x = np.pad(x, (0, int(d * SR) - len(x)))
    r = _rng(name)
    for i in range(14):
        s = int((0.05 + r.random() * 0.8) * SR)
        f = 2500 + r.random() * 5000
        n = sine(f, 0.25) * decay(0.25, 0.05) * 0.35
        x[s: s + len(n)] += n[: len(x) - s]
    return norm(x)


def morse(name='morse'):
    out = []
    for ch in [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1]:
        d = 0.06 if ch else 0.03
        out.append(fade(sine(780, d), 0.003, 0.003) if ch else np.zeros(int(d * SR)))
        out.append(np.zeros(int(0.05 * SR)))
    return norm(np.concatenate(out))


def fall(name='fall', dur=1.0):
    return fade(norm(glide(900, 120, dur) * decay(dur, 0.7)), 0.01, 0.1)


def rise(name='rise', dur=1.6):
    t = t_(dur)
    return fade(norm(glide(200, 900, dur) * (t / dur) ** 1.5 + 0.3 * bp_noise(dur, 400, 5000, name) * (t / dur)), 0.01, 0.05)


def zip_(name='zip'):
    return fade(norm(bp_noise(0.25, 1500, 8000, name) * np.linspace(0.3, 1, int(0.25 * SR)) ** 2), 0.002, 0.03)


def chirp(name='chirp'):
    r = _rng(name)
    out = np.zeros(int(1.2 * SR))
    for i in range(4):
        s = int((0.05 + i * 0.22 + r.random() * 0.05) * SR)
        f0 = 3200 + r.random() * 1500
        c = glide(f0, f0 * (0.7 + 0.5 * r.random()), 0.12) * np.sin(np.pi * t_(0.12) / 0.12)
        out[s: s + len(c)] += c
    return norm(out)


def footstep(name='footstep'):
    return fade(norm(glide(130, 70, 0.18) * decay(0.18, 0.04) + 0.4 * bp_noise(0.18, 200, 1800, name) * decay(0.18, 0.02)), 0.001, 0.02)


def cheer(name='cheer', dur=2.2):
    t = t_(dur)
    x = sum(bp_noise(dur, 400 + 150 * i, 2800, name, i) * smooth_am(dur, 7, 0.8, name + str(i)) for i in range(6))
    env = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.7)
    return norm(x * env)


def boo(name='boo', dur=2.0):
    t = t_(dur)
    x = bp_noise(dur, 140, 420, name) * (1 + 0.5 * np.sin(2 * np.pi * 3 * t)) + 0.4 * sine(190, dur) * (1 + 0.3 * np.sin(2 * np.pi * 5 * t))
    return fade(norm(x * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.7)), 0.01, 0.3)


def gulp(name='gulp'):
    return fade(norm(glide(240, 90, 0.2) * decay(0.2, 0.08)), 0.003, 0.03)


def boing(name='boing'):
    t = t_(0.6)
    return fade(norm(np.sin(2 * np.pi * np.cumsum(260 + 180 * np.sin(2 * np.pi * 7 * t) * np.exp(-t / 0.25)) / SR) * decay(0.6, 0.25)), 0.002, 0.05)


def chug(name='chug', dur=3.0):
    t = t_(dur)
    x = bp_noise(dur, 80, 700, name) * (0.2 + 0.8 * np.maximum(0, np.sin(2 * np.pi * 3.2 * t)) ** 3)
    return fade(norm(x), 0.05, 0.1)


def steam(name='steam', dur=1.2):
    t = t_(dur)
    return fade(norm(bp_noise(dur, 3500, 12000, name) * np.sin(np.pi * t / dur) ** 0.7), 0.02, 0.1)


def spray(name='spray', dur=1.5):
    return fade(norm(bp_noise(dur, 1500, 9000, name) * (0.7 + 0.3 * smooth_am(dur, 12, 1.0, name))), 0.05, 0.15)


def sparkle(name='sparkle'):
    return shine(name)


def lamp_off(name='lamp_off'):
    d = 1.6
    x = click(name)
    x = np.pad(x, (0, int(d * SR) - len(x)))
    n = glide(180, 40, d - 0.1) * decay(d - 0.1, 0.5)
    x[int(0.1 * SR):] += 0.6 * n
    return norm(x)


# ---------------------------------------------------------------- ambience beds (loopable, any length)
def amb_room(dur, name='room'):
    return norm(bp_noise(dur, 40, 500, name) * smooth_am(dur, 0.3, 0.3, name)) * 0.7 + 0.15 * sine(60, dur)


def amb_hum(dur, name='hum', f=100):
    return norm(sine(f, dur) + 0.5 * sine(2 * f, dur) + 0.25 * sine(3 * f, dur) + 0.1 * bp_noise(dur, 50, 400, name))


def amb_crowd(dur, name='crowd', mood=1.0):
    x = sum(bp_noise(dur, 250, 1800, name, i) * smooth_am(dur, 4 * mood + 1.5, 0.9, name + str(i)) for i in range(7))
    return norm(x)


def amb_wind(dur, name='wind'):
    return norm(bp_noise(dur, 150, 1100, name) * smooth_am(dur, 0.35, 0.8, name))


def amb_sea(dur, name='sea'):
    return norm((bp_noise(dur, 80, 900, name) + 0.3 * bp_noise(dur, 1500, 5000, name, 1)) * smooth_am(dur, 0.18, 0.7, name))


def amb_night(dur, name='night'):
    t = t_(dur)
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 11 * t) > 0.2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t)) * 0.4
    return norm(0.5 * bp_noise(dur, 60, 300, name) + cr)


def amb_fire(dur, name='fire'):
    r = _rng(name)
    x = 0.3 * bp_noise(dur, 100, 1200, name) * smooth_am(dur, 3, 0.6, name)
    for _ in range(int(dur * 30)):
        s = int(r.random() * (dur - 0.05) * SR)
        c = bp_noise(0.03, 1500, 8000, name, s % 997) * decay(0.03, 0.006)
        x[s: s + len(c)] += c * (0.4 + r.random())
    return norm(x)


def amb_machine(dur, name='machine'):
    t = t_(dur)
    x = 0.6 * sine(55, dur) + 0.4 * sine(110, dur) + 0.5 * bp_noise(dur, 100, 900, name)
    return norm(x * (0.6 + 0.4 * np.maximum(0, np.sin(2 * np.pi * 1.4 * t)) ** 2))


def amb_clock(dur, name='clock'):
    out = np.zeros(int(dur * SR))
    tk = tick(name)
    tk2 = tick(name + 'b') * 0.7
    for i in range(int(dur)):
        s = int(i * SR)
        c = tk if i % 2 == 0 else tk2
        out[s: s + len(c)] += c[: len(out) - s]
    return norm(out)


def amb_snow(dur, name='snow'):
    return norm(0.6 * bp_noise(dur, 100, 700, name) * smooth_am(dur, 0.25, 0.8, name) + 0.1 * bp_noise(dur, 3000, 8000, name, 2))


def amb_birds(dur, name='birds'):
    out = np.zeros(int(dur * SR))
    r = _rng(name)
    c = chirp(name)
    k = int(dur / 1.8)
    for i in range(max(1, k)):
        s = int(r.random() * max(1, (dur - 1.3)) * SR)
        out[s: s + len(c)] += c[: len(out) - s] * (0.3 + 0.7 * r.random())
    return norm(out + 0.1 * bp_noise(dur, 100, 500, name))


def amb_snore(dur, name='snore'):
    t = t_(dur)
    return norm(bp_noise(dur, 70, 400, name) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.22 * t)) ** 2)


def amb_street(dur, name='street'):
    return norm(0.8 * amb_crowd(dur, name, 0.6) + 0.3 * amb_wind(dur, name))


def amb_trading(dur, name='trading'):
    return amb_crowd(dur, name, 2.0)


def amb_flags(dur, name='flags'):
    return norm(bp_noise(dur, 300, 3000, name) * np.maximum(0, np.sin(2 * np.pi * 8 * t_(dur) + 2 * smooth_am(dur, 2, 1, name))) * 0.8)


def amb_kids(dur, name='kids'):
    return norm(sum(bp_noise(dur, 500, 3500, name, i) * smooth_am(dur, 6, 0.9, name + str(i)) for i in range(8)))


def amb_electric(dur, name='electric'):
    return norm(amb_hum(dur, name, 120) * 0.6 + 0.5 * zap(name, dur) * (np.random.default_rng(1).random(int(dur * SR)) > 0.9))


SOUNDS = {k[:-1] if k.endswith('_') else k: v for k, v in dict(globals()).items() if callable(v) and not k.startswith('_') and k not in ('norm', 'fade', 'bp_noise', 'decay', 'sine', 'glide', 'smooth_am', 't_')}
