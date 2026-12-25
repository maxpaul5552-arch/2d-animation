"""Word timings for the narration parts given on the command line -> audio/words_XX.json, with a check against the script."""
import difflib, json, os, re, sys
import torch, whisper
torch.set_num_threads(3)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'))
L = json.load(open('lines.json', encoding='utf-8'))
P = [' '.join(l['text'] for l in L if l['ch'] == c) for c in range(1, 17)]
m = whisper.load_model('base.en')
n = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace('\n', ' ').replace('—', ' ').replace('-', ' ')).split()
for i in map(int, sys.argv[1:]):
    r = m.transcribe(f'vo_{i:02d}.mp3', word_timestamps=True, language='en')
    w = [[x['word'].strip(), round(float(x['start']), 2), round(float(x['end']), 2)] for s in r['segments'] for x in s['words']]
    json.dump(w, open(f'words_{i:02d}.json', 'w'))
    a, b = n(P[i - 1]), n(r['text'])
    d = [(' '.join(a[p:q]), ' '.join(b[u:v])) for t, p, q, u, v in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if t != 'equal']
    print(f'{i:02d} last word {w[-1][2]} diffs {d}', flush=True)
