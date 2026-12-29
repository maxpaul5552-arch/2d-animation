"""python gate.py my-episode-2d  ->  a new episode may only be rendered once repeatcheck.py says OK (film.py calls this too).
The result is kept in <episode>/out/check.ok until the episode changes, so the parts do not check again."""
import hashlib, os, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
FINISHED = ('nokia-2d', 'nvidia-2d', 'buffett-2d')      # made before the gate; never add a new episode here


def state(ep):
    h = hashlib.sha256()
    for d in (ep, os.path.join(ep, 'scenes'), os.path.join(ep, 'audio')):
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith(('.py', '.txt', '.json', '.tsv', '.jpg')):
                h.update(f.encode() + open(os.path.join(d, f), 'rb').read())
    return h.update(open(os.path.join(ROOT, 'repeatcheck.py'), 'rb').read()) or h.hexdigest()


def require(ep):
    ep = os.path.join(ROOT, os.path.basename(os.path.abspath(ep)))
    name, ok = os.path.basename(ep), os.path.join(ep, 'out', 'check.ok')
    if name in FINISHED:
        return
    if os.environ.get('SKIP_REPEATCHECK') == '1':       # only when the user accepts the exception
        return print(f'WARNING: {name} rendered without the check')
    now = state(ep)
    if os.path.exists(ok) and open(ok).read() == now:
        return
    if subprocess.run([sys.executable, os.path.join(ROOT, 'repeatcheck.py'), name]).returncode:
        sys.exit(f'{name}: render refused, correct the points above first')
    os.makedirs(os.path.dirname(ok), exist_ok=True)
    open(ok, 'w').write(now)


if __name__ == '__main__':
    require(sys.argv[1])
