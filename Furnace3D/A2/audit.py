import bpy as b
from pathlib import Path
from mathutils import Vector
for i,counts in enumerate([(5580,22424),(2892,9904),(1428,4184)]):
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parent/('Reactor_LOD%d.glb'%i)))
 meshes=sorted((obj for obj in b.context.scene.objects if obj.type=='MESH'),key=lambda obj:obj.name)
 assert len(meshes)==2
 for o,budget,expected in zip(meshes,[6000,25000],counts):
  n=len(o.data.loop_triangles);print('CHECK',o.name,n)
  assert n<=budget and n==expected
  assert len(o.data.materials)>0
 pts=[o.matrix_world@Vector(v)for o in meshes for v in o.bound_box]
 print('Bounds',[(round(min(p[k] for p in pts),3),round(max(p[k] for p in pts),3))for k in range(3)])
print('Audit OK')
