"""Convert every generated clip and image to ONE format, so the renderer treats them all the same.

python sound/convert_assets.py                 (from the studio folder)
Reads   gen/raw/<id>.mp4|.mov|.webm   and   gen/raw/<id>.png|.jpg|.jpeg|.webp     (id = c01..c20, i01..i30 from gen/plan.json)
Writes  public/morgan-full/assets/<id>.mp4   1920x1080, 30 fps, H.264, yuv420p, no audio, at most 8 s, cropped to fill
        public/morgan-full/assets/<id>.png   1920x1080, cropped to fill
        gen/manifest.json                    what was converted, its length, and what is still missing
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path.cwd()
RAW, OUT = ROOT / 'gen' / 'raw', ROOT / 'public' / 'morgan-full' / 'assets'
OUT.mkdir(parents=True, exist_ok=True)
plan = json.loads((ROOT / 'gen' / 'plan.json').read_text(encoding='utf-8'))['items']
VF = 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1'
man, missing = [], []
for it in plan:
    hits = sorted([p for p in RAW.glob(it['id'] + '.*')])
    if not hits:
        missing.append(it['id'])
        continue
    src = hits[0]
    if it['kind'] == 'clip':
        dst = OUT / f"{it['id']}.mp4"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-t', '8', '-an', '-vf', VF + ',fps=30', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(dst)], check=True)
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(dst)], capture_output=True, text=True).stdout or 0)
    else:
        dst = OUT / f"{it['id']}.png"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vf', VF, '-frames:v', '1', str(dst)], check=True)
        d = 0
    man.append({'id': it['id'], 'beat': it['beat'], 'kind': it['kind'], 'file': f"morgan-full/assets/{dst.name}", 'seconds': round(d, 2)})
(ROOT / 'gen' / 'manifest.json').write_text(json.dumps({'converted': man, 'missing': missing}, indent=1))
print(f'{len(man)} converted, {len(missing)} missing: {missing}')
