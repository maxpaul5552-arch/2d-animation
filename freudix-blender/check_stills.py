"""Check frames of a Freudix scene script before the full render, with the same globals the runner passes.

blender -b --python check_stills.py -- <scene.py> <frame,frame,...> <out dir> [percent]
"""
import os
import runpy
import sys

import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
script, frames, out = argv[0], [int(x) for x in argv[1].split(',')], argv[2]
pct = int(argv[3]) if len(argv) > 3 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps, sc.frame_end = 24, 528
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
runpy.run_path(script, run_name='__main__', init_globals={'FREUDIX_WIDTH': 1920, 'FREUDIX_HEIGHT': 1080, 'FREUDIX_FPS': 24,
                                                         'FREUDIX_DURATION': 22, 'FREUDIX_FRAMES': 528})
sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.render.image_settings.file_format = 'JPEG'
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f'f{f:03d}.jpg')
    bpy.ops.render.render(write_still=True)
print('CHECK DONE')
