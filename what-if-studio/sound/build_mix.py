"""Place the downloaded sound effects on the shots of the long Morgan episode and build the stems.

Run from the studio folder:  python sound/build_mix.py
Reads   src/episodes/morgan-full/timeline.json (where every shot starts and ends), sfx/*.mp3, narration/*.mp3
Writes  public/morgan-full/voice.wav (the three narration parts, joined), public/morgan-full/sfx.wav (every effect
        and bed on its shot), out/morgan-full/sound-plan.md (what plays where), out/morgan-full/preview-mix.mp3
Offsets are seconds from the start of the shot (a negative offset counts back from the shot's end).
"""
import json, pathlib, subprocess, sys

import numpy as np

sys.path.insert(0, str(pathlib.Path.home() / '.claude/skills/what-if-animation/scripts'))
from wi import SR, decode, write_wav, loudness  # noqa: E402

ROOT = pathlib.Path.cwd()
SLUG = 'morgan-full'
SFX = ROOT / 'sfx'
NARR = ROOT.parent / 'narration'
pub = ROOT / 'public' / SLUG
pub.mkdir(parents=True, exist_ok=True)
outd = ROOT / 'out' / SLUG
outd.mkdir(parents=True, exist_ok=True)


def H(name, times, db, ln=None):
    return ('hit', name, times if isinstance(times, list) else [times], db, ln)


def B(name, db):
    return ('bed', name, None, db, None)


def seq(start, n, step):
    return [round(start + i * step, 3) for i in range(n)]


EVENTS = {
    'B01': [B('amb_crowd', -24), H('bell_toll', 0.5, -22, 5)],
    'S2': [B('amb_crowd', -24), H('grille_slam', 1.0, -14)],
    'B03': [B('amb_library', -30), H('phone_ring', [1.5, 5.5], -12, 3.2)],
    'S3': [B('amb_library', -28), H('card_flick', [0.6, 1.4, 2.4, 4.0], -16)],
    'S1': [H('whoosh', 0.0, -18), H('title_boom', 0.8, -12, 4), B('amb_crowd', -28)],
    'B06': [B('amb_birds', -30)],
    'B07': [B('amb_library', -30), H('pen_scratch', 1.0, -18), H('paper_slap', 5.0, -22)],
    'B08': [B('amb_sea', -26), H('ship_horn', 1.0, -16, 5), H('footsteps', 6.0, -24, 3)],
    'B09': [H('coin_clink', [1.0, 2.5, 8.0], -14), H('coin_pile', 5.0, -16)],
    'B10': [H('whoosh', 0.0, -20), H('pop_sparkle', [0.4, 0.9, 1.4], -14)],
    'B11': [B('amb_classroom', -28), H('chalk_scribble', 2.0, -20)],
    'B12': [H('pen_scratch', [0.5, 2.5, 4.5], -20, 1.5), H('stamp_thud', [8.0, 9.5], -16)],
    'B13': [B('amb_crowd', -26), H('wood_knocks', 8.0, -18, 1.5)],
    'B14': [H('stamp_thud', 0.4, -12), H('pen_scratch', 3.0, -20, 1.5)],
    'B15': [H('lock_key', 0.4, -18, 2), H('shine_chime', 1.8, -18, 2)],
    'B16': [H('electric_crackle', [0.5, 2.5, 5.0], -14), B('amb_mill', -36)],
    'B17': [H('plug_in', 1.5, -12), H('shine_chime', 4.0, -18, 2.5)],
    'B18': [H('electric_crackle', 1.0, -20), H('shine_chime', 0.3, -18, 2.5)],
    'B19': [H('vault_door', 0.3, -14), H('coin_clink', seq(3.0, 4, 1.5), -20)],
    'B20': [H('whoosh', [0.2, 1.2], -18), H('paper_slap', 2.5, -20)],
    'B21': [B('clock_ticking', -22)],
    'B22': [B('amb_sea', -28), H('ship_horn', 6.0, -24, 4)],
    'B23': [B('amb_sea', -28), H('pen_scratch', 0.8, -18, 2), H('ship_horn', 6.0, -20, 4)],
    'B24': [H('paper_slap', [0.5, 2.0], -14), H('crowd_cheer', 3.5, -22, 3), H('crowd_boo', 6.0, -22, 3)],
    'B25': [B('amb_mill', -24), H('grille_slam', 3.0, -24)],
    'B26': [H('wood_knocks', 2.0, -22, 1), H('shine_chime', 4.0, -20, 2.5)],
    'B27': [H('cash_register', 1.0, -14), B('amb_mill', -28)],
    'B28': [H('stamp_thud', [0.5, 1.2, 2.0, 2.8], -12)],
    'B29': [H('wood_knocks', [1.5, 4.0], -18, 1)],
    'B30': [H('wood_knocks', 0.3, -16, 5)],
    'B31': [H('gavel', 1.4, -12), H('gavel', 5.0, -14)],
    'B32': [B('amb_wind', -22)],
    'B33': [B('amb_crowd', -30), H('stamp_thud', 4.5, -16)],
    'B34': [H('door_creak', 0.5, -16, 2.5), H('whoosh', 0.7, -22)],
    'B35': [H('footsteps', 0.5, -18, 6), B('amb_library', -32)],
    'B36': [B('amb_library', -28)],
    'B37': [H('pop_sparkle', seq(0.4, 6, 0.3), -18)],
    'B38': [H('door_creak', 0.3, -16, 3), B('amb_library', -34)],
    'B39': [B('amb_crowd', -24)],
    'B40': [H('coin_pile', 0.8, -14), H('paper_slap', 2.0, -18)],
    'B41': [H('falling_whistle', 0.5, -16), H('crowd_gasp', 2.5, -20)],
    'B42': [B('amb_classroom', -26), H('coin_clink', 3.0, -20)],
    'B43': [H('vault_door', 0.4, -16), H('coin_clink', 2.5, -20), H('boing', 3.0, -24)],
    'B44': [H('grille_slam', 0.6, -12), B('amb_crowd', -24), H('crowd_gasp', 1.2, -22)],
    'B45': [H('dominoes', 0.2, -14, 6), H('wood_knocks', 1.6, -20, 1)],
    'S4': [H('shine_chime', 0.5, -18, 2), H('grille_slam', 0.6, -14)],
    'B47': [B('amb_trading', -24), H('bell_toll', 0.3, -24, 3), H('telegraph', 2.0, -26)],
    'S5': [H('footsteps', 0.2, -18, 4), B('amb_library', -32), H('door_creak', 0.0, -24, 2)],
    'S6': [H('lock_key', 0.3, -12)],
    'S7': [H('key_pocket', 0.6, -16)],
    'B50': [B('clock_ticking', -22), H('card_flick', [1.0, 3.0], -20)],
    'S8': [H('pen_scratch', 0.3, -16, 2), H('stamp_thud', [0.8, 0.93, 1.07], -20)],
    'S9': [B('amb_birds', -28), B('amb_library', -34)],
    'B52': [H('telegraph', 0.5, -16, 3), H('stamp_thud', 2.5, -14)],
    'S10': [B('amb_birds', -30), H('bell_toll', 1.0, -26, 5), H('shine_chime', 0.5, -22, 2)],
    'B54': [H('title_boom', 0.5, -18, 3), H('footsteps', 3.0, -14, 2)],
    'B55': [H('fire_hose', 0.5, -16, 5)],
    'B56': [H('bottle_smash', 1.0, -12), H('crowd_cheer', 1.5, -20, 3), H('ship_horn', 5.0, -22, 4)],
    'B57': [H('pop_sparkle', [0.3, 1.2, 2.0, 3.2], -20)],
    'B58': [B('clock_ticking', -22), H('train_whistle', 3.0, -24, 3), H('stamp_thud', 0.5, -16)],
    'B59': [B('amb_crowd', -28), H('ship_horn', 2.0, -26, 4)],
    'B60': [H('paper_slap', 0.8, -20, 1), H('whoosh', 0.7, -22)],
    'B61': [H('train_whistle', 0.3, -16, 8), B('amb_night', -24)],
    'B62': [H('stamp_thud', 0.3, -12), H('stamp_thud', 1.0, -10)],
    'B63': [B('amb_crowd', -30), H('gavel', 2.0, -16)],
    'B64': [H('shine_chime', 0.5, -18), B('amb_library', -34)],
    'B65': [H('whoosh', seq(0.3, 4, 0.6), -22)],
    'B66': [H('bell_toll', 0.3, -14, 10), B('amb_flags', -26)],
    'B67': [H('pop_sparkle', seq(0.3, 5, 0.27), -18)],
    'B68': [B('amb_crowd', -32)],
    'B69': [H('pop_sparkle', seq(0.2, 12, 0.1), -24)],
    'S11': [H('pop_sparkle', seq(0.3, 7, 0.12), -24), H('shine_chime', 4.0, -20, 2)],
    'S12': [H('pen_scratch', 0.2, -24, 3), H('shine_chime', 2.5, -18, 2)],
    'B72': [H('coin_clink', 1.0, -16), H('pen_scratch', 3.0, -20, 2)],
    'B73': [B('amb_night', -30)],
    'B74': [H('lamp_off', 1.0, -12)],
    'B75': [H('door_creak', 0.3, -18, 3), H('footsteps', 2.0, -24, 4), B('amb_crowd', -34)],
    'B76': [H('coin_spin', 0.5, -16), H('boing', 2.0, -18)],
}

TRIM = json.loads((ROOT / 'sound/trim.json').read_text()) if (ROOT / 'sound/trim.json').exists() else {}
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


# Whisper word times: a short hit that would land on a spoken word moves into the next pause (within 1.2 s), so it
# never covers the word it illustrates. Beds and long clips stay where they are; the ducking handles those.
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


# ---------------------------------------------------------------- the voice: three parts, 0.6 s apart
off = json.loads((NARR / 'part_offsets.json').read_text())
parts = [decode(NARR / f'narration-part{n}.mp3') for n in (1, 2, 3)]
total = int((off['total'] + 3.0) * SR)
voice = np.zeros(total)
for o, p in zip(off['offsets'], parts):
    s = int(o * SR)
    voice[s: s + len(p)] += p
write_wav(pub / 'voice.wav', voice, peak=0.89)

# ---------------------------------------------------------------- the effects, on every shot
tl = json.loads((ROOT / 'src/episodes' / SLUG / 'timeline.json').read_text())
fps = tl['fps']
sfx = np.zeros(total)
plan = ['# Sound plan: morgan-full', '', '| Shot | Starts | Length | What plays |', '|---|---|---|---|']
unused = []
SNAPPED = [0]
for seg in tl['segments']:
    sid = seg['shot']
    t0, t1 = seg['a'] / fps, seg['b'] / fps
    ev = EVENTS.get(sid)
    if not ev:
        unused.append(sid)
        continue
    desc = []
    tr = TRIM.get(sid, 0)
    for kind, name, times, g, ln in ev:
        g = g + tr
        if kind == 'bed':
            n = int((t1 - t0 + 0.8) * SR)
            b = clip(name)
            reps = int(np.ceil(n / len(b))) + 1
            loop = np.tile(b, reps)[:n]
            loop = faded(loop, 0.5, 0.5) * db(g)
            s = max(0, int((t0 - 0.4) * SR))
            sfx[s: s + len(loop)] += loop[: total - s]
            desc.append(f'{name} (bed, {g} dB)')
        else:
            c = clip(name)
            if ln:
                c = faded(c[: int(ln * SR)], 0.005, 0.2)
            c = c * db(g)
            # a run of hits moves as one block (snap the first, shift the rest by the same amount) so its rhythm survives
            first = t0 + times[0] if times[0] >= 0 else t1 + times[0]
            shift = 0.0
            if len(c) / SR <= 2.5:
                moved_to, moved = snap(first, len(c) / SR)
                shift = moved_to - first
                SNAPPED[0] += moved
            for t in times:
                tt = (t0 + t if t >= 0 else t1 + t) + shift
                s = int(tt * SR)
                if s < total:
                    sfx[s: s + len(c)] += c[: total - s]
            desc.append(f'{name} @ {", ".join(f"{t:g}" for t in times)} s ({g} dB)')
    plan.append(f'| {sid} | {t0:.1f} s | {t1 - t0:.1f} s | ' + '; '.join(desc) + ' |')
(outd / 'sound-plan.md').write_text('\n'.join(plan) + '\n', encoding='utf-8')
# duck the effects under the voice: -9 dB while someone is speaking, back up in the pauses (attack 30 ms, release 300 ms)
frame = int(0.02 * SR)
rms = np.sqrt(np.convolve(voice ** 2, np.ones(frame) / frame, mode='same'))
active = (rms > 10 ** (-42 / 20)).astype(float)
k = np.exp(-1 / (0.03 * SR))
r = np.exp(-1 / (0.30 * SR))
from scipy.signal import lfilter  # noqa: E402

env = np.maximum(lfilter([1 - r], [1, -r], active), lfilter([1 - k], [1, -k], active))
sfx = sfx * (1 - env * (1 - 10 ** (-9 / 20)))
sfx = sfx * 10 ** (-3 / 20)
GLOBAL_DB = 16.0  # a fixed lift for the whole effects stem; per-shot trims in sound/trim.json do the balancing
sfx = sfx * 10 ** (GLOBAL_DB / 20)
sfx = np.tanh(sfx * 0.9) / 0.9  # a soft ceiling so a loud hit can't clip
write_wav(pub / 'sfx.wav', sfx)

lv, lp = loudness(pub / 'voice.wav')
ls, sp = loudness(pub / 'sfx.wav')
print(f'voice {lv:.1f} LUFS (peak {lp:.1f}); effects stem {ls:.1f} LUFS (peak {sp:.1f}); {len(tl["segments"]) - len(unused)} of {len(tl["segments"])} shots have sound; no sound on: {unused}; {SNAPPED[0]} hits moved off spoken words into pauses')
print(f'total {total / SR / 60:.2f} min')
