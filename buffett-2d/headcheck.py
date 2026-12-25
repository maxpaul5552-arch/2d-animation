"""Is every character's head a separate piece from the body? Prints the pieces of each picture."""
import cv2,glob,os
from concurrent.futures import ThreadPoolExecutor
def f(p):
    a=cv2.imread(p,-1); n,l,s,c=cv2.connectedComponentsWithStats((a[...,3]>60).astype('uint8'))
    r=sorted([tuple(int(v) for v in x) for x in s[1:] if x[4]>400],key=lambda x:-x[4])
    big=[x for x in r if x[4]>60000]
    return f"{'ok ' if len(big)==2 else 'BAD'} {os.path.basename(p):15}{a.shape} pieces(x,y,w,h,area) {r[:5]}"
with ThreadPoolExecutor(4) as e: print(*e.map(f,sorted(glob.glob('chars/*.png'))),sep='\n')
