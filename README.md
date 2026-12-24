# 2d-animation

Animated explainer videos made in code for the YouTube channel **The Money Case**.

| Folder | What it is |
|---|---|
| `what-if-studio/` | Remotion project (React + SVG): the episode engine, characters, cutaway cards and charts, and the sound pipeline (`sound/`) for the J.P. Morgan and Binance episodes |
| `launch-studio/` | Remotion project for the 30-second launch video and the channel kit (profile picture, banner, intro) |
| `henry-ford-3d/` | The Henry Ford film (16 min 32), animated in Python from flat ink-style pictures: `shots.txt` is the shot list, `film.py` and `engine.py` animate it (lip-sync, blinks, camera, maps, charts, captions, sound) |
| `freudix-blender/` | Blender scene scripts: the Binance verdict scene (courtroom and prison, cartoon cast, six shots), the audio mix overlay and a still-check helper |
| `blender-short/`, `skit-test/` | Earlier Blender tests: a 2D puppet in a 3D street, and 2D rig characters in a 3D courtroom |
| `narration/`, `narration-cz/` | Narration scripts per section, as sent to the voice generator |
| `*-script.md` | Episode scripts with sources and the fact-check tables |

The finished videos are in `videos/`, stored with Git LFS (run `git lfs install` before cloning to get them). Other media
(intermediate renders, voice, music, effects) and `node_modules` are not in the repository; the scripts regenerate them.

## Rebuild

```bash
cd what-if-studio && npm install
npx remotion render src/index.ts CzBinance out/cz-binance/binance-1080p.mp4
```

Henry Ford film: `cd henry-ford-3d && python film.py check && python film.py sound && python film.py render` (Python with OpenCV, NumPy and Pillow, plus ffmpeg). Base maps: Wikimedia Commons, CC0.

The Blender scene scripts run inside Blender 5.2 (`blender -b --python freudix-blender/check_stills.py -- <scene.py> <frames> <out dir>`).
