import bpy, os
import numpy as np
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C03-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-03-绑骨成品.blend'))
mesh = bpy.data.objects['C-03_Medic']
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64); x, y, z = w[:,0], w[:,1], w[:,2]; ax = np.abs(x)
# expand skin to full face (was only lower face; upper face read as grey visor band)
face = (z > 1.50) & (z < 1.695) & (ax < 0.070) & (y < -0.010)
face &= ~((z > 1.66) & (y < -0.09))          # helmet brim
face &= ~((ax > 0.055) & (z > 1.63))         # helmet sides
print('FACE verts', int(face.sum()))
ca = mesh.data.color_attributes['Color']
col = np.empty(n * 4, dtype=np.float32); ca.data.foreach_get('color', col); col = col.reshape(-1, 4)
rng = np.random.default_rng(3); fine = 0.95 + 0.10 * rng.random(n)
col[face, 0] = 1.0 * fine[face]; col[face, 1] = 0.78 * fine[face]; col[face, 2] = 0.64 * fine[face]
ca.data.foreach_set('color', np.clip(col, 0, 1).ravel())
np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32); mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
mi = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('material_index', mi)
mi[face[lv[ls]]] = 3  # C03_Skin
mesh.data.polygons.foreach_set('material_index', mi)
print('FACE faces set skin', int(face[lv[ls]].sum()))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'C-03-绑骨成品.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'C-03-绑骨成品.glb'), export_format='GLB',
                          export_apply=False, export_def_bones=False, export_skins=True,
                          export_vertex_color='ACTIVE')
print('ADJUST_DONE glb', os.path.getsize(os.path.join(OUT, 'C-03-绑骨成品.glb')))
