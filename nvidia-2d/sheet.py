"""python nvidia-2d/sheet.py  ->  check/chars.jpg and check/scenes_N.jpg: every supplied picture with its number"""
import cv2,numpy as np,glob,os,collections
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('check',exist_ok=True)
F=sorted(glob.glob('img_in/nvidia/*'))
def f(p):
    a=cv2.imread(p,-1); s=a.shape
    if s[2]==4: k=a[...,3:]/255.; a=np.uint8(a[...,:3]*k+215*(1-k))
    b=cv2.resize(a,(320,320) if p.endswith('png') else (480,270))
    for c,w in (((255,255,255),5),((0,0,255),2)): cv2.putText(b,os.path.basename(p)[:4],(5,28),0,.9,c,w)
    return b,s
with ThreadPoolExecutor(4) as e: R=list(e.map(f,F))
print(collections.Counter(r[1] for r in R))
def sheet(T,c,n):
    while len(T)%c:T.append(T[0]*0)
    cv2.imwrite(n,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
sheet([r[0] for r,p in zip(R,F) if p.endswith('png')],6,'check/chars.jpg')
S=[r[0] for r,p in zip(R,F) if p.endswith('jpg')]
for i in range(0,96,24): sheet(S[i:i+24],4,f'check/scenes_{i//24}.jpg')
