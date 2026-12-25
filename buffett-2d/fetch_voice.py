"""python fetch_voice.py <file with the two vidIQ results>  ->  audio/line_XX.mp3 (one per line) and audio/vo_CC.mp3 (one per chapter)"""
import concurrent.futures as cf, json, os, re, subprocess, sys, urllib.request
raw = open(sys.argv[1], encoding='utf8').read()
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'))
L = json.load(open('lines.json', encoding='utf8'))
U = []
for job in ('job_4f3f7c72-d8a8-44fa-a258-b894b2c53943', 'job_571d84ea-cc95-4ab4-8f79-c53a7362ec11'):
    s = next(s for s in re.split(r'(?=\{"mcpJobId":")', raw.replace('\\"', '"')) if s.startswith('{"mcpJobId":"' + job) and '"status":"completed"' in s)
    U += re.findall(r'"index":\d+,"audioUrl":"(https://assets\.vidiq\.com/[^"]+)","charCount":(\d+),"startSeconds":[\d.]+,"durationSeconds":([\d.]+)', s)
assert len(U) == len(L) == 80, (len(U), len(L))
for u, l in zip(U, L):
    assert int(u[1]) == len(l['text']), l
    l['dur'] = float(u[2])


def get(i):
    b = urllib.request.urlopen(urllib.request.Request(U[i][0], headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
    open(f'line_{i + 1:02d}.mp3', 'wb').write(b)
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'line_{i + 1:02d}.mp3']))
    assert abs(d - L[i]['dur']) < .1, (i, d, L[i]['dur'])


with cf.ThreadPoolExecutor(6) as x:
    list(x.map(get, range(80)))
json.dump(L, open('lines.json', 'w', encoding='utf8'), indent=0, ensure_ascii=False)
for c in range(1, 17):
    f = [f'line_{i + 1:02d}.mp3' for i, l in enumerate(L) if l['ch'] == c]
    a = sum((['-i', x] for x in f), [])
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', *a, '-filter_complex', ''.join(f'[{i}:a]' for i in range(len(f))) + f'concat=n={len(f)}:v=0:a=1', '-b:a', '192k', f'vo_{c:02d}.mp3'])
print('80 pieces,', round(sum(l['dur'] for l in L), 1), 's')
