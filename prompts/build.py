"""python prompts/build.py -> PROMPTS_BUFFETT.md, PROMPTS_NVIDIA.md (to read and copy) and one-prompt-per-line .txt files"""
import os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CH = ("One single full-body cartoon character, front view turned slightly to the right, standing, nothing else in the picture, on a fully transparent background. Flat 2D ink cartoon: thick clean uniform black outlines, "
      "flat colours, very light shading. Large perfectly round {skin} head FLOATING above the body with a clear empty gap between head and collar, no neck at all. Solid black vertical oval eyes, both fully visible, simple short black eyebrows, "
      "tiny curved nose line, small plain closed mouth line with nothing covering it. Small bean-shaped body. Arms and legs are single thick black stick lines with tiny round black hands and small black feet, arms hanging down away from "
      "the body. No text, no shadow, no glow. Square 1:1 picture. Original fictional character, not a real person: {d}.")
SC = ("Flat 2D cartoon {k} from an animated history documentary: bold uniform black ink outlines, solid flat colours, one simple darker shade per object, no gradients, no texture, no realistic lighting. {p} "
      "No text, no letters, no numbers, no logos, no border. Wide 16:9 picture. Scene: {d}{e}.")
P = {'B': ('background', 'No people.', ', with wide open empty floor or ground in the foreground where a character can stand'),
     'O': ('picture', 'No people.', ''),
     'P': ('picture', 'The only people are small simple figures seen from behind, with plain round heads, bean-shaped bodies and thin black stick arms and legs, no faces.', '')}
allp = []
for key, L, title, src in (('buffett', 'B', 'Warren Buffett', '../buffett-2d'), ('nvidia', 'N', 'Nvidia', '../nvidia-2d')):
    heads = dict(re.findall(r'^## (\d+)\. (.+)$', open(f'{src}/SCRIPT_EN_20MIN.md', encoding='utf8').read(), re.M))
    a, b = [[x.strip() for x in s.split('\n')[1:] if x.strip()] for s in open(key + '.txt', encoding='utf8').read().split('# ')[1:]]
    assert (len(a), len(b)) == (24, 96), (key, len(a), len(b))
    n, md, tx, last, seen = 0, [f'# {title}: 120 picture prompts', '', 'Save every picture with its number as the name, for example `' + L + '001.png`. Characters are square with a transparent background; scenes are 16:9.', '', '## Characters (24, square, transparent background)', ''], [], 0, set()
    for r in a:
        name, skin, d = [x.strip() for x in r.split('|')]
        n += 1; q = CH.format(skin=skin, d=d); md += [f'**{L}{n:03d}** {name}', '```text', q, '```', '']; tx.append(q)
    for r in b:
        c, k, d = [x.strip() for x in r.split('|')]
        if int(c) != last:
            assert int(c) == last + 1; last = int(c); md += [f'## Chapter {c}: {heads[c]}', '']
        n += 1; k, p, e = P[k]; q = SC.format(k=k, p=p, e=e, d=d); md += [f'**{L}{n:03d}**', '```text', q, '```', '']; tx.append(q)
    assert last == 16 and n == 120
    open(f'PROMPTS_{key.upper()}.md', 'w', encoding='utf8').write('\n'.join(md))
    open(f'{key}_one_per_line.txt', 'w', encoding='utf8').write('\n'.join(tx) + '\n')
    allp += tx
assert len(set(allp)) == 240
bad = re.compile(r'\b(warren|buffett|jensen|huang|nvidia|musk|coca|goldman|sega|denny|apple|mcdonald|openai|disney)\b', re.I)
print('240 prompts, all different; longest', max(map(len, allp)), '; real names or brands:', [bad.findall(q) for q in allp if bad.search(q)])
import difflib
d = [re.split(r'Scene: ', q)[-1] for q in allp if 'Scene: ' in q]
W = [set(re.findall(r'[a-z]{4,}', x.lower())) for x in d]
s = sorted(((len(W[i] & W[j]) / len(W[i] | W[j]), i, j) for i in range(len(d)) for j in range(i)), reverse=True)[:5]
for r, i, j in s: print(round(r, 2), d[i][:75], '//', d[j][:75])
