"""Sound for the Binance episode: effects on every shot and card, a quiet music bed, and a preview mix.

Run from the studio folder (last, after sync_cz.py, plan_cams.py and plan_cards.py):  python sound/build_mix_cz.py
Reads   src/episodes/cz-binance/{timeline,words}.json, public/cz-binance/voice.wav, sfx/*.mp3 (the clips made for the Morgan episode)
Writes  public/cz-binance/sfx.wav and music.wav, the audio entries of timeline.json, out/cz-binance/sound-plan.md, out/cz-binance/preview-mix.mp3
Offsets are seconds from the start of the shot (a negative offset counts back from its end).
"""
import json, pathlib, subprocess, sys

import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(pathlib.Path.home() / '.claude/skills/what-if-animation/scripts'))
from wi import SR, decode, write_wav, loudness  # noqa: E402

ROOT = pathlib.Path.cwd()
SLUG = 'cz-binance'
SFX = ROOT / 'sfx'
pub = ROOT / 'public' / SLUG
outd = ROOT / 'out' / SLUG
outd.mkdir(parents=True, exist_ok=True)


def H(name, times, db, ln=None):
    return ('hit', name, times if isinstance(times, list) else [times], db, ln)


def B(name, db):
    return ('bed', name, None, db, None)


def seq(start, n, step):
    return [round(start + i * step, 3) for i in range(n)]


EVENTS = {
    'C01': [B('amb_wind', -30), H('footsteps', 0.5, -24, 4)],
    'C02': [B('amb_library', -32), H('gavel', 2.5, -12), H('crowd_gasp', 5.0, -22, 2)],
    'C03': [H('paper_slap', 0.8, -18), H('vault_door', 3.0, -18), H('coin_clink', [5.0, 6.0], -16), H('pen_scratch', 7.5, -20, 2)],
    'C04': [H('whoosh', 0.0, -18), H('title_boom', 0.4, -12, 4)],
    'C05': [B('amb_birds', -30), H('footsteps', 1.0, -24, 3)],
    'C06': [B('amb_wind', -26), H('whoosh', 0.5, -22)],
    'C07': [B('amb_crowd', -32), H('coin_clink', 3.0, -18), H('cash_register', 5.5, -22)],
    'C08': [B('amb_wind', -28), H('pop_sparkle', 3.0, -22)],
    'C09': [B('amb_trading', -26), B('clock_ticking', -28)],
    'C10': [H('pop_sparkle', [1.0, 3.0, 5.0], -18), H('coin_clink', 6.0, -18)],
    'C11': [B('amb_trading', -28), H('paper_slap', 3.0, -20)],
    'C12': [B('amb_night', -26), H('pop_sparkle', 2.0, -20)],
    'C13': [H('paper_slap', 1.5, -20), H('door_creak', 4.0, -24, 3)],
    'C14': [H('pop_sparkle', [1.0, 2.0], -20), H('coin_spin', 3.0, -20)],
    'C15': [H('cash_register', 2.0, -18), H('coin_clink', [4.0, 5.0], -20)],
    'C16': [B('amb_library', -30), H('pen_scratch', 2.0, -22, 2)],
    'C17': [H('wood_knocks', 1.0, -20, 1), H('paper_slap', 3.0, -22)],
    'C18': [H('paper_slap', 1.0, -18), H('pen_scratch', 4.0, -22, 2)],
    'C19': [H('door_creak', 2.0, -22, 2), H('pop_sparkle', 2.8, -14), H('crowd_cheer', 3.0, -22, 2.5)],
    'C20': [H('cash_register', 2.0, -14), H('coin_clink', [3.0, 4.0], -20)],
    'C21': [B('amb_crowd', -30), H('coin_clink', [1.0, 2.0, 3.0], -20), H('pop_sparkle', 4.0, -22)],
    'C22': [H('whoosh', 1.0, -22), H('shine_chime', 4.0, -18, 2)],
    'C23': [B('amb_crowd', -26), H('footsteps', 1.0, -26, 3)],
    'C24': [B('amb_crowd', -26), H('door_creak', 3.0, -22)],
    'C25': [H('pen_scratch', 2.0, -20, 2), H('pop_sparkle', 4.0, -18)],
    'C26': [B('amb_flags', -28), H('pop_sparkle', 1.0, -20)],
    'C27': [H('paper_slap', 1.0, -20), H('stamp_thud', 3.5, -10)],
    'C28': [H('crowd_gasp', 1.0, -22, 2), H('electric_crackle', 2.0, -22)],
    'C29': [H('whoosh', 0.5, -22), H('coin_clink', [2.0, 3.5], -22)],
    'C30': [B('amb_crowd', -22), H('crowd_gasp', 1.0, -20, 2), H('coin_clink', 3.0, -22)],
    'C31': [H('paper_slap', [0.5, 2.0], -18), H('wood_knocks', 4.0, -20, 1)],
    'C32': [H('whoosh', 0.5, -20), H('pop_sparkle', 2.0, -20)],
    'C33': [H('paper_slap', 1.0, -18), H('gavel', 4.0, -16)],
    'C34': [H('coin_pile', 0.5, -14), H('shine_chime', 3.0, -20, 2.5)],
    'C35': [H('pen_scratch', 1.5, -18, 2)],
    'C36': [B('amb_crowd', -26), H('footsteps', 2.0, -24, 3)],
    'C37': [H('wood_knocks', 1.0, -18, 1), H('key_pocket', 2.0, -22), H('paper_slap', 3.0, -20)],
    'C38': [H('paper_slap', 1.0, -18), H('gavel', 4.0, -14)],
    'C39': [H('boing', 3.0, -20), H('wood_knocks', 6.0, -22, 1)],
    'C40': [H('grille_slam', 3.0, -14), H('door_creak', 5.0, -20, 3), H('footsteps', 8.0, -24, 3)],
    'C41': [H('paper_slap', 2.0, -20), H('pen_scratch', 4.0, -20, 2)],
    'C42': [H('stamp_thud', 3.0, -10)],
    'C43': [B('amb_flags', -30), H('wood_knocks', 1.0, -22, 1)],
    'C44': [B('amb_crowd', -24), H('crowd_boo', 2.0, -22, 3), H('crowd_cheer', 5.0, -22, 3)],
    'C45': [H('paper_slap', 1.0, -18), H('pop_sparkle', 3.0, -20)],
    'C46': [B('clock_ticking', -26), H('whoosh', [0.3, 3.0], -20), H('coin_pile', 1.0, -18)],
    'C47': [H('vault_door', 1.0, -14), H('cash_register', 4.0, -18)],
    'C48': [H('paper_slap', 0.5, -22), H('coin_clink', seq(1.0, 6, 0.8), -22)],
    'C49': [H('key_pocket', 1.0, -14), H('lock_key', 4.0, -16), H('door_creak', 7.0, -20, 2)],
    'C50': [H('whoosh', 0.3, -22), H('pop_sparkle', 3.0, -22)],
    'C51': [B('clock_ticking', -22), H('paper_slap', 1.0, -22)],
    'C52': [H('chalk_scribble', 1.0, -16, 4)],
    'C53': [H('footsteps', 1.0, -22, 4), H('shine_chime', 6.0, -18, 2.5)],
    'C54': [H('whoosh', 1.0, -14), H('pop_sparkle', 1.4, -16)],
    'C55': [H('lock_key', [2.0, 3.5], -14), H('vault_door', 5.0, -16)],
    'C56': [B('amb_crowd', -26), H('wood_knocks', 2.0, -22, 1)],
    'C57': [H('whoosh', 0.5, -22), H('pop_sparkle', 3.0, -20)],
    'C58': [H('coin_clink', seq(0.5, 6, 0.25), -22), H('shine_chime', 3.0, -18, 2)],
    'C59': [B('amb_night', -32), H('pop_sparkle', 2.0, -22)],
    'C60': [H('whoosh', 0.0, -18), H('title_boom', 0.5, -14, 4)],
}
# the cutaway cards: a whoosh in, a sparkle or a paper slap on the card
CARD_SOUNDS = {'number': [('whoosh', 0.0, -20, 1.2), ('pop_sparkle', 0.35, -18, None)], 'headline': [('whoosh', 0.0, -20, 1.2), ('paper_slap', 0.4, -16, None)],
               'textcard': [('whoosh', 0.0, -22, 1.2), ('pen_scratch', 0.3, -22, 1.5)], 'timeline': [('whoosh', 0.0, -20, 1.2), ('pen_scratch', 0.3, -22, 2)],
               'profile': [('whoosh', 0.0, -20, 1.2), ('paper_slap', 0.4, -18, None)],
               'bars': [('whoosh', 0.0, -20, 1.2), ('pop_sparkle', 0.5, -20, None)], 'donut': [('whoosh', 0.0, -20, 1.2), ('pop_sparkle', 0.6, -20, None)]}

TRIM = json.loads((ROOT / 'sound/trim_cz.json').read_text()) if (ROOT / 'sound/trim_cz.json').exists() else {}
_cache = {}


def clip(name):
    if name not in _cache:
        x = decode(SFX / f'{name}.mp3')
        _cache[name] = x / max(1e-9, np.abs(x).max()) * 0.9
    return _cache[name]


def faded(x, a=0.01, b=0.15):
    x = x.copy()
    ia, ib = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR))
    x[:ia] *= np.linspace(0, 1, ia)
    x[len(x) - ib:] *= np.linspace(1, 0, ib)
    return x


def db(v):
    return 10 ** (v / 20)


# a short hit that would land on a spoken word moves into the next pause (within 1.2 s)
WORDS = json.loads((ROOT / 'src/episodes' / SLUG / 'words.json').read_text(encoding='utf-8'))
GAPS = [(a['e'], b['s']) for a, b in zip(WORDS, WORDS[1:]) if b['s'] - a['e'] >= 0.18] + [(WORDS[-1]['e'], 1e9)]
SPANS = np.array([(w['s'], w['e']) for w in WORDS])


def snap(t, dur):
    head = min(dur, 0.35)
    if not ((SPANS[:, 0] < t + head) & (SPANS[:, 1] > t)).any():
        return t, False
    for g0, g1 in GAPS:
        if g1 > t and g0 <= t + 1.2:
            return max(t, g0 + 0.03), True
    return t, False


voice = decode(pub / 'voice.wav')
total = len(voice)
tl = json.loads((ROOT / 'src/episodes' / SLUG / 'timeline.json').read_text())
fps = tl['fps']
sfx = np.zeros(total)
plan = ['# Sound plan: cz-binance', '', '| Shot | Starts | Length | What plays |', '|---|---|---|---|']
SNAPPED = [0]


def put(c, tt, g):
    s = int(tt * SR)
    if 0 <= s < total:
        sfx[s: s + len(c)] += (c * db(g))[: total - s]


for sh in tl['shots']:
    sid = sh['id']
    t0, t1 = sh['first'] / fps, (sh['first'] + sh['len']) / fps
    ev = EVENTS.get(sid)
    if not ev:
        continue
    desc = []
    tr = TRIM.get(sid, 0)
    for kind, name, times, g, ln in ev:
        g = g + tr
        if kind == 'bed':
            n = int((t1 - t0 + 0.8) * SR)
            b = clip(name)
            loop = np.tile(b, int(np.ceil(n / len(b))) + 1)[:n]
            loop = faded(loop, 0.5, 0.5) * db(g)
            s = max(0, int((t0 - 0.4) * SR))
            sfx[s: s + len(loop)] += loop[: total - s]
            desc.append(f'{name} (bed, {g} dB)')
        else:
            c = clip(name)
            if ln:
                c = faded(c[: int(ln * SR)], 0.005, 0.2)
            first = t0 + times[0] if times[0] >= 0 else t1 + times[0]
            if first > t1 - 0.2:  # the shot is shorter than this offset: play it just after the start instead
                times = [min(t, max(0.0, (t1 - t0) - 0.6)) for t in times]
                first = t0 + times[0]
            shift = 0.0
            if len(c) / SR <= 2.5:
                moved_to, moved = snap(first, len(c) / SR)
                shift = moved_to - first
                SNAPPED[0] += moved
            for t in times:
                put(c, (t0 + t if t >= 0 else t1 + t) + shift, g)
            desc.append(f'{name} @ {", ".join(f"{t:g}" for t in times)} s ({g} dB)')
    plan.append(f'| {sid} | {t0:.1f} s | {t1 - t0:.1f} s | ' + '; '.join(desc) + ' |')
for ins in tl.get('inserts', []):
    a = ins['a'] / fps
    for name, off, g, ln in CARD_SOUNDS.get(ins['kind'], []):
        c = clip(name)
        if ln:
            c = faded(c[: int(ln * SR)], 0.005, 0.2)
        put(c, a + off, g)
    plan.append(f'| card ({ins["kind"]}) | {a:.1f} s | {(ins["b"] - ins["a"]) / fps:.1f} s | whoosh + {CARD_SOUNDS.get(ins["kind"], [("-",)])[-1][0]} |')
(outd / 'sound-plan.md').write_text('\n'.join(plan) + '\n', encoding='utf-8')

# duck the effects under the voice (-9 dB while someone speaks, back up in the pauses), then lift and soft-limit
frame = int(0.02 * SR)
rms = np.sqrt(np.convolve(voice ** 2, np.ones(frame) / frame, mode='same'))
active = (rms > 10 ** (-42 / 20)).astype(float)
k = np.exp(-1 / (0.03 * SR))
r = np.exp(-1 / (0.30 * SR))
env = np.maximum(lfilter([1 - r], [1, -r], active), lfilter([1 - k], [1, -k], active))
sfx = sfx * (1 - env * (1 - 10 ** (-9 / 20))) * 10 ** (-3 / 20) * 10 ** (16.0 / 20)
sfx = np.tanh(sfx * 0.9) / 0.9
write_wav(pub / 'sfx.wav', sfx)

# ---------------------------------------------------------------- music: a calm pad (Am - F - C - G, 8 s a chord) and a slow bass
n = total
t = np.arange(n) / SR
chords = [(110.0, (220.0, 261.63, 329.63)), (87.31, (174.61, 220.0, 261.63)), (130.81, (261.63, 329.63, 392.0)), (98.0, (196.0, 246.94, 293.66))]
music = np.zeros(n)
CH = 8.0
for ci in range(int(n / SR / CH) + 1):
    root, notes = chords[ci % 4]
    s0 = int(ci * CH * SR)
    ln = int((CH + 1.5) * SR)
    x = np.arange(ln) / SR
    pad = sum(np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2.004 * x) + 0.2 * np.sin(2 * np.pi * f * 0.998 * x) for f in notes) / len(notes)
    pad *= np.minimum(1, x / 2.0) * np.minimum(1, (CH + 1.5 - x) / 2.0)
    bass = np.sin(2 * np.pi * root * x) * np.minimum(1, x / 0.6) * np.minimum(1, (CH + 1.5 - x) / 1.5) * 0.7
    seg = (pad * 0.5 + bass * 0.5)[: n - s0]
    music[s0: s0 + len(seg)] += seg
music *= np.minimum(1, t / 4.0) * np.minimum(1, (n / SR - t) / 6.0)
# a slow swell under the voice's pauses, so the music breathes: duck it -5 dB while someone speaks
kk = np.exp(-1 / (0.2 * SR))
rr = np.exp(-1 / (0.8 * SR))
env2 = np.maximum(lfilter([1 - rr], [1, -rr], active), lfilter([1 - kk], [1, -kk], active))
music = music * (1 - env2 * (1 - 10 ** (-5 / 20)))
write_wav(pub / 'music.wav', music, peak=0.5)

lv, lp = loudness(pub / 'voice.wav')
ls, sp = loudness(pub / 'sfx.wav')
lm, mp = loudness(pub / 'music.wav')
# set the music's mix volume so it sits about 18 LU under the voice
MUSIC_VOL = float(np.clip(10 ** ((lv - 18 - lm) / 20), 0.02, 1.0))
tl['audio'] = {'voice': f'{SLUG}/voice.wav', 'voiceVol': 1.0, 'sfx': f'{SLUG}/sfx.wav', 'sfxVol': 0.8, 'music': f'{SLUG}/music.wav', 'musicVol': round(MUSIC_VOL, 3)}
(ROOT / 'src/episodes' / SLUG / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False), encoding='utf-8')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pub / 'voice.wav'), '-i', str(pub / 'sfx.wav'), '-i', str(pub / 'music.wav'), '-filter_complex',
                f'[1:a]volume=0.8[s];[2:a]volume={MUSIC_VOL:.3f}[m];[0:a][s][m]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11', '-ac', '2', '-b:a', '160k',
                str(outd / 'preview-mix.mp3')], check=True)
print(f'voice {lv:.1f} LUFS; effects {ls:.1f} LUFS (peak {sp:.1f}); music {lm:.1f} LUFS, mix volume {MUSIC_VOL:.2f}; {SNAPPED[0]} hits moved off spoken words into pauses; {len(tl.get("inserts", []))} cards with sound')
print(f'preview: out/{SLUG}/preview-mix.mp3 ({total / SR / 60:.2f} min)')
