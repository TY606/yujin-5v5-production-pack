import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import outdir
CODE = sys.argv[sys.argv.index('--') + 1]
OUT = outdir(CODE)
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f'{CODE}-绑骨成品.blend'))
glb = os.path.join(OUT, f'{CODE}-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_apply=False, export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('EXPORTED', glb, os.path.getsize(glb), flush=True)
