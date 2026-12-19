"""Sync the Binance episode to its narration with Whisper. Rerun it whenever the voice changes.

Run from the studio folder:  python sound/sync_cz.py [--model base.en] [--reuse]
1. joins narration-cz/narration-part{1,2}.mp3 (0.6 s apart) into public/cz-binance/voice.wav
2. runs Whisper (local) on the joined track and matches its words to the script (narration-cz/all.txt), so every script
   word gets a start and end time: src/episodes/cz-binance/words.json
3. puts every shot cut on the first word of its beat (cz-beats.json) and writes src/episodes/cz-binance/timeline.json
"""
import difflib, json, pathlib, re, subprocess, sys

import numpy as np

SKILL = pathlib.Path.home() / '.claude/skills/what-if-animation/scripts'
sys.path.insert(0, str(SKILL))
from wi import SR, decode, write_wav  # noqa: E402

ROOT = pathlib.Path.cwd()
SLUG = 'cz-binance'
NARR = ROOT.parent / 'narration-cz'
EP = ROOT / 'src/episodes' / SLUG
PUB = ROOT / 'public' / SLUG
GAP = 0.6
FPS = 30
TAIL = 2.5
MODEL = sys.argv[sys.argv.index('--model') + 1] if '--model' in sys.argv else 'base.en'


def norm(w):
    return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


def tokens(text):
    out = []
    for tok in text.split():
        core = re.sub(r"^[^\w'’$]+|[^\w'’$]+$", '', tok)
        if not core:
            if out:
                out[-1]['p'] += tok
            continue
        out.append({'w': core, 'p': tok[tok.index(core[0]) + len(core):]})
    return out


def align(toks, heard):
    sm = difflib.SequenceMatcher(None, [norm(t['w']) for t in toks], [norm(h[0]) for h in heard], autojunk=False)
    hit = 0
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            toks[a + k]['s'], toks[a + k]['e'] = heard[b + k][1], heard[b + k][2]
            hit += 1
    known = [i for i, t in enumerate(toks) if 's' in t]
    end = heard[-1][2]
    for i, t in enumerate(toks):
        if 's' in t:
            continue
        lo = max((j for j in known if j < i), default=None)
        hi = min((j for j in known if j > i), default=None)
        t0 = toks[lo]['e'] if lo is not None else 0.0
        t1 = toks[hi]['s'] if hi is not None else end
        span = [k for k in range(lo + 1 if lo is not None else 0, hi if hi is not None else len(toks)) if 's' not in toks[k]]
        j = span.index(i)
        step = (t1 - t0) / len(span)
        t['s'], t['e'] = t0 + j * step, t0 + (j + 1) * step
    return hit


REUSE = '--reuse' in sys.argv  # keep the last Whisper result: rebuild the timeline only
if REUSE:
    words = json.loads((EP / 'words.json').read_text(encoding='utf-8'))
    print(f'1-2. reusing {len(words)} word times')
else:
    # 1 ---------------------------------------------------------------- the joined voice track
    parts = [decode(NARR / f'narration-part{n}.mp3') for n in (1, 2)]
    offsets, t = [], 0.0
    for p in parts:
        offsets.append(round(t, 3))
        t += len(p) / SR + GAP
    total = t - GAP
    (NARR / 'part_offsets.json').write_text(json.dumps({'offsets': offsets, 'gap': GAP, 'total': round(total, 3)}))
    voice = np.zeros(int((total + 3.0) * SR))
    for o, p in zip(offsets, parts):
        s = int(o * SR)
        voice[s: s + len(p)] += p
    PUB.mkdir(parents=True, exist_ok=True)
    write_wav(PUB / 'voice.wav', voice, peak=0.89)
    print(f'1. joined voice: {total / 60:.2f} min ({total:.1f} s)')

    # 2 ---------------------------------------------------------------- Whisper word times on the joined track
    import whisper  # noqa: E402

    (ROOT / 'out' / SLUG).mkdir(parents=True, exist_ok=True)
    wav16 = ROOT / 'out' / SLUG / 'voice16k.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(PUB / 'voice.wav'), '-ac', '1', '-ar', '16000', str(wav16)], check=True)
    r = whisper.load_model(MODEL).transcribe(str(wav16), word_timestamps=True, language='en', condition_on_previous_text=False)
    heard = [(w['word'].strip(), float(w['start']), float(w['end'])) for seg in r['segments'] for w in seg['words']]
    toks = tokens((NARR / 'all.txt').read_text(encoding='utf-8'))
    hit = align(toks, heard)
    words = [{'w': t['w'], 's': round(t['s'], 3), 'e': round(t['e'], 3), 'p': t['p']} for t in toks]
    (EP / 'words.json').write_text(json.dumps(words, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'2. Whisper ({MODEL}): {len(heard)} words heard, {hit} of {len(toks)} script words matched directly ({100 * hit / len(toks):.1f}%)')


# 3 ---------------------------------------------------------------- shot cuts on the first word of each beat
beats = json.loads((ROOT.parent / 'cz-beats.json').read_text(encoding='utf-8'))
ep = json.loads((EP / 'episode.json').read_text(encoding='utf-8'))
starts, i = [], 0
for b in beats:
    starts.append(i)
    i += len(tokens(b['narr']))
if i != len(words):
    raise SystemExit(f'cz-beats.json has {i} words but the script has {len(words)}: regenerate the beats from the script first')
voice_end = words[-1]['e']
total_s = voice_end + TAIL
begin = [0.0] + [max(0.0, words[starts[k]]['s'] - 0.07) for k in range(1, len(beats))]
begin.append(total_s)
segs, shots, fcur = [], [], 0
for k, b in enumerate(beats):
    sid = ep['shots'][k]['id']
    a = fcur
    e = round(begin[k + 1] * FPS) if k + 1 < len(beats) else round(total_s * FPS)
    e = max(e, a + 15)
    ln = e - a
    segs.append({'shot': sid, 'a': a, 'b': e, 't0': 0, 't1': ln, 'line': b['narr'][:160]})
    shots.append({'id': sid, 'size': ep['shots'][k]['size'], 'key': min(30, ln - 1), 'len': ln, 'first': a, 'line': b['narr'][:160], 'note': ep['shots'][k]['note']})
    fcur = e
tl = {'slug': SLUG, 'title': 'THE MAN WHO BUILT BINANCE', 'fps': FPS, 'total': fcur, 'segments': segs, 'shots': shots, 'fx': [], 'inserts': [], 'texts': [],
      'audio': {'voice': f'{SLUG}/voice.wav', 'voiceVol': 1.0}}
(EP / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False), encoding='utf-8')
lens = [s['len'] / FPS for s in shots]
cuts_min = len(shots) / (total_s / 60)
print(f'3. {len(shots)} shots, {fcur} frames ({fcur / FPS:.1f} s), {cuts_min:.1f} cuts a minute; shot length: shortest {min(lens):.1f} s, longest {max(lens):.1f} s, over 6 s: {sum(1 for x in lens if x > 6)}')
