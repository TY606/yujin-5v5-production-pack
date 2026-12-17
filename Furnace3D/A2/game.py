"""Produce 3 independent budget meshes for evaluation. Run from A2/ with blender -b -P game.py."""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
exec(Path('A2.py').read_text().split("group('01_Foundation')")[0])
for o in list(D.objects):D.objects.remove(o,do_unlink=True)
for m in mats:
 for k in list(m.node_tree.links):
  if k.to_node.type=='BSDF_PRINCIPLED':m.node_tree.links.remove(k)
for lod in range(3):
 geo.clear()
 N=[48,32,20][lod];M=[8,6,5][lod]
 group('Base')
 for z,r,h,m,r2 in [(0,7,.32,panel,6.88),(.32,6.82,.61,steel,6.82),(.93,6.83,.27,edge,6.61)]:disk(0,0,z,r,h,m,N,r2)
 for r,z,w,m in [(6.85,.43,.14,nickel),(6.85,.8,.14,bronze),(5.6,1.2,.1,steel)]:ring(0,0,z,r,w,.095,m,N)
 for i,a in orbit(24):
  tile(6.86,a,.49,.11,1.05,.31,panel)
  if lod<2:tile(6.93,a,.59,.04,.74,.064,fire if i%2 else black)
 for a in [radians(-64),radians(116)]:
  for i in range(8):tile(8.94-i*.285,a,0,.293,2.15,(i+1)*.15,panel)
  for t in [-1,1]:
   def st(r,h):return Vector(P(r,a,h))+Vector(P(1.12,a+t*pi/2,0))
   beam(st(9.08,.96),st(6.73,2.18),.045,nickel,4)
   for j in range(4):beam(st(9.06-j*.76,.39*j),st(9.06-j*.76,.39*j+.98),.04,steel,4)
 if lod<2:
  for a in [-.87,2.27]:
   for z in [1.36,2.07]:ring(0,0,z,6.52,.055,.052,edge,16,2.63,a)
   for i in range(9):stack(6.52,a+2.63*i/8,1.22,.91,.041,steel,4)
 if lod==0:
  for i,a in orbit(48):
   stack(6.41,a,1.222,.044,.058,nickel,6)
   tile(6.19,a,1.202,.59,.034,.02,edge)
   tile(5.12,a,1.203,.71,.04,.024,panel)
 group('Reactor')
 for z,r,h,r2,m in [(1.2,4.52,.56,4.21,panel),(1.76,4.18,.51,4,black),(2.27,4,.57,3.5,steel),(2.84,3.52,.56,2.78,steel),(7.49,2.87,.43,3.45,steel),(7.92,3.51,.61,3.51,black),(8.53,3.58,.65,2.91,panel),(9.18,2.87,.24,2.43,carbon),(9.42,1.7,.21,1.54,panel)]:
  disk(0,0,z,r,h,m,N,r2)
 for z,r in [(1.79,4.21),(2.25,4.05),(3.26,3.01),(7.5,3.04),(7.88,3.56),(8.44,3.56),(9.2,2.91)]:
  ring(0,0,z,r,.17,.105,nickel,N)
 for z,r in [(3.37,2.74),(7.46,2.78),(9.63,1.42)]:ring(0,0,z,r,.09,.05,fire,N)
 for z,r in [(1.88,4.18),(8.06,3.51)]:
  for i,a in orbit(20):
   tile(r,a,z,.22,.96,.35,panel)
   if lod<2:tile(r+.14,a,z+.11,.09,.62,.079,fire if i%2 else black)
 for i,a in orbit(10):
  a+=.012
  for r,z,h,w,d,m in [(3,2.7,5.34,.32,.68,steel),(3.22,3.48,3.79,.08,.23,panel),(3.53,7.71,.97,.58,.92,panel),(3.58,2.33,.74,.63,1,steel),(4,1.52,.88,.89,1.02,carbon)]:tile(r,a,z,w,d,h,m)
  if lod<2:
   for z in [3.22,5.2,6.35,7.32]:tile(3.27,a,z,.31,.57,.09,nickel)
  for s in [-1,1]:
   u=a+s*.116
   path1=[(2.31,9.21),(2.85,9.21),(3.3,8.89),(3.36,8.41),(3.36,3.19),(3.71,2.62),(4.19,2.47)]
   if lod==2:path1=[(2.78,9.17),(3.36,8.48),(3.36,3.19),(4.09,2.47)]
   hose([P(r,u,z) for r,z in path1],.118,nickel,M)
   if lod<2:
    stack(3.5,a+s*.075,3.2,5.28,.072,bronze,M)
    for z in ([3.53,5.21,7.35,8.17] if lod==0 else [5.21]):
     stack(3.36,u,z,.13,.158,steel,M)
    hose([P(4.11,a+s*.051,2.36),P(4.36,a+s*.051,1.63),P(4.83,a+s*.066,1.51),P(4.83,a+s*.16,1.51),P(4.83,a+s*.292,1.51)],.15,panel,M)
  if lod==0:
   for z in [4.48,6.65]:hose([P(3.54,a+.63*j/6,z+.18*sin(pi*j/6)**2) for j in range(7)],.071,nickel,6)
 if lod<2:
  for z,r in [(3.69,2.14),(6.99,1.9),(7.24,2.29)]:ring(0,0,z,r,.28,.13,bronze,N)
 if lod==0:
  for i,a in orbit(10):
   a+=.012
   for s in [-1,1]:
    stack(3.23,a+s*.16,3.21,5.11,.051,oxide,6)
    for z in [3.22,3.4,5.2,6.35,7.32]:
     beam(P(3.39,a+.06*s,z+.045),P(3.46,a+.06*s,z+.045),.042,bronze,6)
    for z in [3.53,5.21,7.35,8.17]:stack(3.36,a+s*.116,z+.09,.032,.17,edge,8)
   for j in range(5):tile(3.42,a,4.13+j*.11,.08,.42,.046,edge)
   for z in [2.84,7.42]:tile(3.86,a,z,.22,.74,.59,steel,.06)
   for z in [2.94,7.61]:tile(3.99,a,z,.08,.44,.085,fire)
 disk(0,0,3.35,.81,4.25,hot,16)
 for j,a in orbit(10):stack(1.37,a,3.35,4.21,.052,fire,5)
 parts=[]
 for name,(v,f,ms) in geo.items():
  me=D.meshes.new(name);me.from_pydata(v,[],f);me.update()
  used=sorted(set(ms))
  for m in used:me.materials.append(mats[m])
  me.polygons.foreach_set('material_index',[used.index(i) for i in ms])
  o=D.objects.new('SM_'+name+'_LOD'+str(lod),me);S.collection.objects.link(o);o.select_set(True);parts.append(o)
  print('COUNT',lod,name,len(me.loop_triangles),flush=True)
 O.export_scene.gltf(filepath=str(Path.cwd()/('Reactor_LOD%d.glb'%lod)),export_format='GLB',use_selection=True,export_animations=False)
 for o in parts:D.objects.remove(o,do_unlink=True)
