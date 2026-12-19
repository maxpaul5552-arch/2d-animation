import subprocess, glob, os, json, sys
import numpy as np
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-frames:v','1','-vf','scale=64:36,format=gray','-f','rawvideo','_f.raw'],check=True)
    return np.fromfile('_f.raw',dtype=np.uint8).astype(float)
refs = {os.path.basename(p).split('-')[0]: load(p) for p in glob.glob('refs/c*-*.jpg')}
res = {}
for v in sorted(glob.glob('dl/*.mp4')):
    f = load(v)
    best = sorted((float(np.abs(f-r).mean()), k) for k,r in refs.items())[:2]
    res[v] = best
    print(os.path.basename(v)[:8], [(k, round(d,1)) for d,k in best])
json.dump({k:v[0][1] for k,v in res.items()}, open('dl_map.json','w'))
