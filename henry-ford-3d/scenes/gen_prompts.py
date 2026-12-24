"""Writes PROMPTS_ANTIGRAVITY.md: one vidIQ image prompt per remaining script scene, all sharing one style and one cast."""
import os
STYLE = ("Flat 2D cartoon frame from an animated history documentary: bold uniform black ink outlines, solid flat colours, one simple darker shade "
         "crescent on the side of round shapes, no gradients, no texture, no realistic lighting. Characters are stick figures: a perfectly round ball head "
         "floating with a small visible gap above a rounded bean-shaped body, no neck, thin plain black stick arms and legs ending in plain rounded line ends, "
         "NO hands, NO fingers, tiny line feet, small black oval dot eyes, simple black line eyebrows. Soft dark oval shadow under each character. ")
END = " Wide 16:9 composition, calm uncluttered background, no captions, no border."
H30 = "Henry Ford (light skin-coloured round head, brown side-parted hair, short straight brown moustache, stern eyebrows"
OLD = "older Henry Ford (light skin-coloured round head, neat grey side-parted hair, no moustache, forehead wrinkles, stern eyebrows, dark navy suit, white shirt, dark red tie, gold watch chain)"
S = [
 ("sc01_hook", f"Plain dark charcoal background. {OLD} stands full body, facing the viewer, beside a black 1908 open touring car with brass headlamps. Nothing else in the frame. No logo, no text."),
 ("sc02_farm", "Quiet Michigan farm in 1875, brown barn, muddy field, grey sky. Young Henry, a small boy aged 12 (light skin-coloured round head, tousled brown hair, freckles, red shirt, brown trousers, black braces), SITS on a wooden rail fence on the left with a miserable expression, looking at a brown horse pulling a plough through mud on the right. His father (grey beard, straw hat, brown waistcoat, cream shirt) stands next to the fence holding out a gold pocket watch on a chain. No text."),
 ("sc04_race", "Dirt oval racetrack in 1901 with a wooden grandstand of tiny faceless spectators with plain white heads. In front, a crude dark red open racing car driven by " + H30 + ", brown coat, driving goggles pushed up on his head), a mechanic with a plain white head leaning off the side. Behind him, a sleek bullet-shaped red racing car has stopped, puffing black smoke, its driver looking worried. A black and white chequered flag. No text."),
 ("sc05_cheque", "Small plain office in 1903. " + H30 + ", dark brown suit) sits worried behind a wooden desk with an open, empty metal cash box. A cheerful dentist (plain white round head, round glasses, small black moustache, white coat) walks in from the right holding out a blank cheque. No text."),
 ("sc06_line", "Inside a large bright car factory in 1913. A long moving assembly line carries a row of identical black Model T car chassis from left to right. Six identical workers (plain white round heads, grey flat caps, blue overalls) stand along the line, each using one wrench on one bolt. " + H30 + ", hair starting to grey, dark suit) watches in the foreground holding a stopwatch. No text."),
 ("sc07_inspector", "Cosy worker's kitchen in 1914 with a stove, table and wooden cupboards. A stern inspector (plain white round head, black bowler hat, long beige trench coat, clipboard under one arm) opens a cupboard and stares at a brown glass bottle. A worker (light skin-coloured round head, black hair, blue overalls) protests with one stick arm raised, small open round mouth. No text."),
 ("sc08_dodge", f"Wood-panelled courtroom in 1916. {OLD} sits calmly in the witness box on the right. On the left two angry red-haired brothers in matching dark green suits point their stick arms at him. A judge with a plain white round head, grey side hair and a black robe looks down in disbelief from the bench in the middle. No text."),
 ("sc09_sixcents", f"Small courtroom in 1919. {OLD}, sweating and confused, sits in the witness box. A sharp lawyer (plain white round head, small round glasses, slick black hair, charcoal suit) leans toward him holding a long wooden pointer like a schoolteacher. Six small copper coins lie in a row on the table in front. No text."),
 ("sc10_bankers", f"Plain dark grey background. {OLD} pushes a giant heavy iron door shut on the left. On the right three bankers with plain white faceless round heads, tall black top hats and black suits stumble backwards, dropping blank contract papers and banknotes. No text."),
 ("sc11_fordlandia", "Clearing in the Amazon rainforest around 1930. A neat row of small white Midwestern American houses with porches and picket fences between tall palm trees and dense green jungle, a tall water tower behind. Rows of thin sick rubber trees with brown leaves in front. An American manager (plain white round head, straw hat, beige suit) sweats and looks worried. No text."),
 ("sc12_edsel", "Elegant 1930s office with a tall window. Edsel Ford, a gentle sad man in his forties (light skin-coloured round head, neat dark hair, light grey suit, blue tie), holds out a drawing of a sleek modern car. Elderly Henry Ford (white hair, many wrinkles, dark navy suit, gold watch chain) crumples another drawing without looking at him. A stocky man with a plain white round head, bow tie and black fedora smirks in the background. No text."),
 ("sc13_candle", "Dark bedroom of an old mansion at night, 1947. Heavy rain and a flooded river seen through a tall window, all lamps switched off. One warm candle on a bedside table is the only light. Elderly Henry Ford (white hair, many wrinkles) rests peacefully in a wooden bed under a dark blue blanket, his wife Clara (white hair in a bun, dark dress) sits beside him. Deep blue shadows, flat pool of warm yellow light. No text."),
]
here = os.path.dirname(os.path.abspath(__file__))
out = ["# Images à générer avec vidIQ (Antigravity)\n",
 "Consignes pour l'agent :\n",
 f"- Outil : `vidiq_image_generate`, `aspectRatio` 16:9, sans choisir de modèle. {len(S)} images x 12 crédits = {len(S)*12} crédits (deux appels, 8 puis {len(S)-8}, `setKind`: story).",
 "- Commencer par `sc01_hook` et `sc02_farm`, les montrer à l'utilisateur, puis faire les autres après son accord.",
 "- Ne pas modifier les prompts : ils gardent les mêmes personnages d'une scène à l'autre.",
 f"- Enregistrer chaque image en `<nom>.jpg` dans `{here}`",
 "- `sc03_shed_axe.jpg` existe déjà : ne pas la refaire.\n"]
for n, p in S:
    full = STYLE + "Scene: " + p + END
    assert len(full) <= 2000, (n, len(full))
    out += [f"## {n}\n", "```text", full, "```\n"]
open(os.path.join(here, 'PROMPTS_ANTIGRAVITY.md'), 'w', encoding='utf-8').write('\n'.join(out))
print(len(S), 'prompts, longest', max(len(STYLE + 'Scene: ' + p + END) for _, p in S))
