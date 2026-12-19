"""Cutaway cards on key words: big-number cards, a headline, text cards, a timeline, a profile card.

python sound/plan_cards.py <slug>     (from the studio folder; run after plan_cams.py)
Each cue names the words it lands on (found in words.json), the card (an insert from engine/overlays.tsx), and how long it stays.
The card replaces the picture for that stretch and the shot carries on under it. Writes `inserts` into timeline.json.
"""
import json, pathlib, re, sys

slug = sys.argv[1]
EP = pathlib.Path('src/episodes') / slug
words = json.loads((EP / 'words.json').read_text(encoding='utf-8'))
tl = json.loads((EP / 'timeline.json').read_text(encoding='utf-8'))
FPS = tl['fps']


def norm(w):
    return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


toks = [norm(w['w']) for w in words]


def find(phrase, nth=1):
    ph = [norm(x) for x in phrase.split()]
    hits = [i for i in range(len(toks) - len(ph) + 1) if toks[i:i + len(ph)] == ph]
    if len(hits) < nth:
        raise SystemExit(f'phrase not found ({nth}): {phrase!r} ({len(hits)} hits)')
    return hits[nth - 1]


GOLD, RED, GREEN, WHITE = '#E9C46A', '#FF4D5E', '#2DD4A7', '#FFFFFF'
NUM = lambda big, label, sub='', color=GOLD, src='': {'big': big, 'label': label, 'sub': sub, 'color': color, 'dark': True, **({'src': src} if src else {})}
# Sources shown on the cards. Only what the script's fact-check table marks as confirmed; the 2017 ICO, "8 months" and
# profile cards are still Wikipedia-level, so they carry no source line until a primary one is read.
DOJ = 'US Department of Justice, Nov 21, 2023'
AP = 'Associated Press, Nov 1, 2026'
RED2, GREEN2 = RED, GREEN
CUES = [
    # (phrase, nth, kind, props, seconds, lead seconds before the first word)
    ('15 million dollars', 1, 'number', NUM('$15M', 'raised in the token sale', 'July 2017'), 1.9, 0.1),
    ('eleven days later', 1, 'number', NUM('11 days', 'from the sale to trading', '', WHITE), 2.2, 0.1),
    ('in about eight months', 1, 'number', NUM('8 months', 'to the top of the charts', 'biggest exchange by volume', GREEN), 2.4, 0.1),
    ('Now he had seen how exchanges', 1, 'profile', {'name': 'CZ: the career', 'lines': [
        {'org': 'Bloomberg Tradebook', 'years': '4 years', 'role': 'trading software'},
        {'org': 'Fusion Systems', 'years': '2005', 'role': 'his own firm, Shanghai'},
        {'org': 'Blockchain.info', 'years': '8 months', 'role': 'head of development'},
        {'org': 'OKCoin', 'years': '< 1 year', 'role': 'chief technology officer'}]}, 3.8, 0.0),
    ('about 4.3 billion dollars', 1, 'number', NUM('$4.3B', 'what Binance paid', 'fines and forfeiture, 2023', GOLD, DOJ), 2.4, 0.15),
    ('a fine of 50 million dollars', 1, 'bars', {'title': 'Who paid what', 'sub': 'bars drawn to scale', 'dark': True, 'src': DOJ, 'bars': [
        {'label': 'Binance', 'text': '$4.3 billion', 'value': 1.0, 'color': GOLD},
        {'label': 'CZ', 'text': '$50 million', 'value': 50 / 4300, 'color': WHITE}]}, 4.2, 0.1),
    ('Prosecutors asked for three years', 1, 'bars', {'title': 'Prison time', 'sub': 'months', 'dark': True, 'src': 'Bloomberg, The Block, Kitco, Apr 30, 2024', 'bars': [
        {'label': 'Prosecutors', 'text': '36 months', 'value': 1.0, 'color': RED},
        {'label': 'Defense', 'text': '0 months', 'value': 0.0, 'color': GREEN},
        {'label': 'Judge', 'text': '4 months', 'value': 4 / 36, 'color': GOLD}]}, 7.0, 0.1),
    ('On Thursday October 29', 1, 'number', NUM('$6.3B', 'taken from Binance', 'October 29, 2026', RED, AP), 2.8, 0.0),
    ('cover 90 percent', 1, 'donut', {'title': 'The $6.3B hack', 'dark': True, 'src': AP, 'center': '90%', 'centerSub': 'set aside', 'parts': [
        {'label': 'set aside, per Binance', 'text': 'about $5.7B', 'value': 0.9, 'color': GREEN},
        {'label': 'not yet covered', 'text': 'about $0.6B', 'value': 0.1, 'color': RED}]}, 3.6, 0.2),
    ('The FBI said on Saturday', 1, 'headline', {'site': 'THE DAILY TIMES', 'head': 'FBI blames North Korea', 'sub': 'Binance has not said who did it.', 'tag': 'OCT 31', 'src': 'Associated Press, Oct 31, 2026'}, 3.4, 0.0),
    ('1.5-billion-dollar theft', 1, 'bars', {'title': 'Two exchange thefts', 'sub': 'bars drawn to scale', 'dark': True, 'src': AP, 'bars': [
        {'label': 'Bybit 2025', 'text': '$1.5B', 'value': 1.5 / 6.3, 'color': GOLD},
        {'label': 'Binance 2026', 'text': '$6.3B', 'value': 1.0, 'color': RED}]}, 4.0, 0.1),
    ('The facts may change', 1, 'textcard', {'text': 'The facts|may change.', 'size': 120}, 1.3, 0.0),
    ("Let's add it up", 1, 'timeline', {'title': 'The story in six dates', 'items': [
        {'year': '2017', 'text': 'Binance launches'}, {'year': '2019', 'text': 'Binance.US'}, {'year': '2022', 'text': 'FTX collapses'},
        {'year': '2023', 'text': 'Guilty plea'}, {'year': '2024', 'text': 'Four months'}, {'year': '2025', 'text': 'Pardon'}]}, 4.4, -0.05),
    ('First the rules', 1, 'textcard', {'text': 'First the rules.|Then the locks.', 'size': 110}, 3.2, 0.0),
    ('about 110 billion dollars', 1, 'number', NUM('$110B', 'Forbes estimate, March 2026', 'CZ says it is way off', GOLD, 'Forbes 2026 list, March 2026'), 3.0, 0.15),
]
placed, last_end = [], -1
for phrase, nth, kind, props, secs, lead in sorted(CUES, key=lambda c: find(c[0], c[1])):
    i = find(phrase, nth)
    a = max(0, round((words[i]['s'] - lead) * FPS))
    b = min(tl['total'], a + round(secs * FPS))
    if a < last_end + 6:
        print(f'skipped (overlaps the previous card): {phrase}')
        continue
    placed.append({'a': a, 'b': b, 'kind': kind, 'props': props})
    last_end = b
tl['inserts'] = placed
(EP / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False), encoding='utf-8')
print(f'{len(placed)} cards, {sum(c["b"] - c["a"] for c in placed) / FPS:.0f} s of {tl["total"] / FPS:.0f} s')
for c in placed:
    print(f'  {c["a"] / FPS:6.1f}-{c["b"] / FPS:6.1f} s  {c["kind"]:9s} {json.dumps(c["props"])[:70]}')
