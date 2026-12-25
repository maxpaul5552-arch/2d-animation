"""Supplied pictures -> chars/*.png (1536, cut-out) and scenes/*.jpg (2048x1152); the missing 2008 investor is a recoloured old_investor"""
import cv2,numpy as np,glob,os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
names=[l.split(' | ')[0] for l in open('../prompts/nvidia.txt',encoding='utf8').read().split('# characters\n')[1].split('# scenes')[0].strip().split('\n')]
def c(p):
    n=int(os.path.basename(p)[1:4]); a=cv2.imread(p,-1).astype(np.float32); al=a[...,3:]/255
    b=cv2.resize(a[...,:3]*al,(1536,1536),interpolation=cv2.INTER_AREA); m=cv2.resize(al,(1536,1536),interpolation=cv2.INTER_AREA)[...,None]
    cv2.imwrite(f'chars/{names[n-1]}.png',np.dstack([np.clip(b/np.maximum(m,1/255),0,255),m*255]).round().astype(np.uint8))
def s(p): cv2.imwrite('scenes/'+os.path.basename(p),cv2.resize(cv2.imread(p),(2048,1152),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
F=sorted(glob.glob('img_in/nvidia/*'))
with ThreadPoolExecutor(4) as x: list(x.map(c,[f for f in F if f.endswith('png')])); list(x.map(s,[f for f in F if f.endswith('jpg')]))
a=cv2.imread('chars/old_investor.png',-1); h=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV).astype(int); H,S,V=h[...,0],h[...,1],h[...,2]
yy=np.mgrid[0:1536,0:1536][0]; o=a.astype(float)
cut=690
hair=(yy<cut)&(S<45)&(V>60)&(V<215)&(a[...,3]>60); g=V[hair]/200.; o[hair,:3]=np.stack([g*105,g*195,g*240],1)
suit=(yy>=cut)&(H>95)&(H<130)&(S>70)&(V>35); g=V[suit]; o[suit,:3]=np.stack([g*1.1+22,g*1.05+20,g+20],1)
tie=(yy>=cut)&((H<8)|(H>170))&(S>120)&(V>60); g=V[tie]; o[tie,:3]=np.stack([g*.35,g*.75,g*.3],1)
cv2.imwrite('chars/wall_street.png',np.clip(o,0,255).astype(np.uint8))
print(len(glob.glob('chars/*')),len(glob.glob('scenes/*')))
