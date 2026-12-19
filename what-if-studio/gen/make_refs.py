"""Tie every generated clip and image to one of our own stills, and rewrite the prompts to say so.

python gen/make_refs.py   (from the studio folder)
For each item in gen/plan.json: copies the matching storyboard still to gen/refs/<id>-<shot>.jpg (1280x720, the picture to
upload as the first frame of a clip, or as the style reference of an image) and rewrites the prompt around it.
"""
import json, pathlib, subprocess

root = pathlib.Path('.')
plan = json.loads((root / 'gen/plan.json').read_text(encoding='utf-8'))
BUILT = {2: 'S2', 4: 'S3', 5: 'S1', 46: 'S4', 48: 'S5', 49: 'S6', 51: 'S9', 53: 'S10', 70: 'S11', 71: 'S12'}
LOOK = (
    'LOOK GUIDE (keep identical in every clip and image): flat 2D animated cartoon, thick dark navy outlines, flat colour fills with one soft shadow side, '
    'warm rim light on edges facing the light. Palette: dusk sky from purple to orange, warm yellow lamp light, dark teal and plum shadows, muted stone and wood. '
    'Main banker: elderly man, slicked white hair, big white moustache, round red nose, charcoal suit, white shirt, red tie. '
    'Other bankers: dark suits, simple round faces, some in top hats or bowlers. Crowds are dark silhouettes in long coats. Round-headed, simple faces with dot eyes. '
    'No text, no logos, no real people, no speech, no photorealism. 16:9. '
)
(root / 'gen/refs').mkdir(exist_ok=True)
missing = []
rows = []
for it in plan['items']:
    sid = BUILT.get(it['beat'], f"B{it['beat']:02d}")
    it['ref_shot'] = sid
    src = root / 'out/morgan-full/board' / f'{sid}.png'
    if src.exists():
        dst = root / 'gen/refs' / f"{it['id']}-{sid}.jpg"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vf', 'scale=1280:720', '-q:v', '3', str(dst)], check=True)
        it['ref'] = dst.as_posix()
    else:
        missing.append(it['id'])
    body = it.get('what') or it['prompt'].split('Action for 4 seconds, one simple movement: ')[-1].split(' Slow, smooth')[0]
    if 'Scene: ' in body:
        body = body.split('Scene: ')[-1].split(' LOOK GUIDE')[0]
    if body.startswith(plan['style'][:30]):
        body = body[len(plan['style']):]
    it['what'] = body.strip()
    if it['kind'] == 'clip':
        it['prompt'] = ('Animate this exact picture as the first frame. Keep the same characters, objects, colours, camera angle and style as the first frame; do not redesign anything. '
                        'Action for 4 seconds, one simple movement: ' + it['what'] + ' Slow, smooth, cartoon motion. ' + LOOK)
    else:
        it['prompt'] = 'Create a new picture in exactly the same drawing style, palette and character designs as the reference image. Scene: ' + it['what'] + ' ' + LOOK
    rows.append(f"| {it['id']} | {it['beat']} | {it['kind']} | `{pathlib.Path(it.get('ref', '-')).name}` | {it['what']} |")
plan['style'] = LOOK
(root / 'gen/plan.json').write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding='utf-8')
(root / 'gen/plan.md').write_text('# Generation plan (every clip starts from one of our own stills)\n\n' + LOOK + '\n\n| id | beat | kind | start frame / style reference | what |\n|---|---|---|---|---|\n' + '\n'.join(rows) + '\n', encoding='utf-8')
print(len(plan['items']), 'items; missing refs:', missing)
