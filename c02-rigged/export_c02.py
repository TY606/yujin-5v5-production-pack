import bpy, os, sys
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/C02-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'C-02-绑骨成品.blend'))
for o in bpy.data.objects:
    print('OBJ',o.name,o.type, len(o.data.vertices) if o.type=='MESH' else (len(o.data.bones) if o.type=='ARMATURE' else ''),
          [m.name if m else None for m in o.data.materials] if o.type=='MESH' else '',
          'vgroups',len(o.vertex_groups) if o.type=='MESH' else '', flush=True)
mesh=bpy.data.objects['C-02_Sniper']
print('COLORATTRS',[c.name for c in mesh.data.color_attributes], flush=True)
if '--export' in sys.argv:
    p=os.path.join(OUT,'C-02-绑骨成品.glb')
    bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',export_apply=False,
        export_def_bones=False,export_skins=True,export_vertex_color='ACTIVE')
    print('EXPORTED',p,os.path.getsize(p), flush=True)
