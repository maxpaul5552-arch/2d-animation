"""shots_src.txt (short names) -> shots.txt"""
import re
N=dict(JJ='jensen_jacket',JF='jensen_founder',JB='jensen_boy',JT='jensen_teen',RM='roommate',WT='waitress',CT='cofounder_tall',CG='cofounder_glasses',MO='mother',OI='old_investor',GB='console_boss',TA='tattooist',WS='wall_street',AS='ai_student',RK='rocket_man',SK='skeptic',OP='optimist',TR='trader_one',TT='trader_two',FC='finance_chief',CH='chairman',SE='senator',SO='soldier',TE='technician')
s=open('shots_src.txt',encoding='utf8').read()
s=re.sub(r'\b([A-Z]{2})@',lambda m:N[m[1]]+'@',s)
open('shots.txt','w',encoding='utf8').write('# start | picture or drawn kind (cards.py) | camera from > to, or title; items | actors name@x*size~feet, < = mirrored | effects | captions  time::style:text\n# styles: w y r colour, B big, k red stamp, ^ v < > place, + under the one before, s0 s1 = spoken by actor 0 / 1\n'+s)
