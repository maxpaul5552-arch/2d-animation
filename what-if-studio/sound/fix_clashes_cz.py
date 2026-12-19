"""Lower the effects on shots where they come within 3 dB of the voice (Binance episode), and rebuild; repeats a few rounds."""
import json, pathlib, re, subprocess, sys
root = pathlib.Path.cwd()
trim_p = root / 'sound/trim_cz.json'
trim = json.loads(trim_p.read_text()) if trim_p.exists() else {}
skill = pathlib.Path.home() / '.claude/skills/what-if-animation/scripts'
for rnd in range(4):
    subprocess.run([sys.executable, 'sound/build_mix_cz.py'], check=True, capture_output=True)
    out = subprocess.run([sys.executable, str(skill / 'mixcheck.py'), 'cz-binance'], capture_output=True, text=True).stdout
    worst = {}
    for m in re.finditer(r"\(([\d.]+), '(\w+)', '(sfx|music)', np\.float64\((-?[\d.]+)\)\)", out):
        sid, over = m.group(2), float(m.group(4))
        worst[sid] = max(worst.get(sid, -99), over)
    print(f'round {rnd}: {out.splitlines()[0][:70]}; shots over -3 dB: {len(worst)}')
    if not worst:
        break
    for sid, over in worst.items():
        if sid != '?':
            trim[sid] = round(trim.get(sid, 0) - (over + 4.5), 1)
    trim_p.write_text(json.dumps(trim, indent=1))
print('trims:', dict(sorted(trim.items(), key=lambda kv: kv[1])[:10]))
