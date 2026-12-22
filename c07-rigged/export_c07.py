import bpy, os
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/C07-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'C-07-绑骨成品.blend'))
glb=os.path.join(OUT,'C-07-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_apply=False, export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('EXPORTED',glb,os.path.getsize(glb),flush=True)
