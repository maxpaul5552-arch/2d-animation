"""Re-sync the whole long Morgan episode to its narration with Whisper. Rerun it whenever the voice changes.

Run from the studio folder:  python sound/sync_all.py [--model base.en]
1. joins narration/narration-part{1,2,3}.mp3 (0.6 s apart) into public/morgan-full/voice.wav
2. runs Whisper (local) on the joined track and matches its words to the script (narration/all.txt), so every script
   word gets a start and end time: src/episodes/morgan-full/words.json
3. moves every shot cut onto the first word of its beat (../beats.json) and re-plans the timeline (plan.py)
4. rebuilds the effects on the new timings (short hits snap into speech pauses), lowers any that crowd the voice
   (fix_clashes.py), and renders out/morgan-full/preview-mix.mp3
"""
import difflib, json, pathlib, re, subprocess, sys

import numpy as np

SKILL = pathlib.Path.home() / '.claude/skills/what-if-animation/scripts'
sys.path.insert(0, str(SKILL))
from wi import SR, decode, write_wav  # noqa: E402

ROOT = pathlib.Path.cwd()
SLUG = 'morgan-full'
NARR = ROOT.parent / 'narration'
EP = ROOT / 'src/episodes' / SLUG
PUB = ROOT / 'public' / SLUG
GAP = 0.6
MODEL = sys.argv[sys.argv.index('--model') + 1] if '--model' in sys.argv else 'base.en'
BUILT = {2: ['S2'], 4: ['S3'], 5: ['S1'], 46: ['S4'], 48: ['S5'], 49: ['S6', 'S7'], 51: ['S8', 'S9'], 53: ['S10'], 70: ['S11'], 71: ['S12']}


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


# 1 ---------------------------------------------------------------- the joined voice track
parts = [decode(NARR / f'narration-part{n}.mp3') for n in (1, 2, 3)]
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
print(f'1. joined voice: {total / 60:.2f} min')

# 2 ---------------------------------------------------------------- Whisper word times on the joined track
import whisper  # noqa: E402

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
beats = json.loads((ROOT.parent / 'beats.json').read_text(encoding='utf-8'))
ep = json.loads((EP / 'episode.json').read_text(encoding='utf-8'))
starts, i = {}, 0
for n, b in enumerate(beats, 1):
    starts[n] = i
    i += len(tokens(b['narr']))
if i != len(words):
    raise SystemExit(f'beats.json has {i} words but the script has {len(words)}: regenerate beats.json from the script first')
edit = []
for n in range(1, len(beats) + 1):
    ids = BUILT.get(n, [f'B{n:02d}'])
    end_i = starts[n + 1] if n + 1 in starts else len(words)
    a = words[starts[n]]['s']
    b = words[end_i - 1]['e'] if end_i > starts[n] else a
    for j, sid in enumerate(ids):
        tt = a + (b - a) * j / len(ids)
        edit.append({'shot': sid, 'at': 's:0' if n == 1 else f's:{max(0, tt - 0.07):.2f}'})
ep['edit'] = edit
(EP / 'episode.json').write_text(json.dumps(ep, indent=1, ensure_ascii=False), encoding='utf-8')
res = subprocess.run([sys.executable, str(SKILL / 'plan.py'), SLUG], capture_output=True, text=True)
print('3. ' + ' | '.join(res.stdout.splitlines()[:2]))
tl = json.loads((EP / 'timeline.json').read_text())
tl['audio'].update({'voiceVol': 1.0, 'sfxVol': 0.8})
(EP / 'timeline.json').write_text(json.dumps(tl, indent=1))

# 4 ---------------------------------------------------------------- effects, clash check, preview
res = subprocess.run([sys.executable, 'sound/fix_clashes.py'], capture_output=True, text=True)
print('4. ' + ' | '.join(res.stdout.strip().splitlines()))
res = subprocess.run([sys.executable, 'sound/build_mix.py'], capture_output=True, text=True)
print('   ' + res.stdout.strip().splitlines()[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(PUB / 'voice.wav'), '-i', str(PUB / 'sfx.wav'), '-filter_complex',
                '[1:a]volume=0.8[s];[0:a][s]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11', '-ac', '2', '-b:a', '160k',
                str(ROOT / 'out' / SLUG / 'preview-mix.mp3')], check=True)
print('   preview: out/morgan-full/preview-mix.mp3')
