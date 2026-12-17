import bpy as b,os,math
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=os.path.abspath('Furnace.glb'))
meshes=[m for m in b.context.scene.objects if m.type=='MESH']
print('meshes',len(meshes), 'materials',len(b.data.materials))
p=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
print('boundary',[(min(v[i] for v in p),max(v[i] for v in p))for i in range(3)])
print('triangles',sum(len(o.data.loop_triangles)for o in meshes))
assert len(meshes)==39
for part in ['A_Reactor','B_DataTower','Maglev_68','Skyway','Spawn_10','Spawn_110','Energy','Freight','Stairway']:
 assert any(part in obj.name for obj in meshes)
assert all(math.isfinite(c)for pt in p for c in pt)
print('OK')
