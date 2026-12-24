"""blender -b --factory-startup --python stills.py -- scene.py 1,24,48 outdir [percent] [duration]   (check frames before a full render)"""
import os
import runpy
import sys

import bpy

a = sys.argv[sys.argv.index('--') + 1:]
script, frames, out = os.path.abspath(a[0]), [int(x) for x in a[1].split(',')], os.path.abspath(a[2])
pct, dur = int(a[3]) if len(a) > 3 else 50, int(a[4]) if len(a) > 4 else 23
bpy.ops.wm.read_factory_settings(use_empty=True)
runpy.run_path(script, run_name='__main__', init_globals={'FREUDIX_WIDTH': 1920, 'FREUDIX_HEIGHT': 1080, 'FREUDIX_FPS': 24, 'FREUDIX_DURATION': dur, 'FREUDIX_FRAMES': dur * 24})
sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.render.image_settings.file_format = 'JPEG'
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f'f{f:04d}.jpg')
    bpy.ops.render.render(write_still=True)
print('STILLS DONE')
