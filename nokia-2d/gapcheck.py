"""Re-listen to short stretches and put the missing word times back: python gapcheck.py"""
import json, subprocess, os, tempfile, warnings, torch, whisper, sfx
warnings.filterwarnings('ignore'); torch.set_num_threads(4)
m = whisper.load_model('base.en')
for n in (5, 8, 12):
    f = f'audio/words_{n:02d}.json'; w = json.load(open(f))
    g = max(range(len(w) - 1), key=lambda i: w[i + 1][1] - w[i][1])
    a, b = w[g][1] - .1, w[g + 1][1] + 1.5
    t = os.path.join(tempfile.gettempdir(), 'gap.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', f'audio/vo_{n:02d}.mp3', '-ar', '16000', '-ac', '1', t])
    r = m.transcribe(t, language='en', word_timestamps=True)
    print(n, round(a, 1), round(b, 1), r['text'], flush=True)
    new = [[x['word'].strip(), round(a + float(x['start']), 2), round(a + float(x['end']), 2)] for s in r['segments'] for x in s['words']]
    new = [x for x in new if w[g][1] + .15 < x[1] < w[g + 1][1] - .1]
    json.dump(w[:g + 1] + new + w[g + 1:], open(f, 'w'))
