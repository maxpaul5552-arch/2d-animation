"""Music bed and light click sounds for the 30 s launch video (no voiceover). Writes public/music.wav and public/sfx.wav (48 kHz mono).

python make_audio.py     (from the launch-studio folder)

The sound events mirror the animation's key frames (60 fps): the numbers below match Scene1/2/34/5.tsx (CARD_START, T, T5).
"""
import wave
import numpy as np

SR = 48000
DUR = 30.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
fr = lambda f: f / 60.0  # frame -> seconds


def put(buf, t, snd, gain=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(snd))
    buf[i:j] += snd[: j - i] * gain


def env(n, attack, decay_tau):
    x = np.arange(n) / SR
    return np.minimum(1, x / max(attack, 1e-4)) * np.exp(-x / decay_tau)


def noise(n):
    return rng.standard_normal(n)


def hp(x, k=0.96):  # crude one-pole high-pass
    y = np.zeros_like(x)
    p = 0.0
    q = 0.0
    for i, v in enumerate(x):
        p = k * (p + v - q)
        q = v
        y[i] = p
    return y


def click(pitch=1800):  # a soft UI click
    n = int(0.06 * SR)
    x = np.arange(n) / SR
    return (hp(noise(n)) * 0.5 + np.sin(2 * np.pi * pitch * x) * 0.6) * env(n, 0.0005, 0.012)


def tick():
    n = int(0.03 * SR)
    return hp(noise(n)) * env(n, 0.0003, 0.006) * 0.6


def thud():
    n = int(0.22 * SR)
    x = np.arange(n) / SR
    f = 95 * np.exp(-x * 9) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.9 + noise(n) * 0.12 * np.exp(-x * 60)) * env(n, 0.001, 0.07)


def ping(freq, dur=0.5):
    n = int(dur * SR)
    x = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * x) + 0.4 * np.sin(2 * np.pi * freq * 2 * x)) * env(n, 0.002, 0.16) * 0.5


def whoosh(dur=0.6, up=True):
    n = int(dur * SR)
    x = np.arange(n) / SR
    a = noise(n)
    k = np.cumsum(a) / 80.0  # brown-ish
    k -= np.convolve(k, np.ones(400) / 400, mode='same')
    sweep = np.sin(np.pi * x / dur) ** 2
    return k / (np.abs(k).max() + 1e-9) * sweep * (0.55 if up else 0.5)


def pop():
    n = int(0.12 * SR)
    x = np.arange(n) / SR
    return np.sin(2 * np.pi * (520 + 380 * np.exp(-x * 40)) * x) * env(n, 0.001, 0.035) * 0.55


def swell(dur=1.4):
    n = int(dur * SR)
    x = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * x) for f in (220, 330, 440, 660)) / 4
    return s * np.sin(np.pi * x / dur) ** 2 * 0.5


# ------------------------------------------------------------ sfx
sfx = np.zeros(N)
for i in range(14):  # scene 1: cards land
    put(sfx, fr(8 + 9 * i + 20), thud(), 0.5)
put(sfx, fr(30), whoosh(1.1), 0.35)  # counter climbs
for idx in range(4):  # headline words
    put(sfx, fr(110 + idx * 10), pop(), 0.55)
put(sfx, fr(214), whoosh(0.4, False), 0.4)

S2 = 240  # scene 2
put(sfx, fr(S2 + 40), click(), 0.8)  # copy
put(sfx, fr(S2 + 190), click(1500), 0.8)  # paste
put(sfx, fr(S2 + 362), click(2000), 0.8)  # inbox
put(sfx, fr(S2 + 110), whoosh(0.7), 0.35)
put(sfx, fr(S2 + 290), whoosh(0.7), 0.35)
for at in (60, 150, 250):
    put(sfx, fr(S2 + at), pop(), 0.5)
put(sfx, fr(S2 + 396), whoosh(0.4, False), 0.4)

S3 = 660  # scenes 3 + 4
for i in range(26):  # typing
    put(sfx, fr(S3 + 80 + i * 70 / 26), tick(), 0.5 + 0.2 * rng.random())
put(sfx, fr(S3 + 165), click(1400), 1.0)  # Run
put(sfx, fr(S3 + 60), whoosh(0.9), 0.25)
for i in range(4):
    put(sfx, fr(S3 + 180 + 14 * i + 22), thud(), 0.35)
    put(sfx, fr(S3 + 206 + 14 * i), ping(520 + 90 * i, 0.35), 0.35)
for i in range(12):
    put(sfx, fr(S3 + 195 + 8 * i + 46), tick(), 0.45)
for i, fq in enumerate((660, 784, 880, 1047)):  # check cascade
    put(sfx, fr(S3 + 500 + 16 * i + 6), ping(fq, 0.6), 0.55)
for k in range(10):  # counter counting down
    put(sfx, fr(S3 + 560 + k * 6), tick(), 0.35)
put(sfx, fr(S3 + 620), ping(1318, 1.2), 0.7)  # zero
put(sfx, fr(S3 + 620), ping(880, 1.2), 0.5)
for i in range(2):
    put(sfx, fr(S3 + 624 + 10 * i), pop(), 0.45)
put(sfx, fr(S3 + 630), whoosh(1.0), 0.35)  # pull-back
S5 = 1500
put(sfx, fr(S5), whoosh(0.5), 0.45)
put(sfx, fr(S5 + 30), swell(1.6), 0.5)
put(sfx, fr(S5 + 36), thud(), 0.5)
for i in range(11):
    put(sfx, fr(S5 + 96 + 5 * i), tick(), 0.3)
put(sfx, fr(S5 + 176), click(1200), 0.9)
put(sfx, fr(S5 + 176), ping(988, 0.9), 0.5)

# ------------------------------------------------------------ music: Am - F - C - G, 120 bpm, a soft pad, bass, kick, hats
music = np.zeros(N)
beat = 0.5
chords = [(110.0, (220.0, 261.63, 329.63)), (87.31, (174.61, 220.0, 261.63)), (130.81, (261.63, 329.63, 392.0)), (98.0, (196.0, 246.94, 293.66))]
for bar4 in range(int(DUR // 4) + 1):
    root, notes = chords[bar4 % 4]
    t0 = bar4 * 4.0
    n = int(4.4 * SR)
    x = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 2.003 * x) for f in notes) / len(notes)
    pad *= np.minimum(1, x / 0.8) * np.minimum(1, (4.4 - x) / 0.8)
    put(music, t0, pad, 0.16)
    for b in range(8):  # bass pulse on eighths
        nb = int(0.38 * SR)
        xb = np.arange(nb) / SR
        put(music, t0 + b * 0.5, np.sin(2 * np.pi * root * xb) * env(nb, 0.005, 0.18), 0.22)
for b in range(int(DUR / beat)):
    t = b * beat
    nk = int(0.3 * SR)
    xk = np.arange(nk) / SR
    kick = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-xk * 22) + 42) / SR) * env(nk, 0.001, 0.09)
    if t >= 0.5:
        put(music, t, kick, 0.3)
    if t >= 4.0:  # hats on the off-beats from scene 1's second half
        nh = int(0.05 * SR)
        put(music, t + beat / 2, hp(noise(nh)) * env(nh, 0.0003, 0.012), 0.05)
fade = np.minimum(1, np.arange(N) / (0.6 * SR)) * np.minimum(1, (N - np.arange(N)) / (2.0 * SR))
music *= fade


def save(path, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * peak
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


save('public/music.wav', music, 0.7)
save('public/sfx.wav', sfx, 0.8)
print('written public/music.wav, public/sfx.wav', len(music) / SR, 's')
