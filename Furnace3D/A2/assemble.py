"""Blender 4.3.2. Run from A2 directory, after extracting ../Furnace3D.zip."""
import bpy as b,os,math,bmesh
from pathlib import Path
from mathutils import Vector
path=Path(__file__).resolve().parent
source=path.parent/'Furnace3D'/'Furnace.blend'
assert source.exists(),str(source)
b.ops.wm.open_mainfile(filepath=str(source))
scene=b.context.scene
# Preserve outlying valve sets and floor feed pipes from the earlier zone
for name in ['SM_L1_A_Reactor_Intact','SM_L1_Foundry_Intact']:
 o=b.data.objects[name]
 if 'Foundry' in name:
  b.data.objects.remove(o,do_unlink=True)
  continue
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if math.hypot(v.co.x-30,v.co.y-60)<7.25],context='VERTS')
 bm.to_mesh(o.data);bm.free();o.name='SM_L1_A_Valves_Intact'
with b.data.libraries.load(str(path/'Furnace-A2.blend'),link=False) as (src,dest):
 assert 'Reactor' in src.collections
 dest.collections=['Reactor']
reactor=dest.collections[0]
b.data.collections['L1'].children.link(reactor)
for o in reactor.objects:
 o.location+=Vector((30,60,0))
 o.name='SM_A2_'+o.name
print('Reactor parts',[(o.name,len(o.data.polygons))for o in reactor.objects])
assert len(reactor.objects)==6
b.context.view_layer.update()
dest=path/'Furnace-integrated.blend'
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
b.ops.wm.open_mainfile(filepath=str(dest))
r=b.data.collections['Reactor']
assert len(r.objects)==6
corners=[o.matrix_world@Vector(p) for o in r.objects for p in o.bound_box]
print('world range',[(min(c[k] for c in corners),max(c[k] for c in corners))for k in range(3)])
print('Integration OK')
