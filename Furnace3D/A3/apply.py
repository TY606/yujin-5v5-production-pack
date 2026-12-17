"""Blender 4.3.2. Rebuild the A3 scenes from the pinned A2 masters and source PBR maps."""
import bpy as b,sys,os,math,json,collections
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'hall'
base=root.parent/'A2'
dest=root/('Furnace-A3.blend' if mode=='hall' else 'Furnace-A3-Map.blend')
D=b.data;O=b.ops
if mode=='game':
 O.wm.read_factory_settings(use_empty=True)
 O.import_scene.gltf(filepath=str(base/('Reactor_LOD'+args[1]+'.glb')))
else:
 O.wm.open_mainfile(filepath=str(base/('Furnace-A2.blend' if mode=='hall' else 'Furnace-integrated.blend')))
s=b.context.scene
materials={};textures={};usage=collections.defaultdict(dict)
scales={1:3.6,2:3.2,3:3.95,4:4.8,5:3,6:2.5,7:1.45,8:2.6,9:1.44,10:2.0,11:1.7,13:1.15,14:1.4,17:3.2,18:3,19:1.6,20:2.8,21:3,22:2.1,23:3,24:3,25:2,27:2,28:1.4,29:2,32:2,33:1.75,34:1.8,38:2.5}
def assign(name,key):
 table=dict(Alloy=1,Nickel=2,Plate=1,Onyx=5,HeatShield=13,Oxide=13,Machined=14,Weave=4,Carbon=9,Coal=9,Deck=3,OiledTile=3,Safety=7,Ember=10,Signal=11,Cold=20,PlasmaCloud=21)
 if 'Foundation' in name or 'Base_LOD' in name:table.update(Plate=34,Alloy=34,Machined=34,Nickel=14)
 if any(x in name for x in ('Armature','Ribs','Containment','Reactor_LOD')):table.update(Plate=9,Alloy=9,Weave=34,Nickel=14)
 if 'Pipework' in name or 'Valves' in name:table.update(Alloy=9,Nickel=14,Plate=34)
 if 'FoundryWall' in name or 'Clerestory' in name:table.update(Plate=4,Alloy=4,Nickel=1,Onyx=5)
 if 'Pylons' in name:table.update(Plate=1,Alloy=1)
 if 'Perimeter' in name:table.update(Plate=4)
 if 'Oculus' in name or 'RoofDrum' in name:table.update(Nickel=32,Plate=32,Alloy=32)
 if 'Maglev' in name:table.update(Plate=17,Alloy=17,Onyx=27,Nickel=14)
 elif 'StationRoof' in name:table.update(Plate=33)
 elif 'Station' in name:table.update(Nickel=24,Plate=3,Onyx=5)
 if 'DataTower' in name:table.update(Plate=23,Carbon=28,Onyx=11)
 if 'Spawn_' in name:table.update(Plate=23,Onyx=22,Alloy=1)
 if 'Energy' in name:table.update(Plate=25,Oxide=29)
 if 'Freight' in name or 'Service' in name:table.update(Plate=18,Oxide=18,Alloy=33)
 if 'Stair' in name:table.update(Plate=38)
 if 'Skyway' in name or 'Catwalk' in name:table.update(Plate=3)
 if 'Guidance' in name:table.update(Safety=7)
 if mode=='game' and key=='Plasma':return 21
 return table.get(key)
def image(i,kind):
 if (i,kind) not in textures:
  path=root/('SmallGL' if mode=='game' else 'Maps')/('%02d_%s.png'%(i,kind))
  t=D.images.load(str(path));t.colorspace_settings.name='Non-Color' if kind in 'NR' else 'sRGB';textures[i,kind]=t
 return textures[i,kind]
def material(i,key):
 role=key if key in ('Ember','Cold','Signal','OiledTile','PlasmaCloud','Plasma') else 'Surface'
 if (i,role) in materials:return materials[i,role]
 m=D.materials.new('YJ_%02d_%s'%(i,role));materials[i,role]=m;m.use_nodes=True;m.cycles.emission_sampling='NONE'
 tree=m.node_tree;ns=tree.nodes;wire=tree.links.new;p=ns['Principled BSDF']
 p.location=(220,210);ns['Material Output'].location=(590,210)
 def node(typ,x,y):
  o=ns.new('ShaderNode'+typ);o.location=x,y;return o
 def tex(ch,y):
  t=node('TexImage',-900,y);t.image=image(i,ch);t.label='%02d / %s'%(i,ch);return t.outputs['Color']
 def blend(v,c,fac,y,method='MIX'):
  n=node('MixRGB',-245,y);n.blend_type=method;n.inputs[0].default_value=fac;wire(v,n.inputs[1]);n.inputs[2].default_value=(*c,1);return n.outputs[0]
 metallic={5:.23,7:.24,8:.1,10:.34,11:.18,17:.38,18:.46,20:.28,21:0,22:0,23:.45,25:.32,27:.3,28:.01,29:.3}.get(i,.82)
 p.inputs['Metallic'].default_value=metallic
 color=tex('D',770)
 if mode!='game':
  if i in (2,13,14,32):color=blend(color,(.62,.68,.77),.58,570,'MULTIPLY')
  if i in (34,3,4,9,1,18):
   # The grime overlay is kept local with a procedural mask.
   n=node('TexNoise',-1170,1140);n.inputs['Scale'].default_value=1.8;n.inputs['Detail'].default_value=4
   coord=node('TexCoord',-1450,1090);wire(coord.outputs['Object'],n.inputs[0])
   ramp=node('ValToRGB',-650,1170);wire(n.outputs[0],ramp.inputs[0])
   ramp.color_ramp.elements[0].position=.49;ramp.color_ramp.elements[1].position=.71;ramp.color_ramp.elements[1].color=(.56,.56,.56,1)
   dirt=node('MixRGB',-200,770);wire(ramp.outputs[0],dirt.inputs[0]);wire(color,dirt.inputs[1]);wire(grime(ns,wire),dirt.inputs[2]);color=dirt.outputs[0]
 wire(color,p.inputs['Base Color'])
 rough=tex('R',400)
 if mode!='game':
  n=node('Math',-250,285);n.operation='MULTIPLY';wire(rough,n.inputs[0]);n.inputs[1].default_value=.43 if key=='OiledTile' else .34 if i in (5,27) else .60 if i in (2,13,14,32,17) else .79
  rough=n.outputs[0]
 wire(rough,p.inputs['Roughness'])
 normal=node('NormalMap',-245,30);normal.inputs[0].default_value=.85 if i in [3,4,7,10,21] else 1.15
 nm=tex('N',40)
 if mode!='game':
  inv=node('MixRGB',-565,10);inv.label='DirectX to OpenGL | G = 1-G';inv.blend_type='DIFFERENCE';inv.inputs[0].default_value=1;inv.inputs[2].default_value=(0,1,0,1)
  wire(nm,inv.inputs[1]);nm=inv.outputs[0]
 wire(nm,normal.inputs['Color']);wire(normal.outputs['Normal'],p.inputs['Normal'])
 if i in (10,11,20,21,22,23):
  if i in (11,20):
   # Both E maps are black. Retain a bounded light only on actual light slots.
   if key in ('Signal','Cold'):
    p.inputs['Emission Color'].default_value=(.04,.55,1,1) if i==11 else (.61,.8,1,1);p.inputs['Emission Strength'].default_value=2.25 if i==11 else 3.3
  else:
   e=tex('E',-330)
   if mode!='game' and i==10:e=blend(e,(1,.145,.009),.21,-200,'ADD')
   if mode!='game' and i==21:e=blend(e,(1,.087,.003),.09,-200,'ADD')
   wire(e,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value={10:5,21:7.5,22:2.7,23:1.2}[i]
 return m
def grime(ns,wire):
 t=ns.new('ShaderNodeTexImage');t.image=image(53,'D');t.location=(-900,1100);return t.outputs[0]
for obj in list(s.objects):
 if obj.type!='MESH' or obj.name=='Air':continue
 me=obj.data
 idx=np.empty(len(me.polygons),dtype=np.int32);me.polygons.foreach_get('material_index',idx)
 scale=np.ones(len(me.materials))
 for mi in set(idx):
  old=me.materials[mi];key=old.name.split('.')[0].removeprefix('M_');i=assign(obj.name,key)
  if not i:continue
  scale[mi]=scales[i];me.materials[mi]=material(i,key);usage[obj.name][key]=int(i)
 # Signed box UVs in metres. Tangent axes selected per face.
 p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 normals=np.empty(len(idx)*3,'f');me.polygons.foreach_get('normal',normals);normals=normals.reshape(-1,3)
 axis=np.abs(normals).argmax(1);sign=np.where(normals[np.arange(len(idx)),axis]<0,-1,1)
 n=np.empty(len(idx),np.int32);me.polygons.foreach_get('loop_total',n)
 vert=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vert)
 faces=np.repeat(np.arange(len(idx)),n);ax=axis[faces]
 u=p[vert,np.where(ax==0,1,0)]*np.where(ax==1,-1,1)*sign[faces]
 v=p[vert,np.where(ax==2,1,2)]
 uv=np.stack([u,v],1)/scale[idx[faces],None]
 assert np.isfinite(uv).all()
 layer=me.uv_layers.new(name='TiledMeters');layer.active_render=True;me.uv_layers.active=layer
 layer.data.foreach_set('uv',uv.astype('f').ravel());me.update()
print('MAPPED',len(usage),len(materials),len(textures),sorted(set(i for i,k in textures)),flush=True)
if mode=='game':
 O.export_scene.gltf(filepath=str(root/('Reactor_PBR_LOD'+args[1]+'.glb')),export_format='GLB',export_animations=False)
else:
 (root/(mode+'.json')).write_text(json.dumps(dict(usage),ensure_ascii=False,indent=2))
 for img in textures.values():img.filepath='//Maps/'+Path(img.filepath).name
 s.render.filepath='//'+mode+'.png'
 O.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
