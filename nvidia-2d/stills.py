"""python stills.py part part ... -> check/st_PP.jpg : the last moment of every shot, with its time"""
import sys,cv2,numpy as np,film
from concurrent.futures import ProcessPoolExecutor
def one(j):
    n,k=j; P,_=film.load(); s=P[n][k]; im=cv2.resize(film.frame(n,P[n],s['end']-.1),(480,270),interpolation=cv2.INTER_AREA)
    cv2.putText(im,f"{n}:{s['t']:.1f} {s['img']}",(4,264),0,.42,(0,0,0),3); cv2.putText(im,f"{n}:{s['t']:.1f} {s['img']}",(4,264),0,.42,(80,255,255),1); return im
if __name__=='__main__':
    P,_=film.load()
    with ProcessPoolExecutor(6) as ex:
        for g in sys.argv[1:]:
            T=[]
            for n in map(int,g.split('+')): T+=list(ex.map(one,[(n,k) for k in range(len(P[n]))],chunksize=4))
            while len(T)%5: T.append(T[0]*0)
            cv2.imwrite(f"check/st_{g}.jpg",np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)])); print(g,flush=True)
