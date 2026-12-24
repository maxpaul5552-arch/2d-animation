"""Clean narrator script (part B of the production script) -> audio/narration.json: one entry per paragraph / scene."""
import json, os, re, sys
src = 'C:/Users/user/.gemini/antigravity/scratch/henry_ford_2d/02_HENRY_FORD_SCRIPT_EN_JPMORGAN_STYLE.md'
t = open(src, encoding='utf-8').read().split('## PART B')[1].split('\n---')[0]
P = [p.strip() for p in t.split('\n\n')[1:] if p.strip()]
json.dump(P, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio', 'narration.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
n = sum(map(len, P)); print(len(P), 'paragraphs', n, 'characters', sum(len(p.split()) for p in P), 'words; longest', max(map(len, P)))
