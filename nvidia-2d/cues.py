"""Mouth shapes for the narration (Rhubarb) -> audio/cues_XX.tsv"""
import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R='D:/_tools/rhubarb/Rhubarb-Lip-Sync-1.14.0-Windows/rhubarb.exe'
def f(n):
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'audio/vo_{n:02d}.mp3','-ac','1','-ar','16000',f'out/r{n:02d}.wav'],check=True)
    subprocess.run([R,'-q','-f','tsv','--extendedShapes','X','--threads','1','-o',f'audio/cues_{n:02d}.tsv',f'out/r{n:02d}.wav'],check=True); os.remove(f'out/r{n:02d}.wav'); print(n,flush=True)
with ThreadPoolExecutor(4) as x: list(x.map(f,map(int,sys.argv[1:]) if sys.argv[1:] else range(1,17)))
