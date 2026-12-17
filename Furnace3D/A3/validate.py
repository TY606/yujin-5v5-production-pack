from pathlib import Path
import bpy as b
from collections import Counter
import os,struct,json
os.chdir(Path(__file__).resolve().parent)
for i,expected in enumerate([28004,12796,5612]):
 f=Path(f'Reactor_PBR_LOD{i}.glb')
 with f.open('rb') as inp:
  inp.seek(12);size=struct.unpack('<I',inp.read(4))[0];inp.read(4);doc=json.loads(inp.read(size))
 assert all('bufferView' in img for img in doc['images'])
 print(f,len(doc['images']),[(m['name'],list(m['pbrMetallicRoughness']),list(m))for m in doc['materials']][:1])
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=str(f.resolve()))
 obj=[o for o in b.context.scene.objects if o.type=='MESH']
 assert len(obj)==2 and all(o.data.uv_layers for o in obj)
 tri=sum(len(o.data.loop_triangles)for o in obj);print(i,tri,expected)
 assert tri==expected
for f in ['Furnace-A3.blend','Furnace-A3-Map.blend']:
 b.ops.wm.open_mainfile(filepath=str(Path(f).resolve()))
 used={n.image for o in b.context.scene.objects if o.type=='MESH' and o.name!='Air' for m in o.data.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
 assert all(t.packed_file or os.path.isfile(b.path.abspath(t.filepath)) for t in used)
 assert all(t.colorspace_settings.name==('Non-Color' if Path(t.filepath).stem[-1] in 'NR' else 'sRGB') for t in used)
 print(f,len(used),len(set(t.name[:2] for t in used)))
print('PASS')
