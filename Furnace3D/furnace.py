"""Yujin / Furnace. Blender 4.3.2, blender -b -t 8 -P furnace.py -- overview reactor hub station plan"""
import bpy as b, math, sys, os, random
from math import sin,cos,pi,atan2,hypot
from mathutils import Vector,Quaternion
from collections import defaultdict
D=b.data;O=b.ops;C=b.context
O.wm.read_factory_settings(use_empty=True)
S=C.scene; S.unit_settings.system='METRIC'
S.render.engine='CYCLES';S.cycles.samples=14;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1;S.cycles.use_denoising=False
S.cycles.sample_clamp_indirect=2;S.cycles.use_adaptive_sampling=False
S.world=D.worlds.new('Steel sky');S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.33,.46,.66,1);bg.inputs[1].default_value=1.23
nt=S.world.node_tree
mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.44,.56,.74,1);mix.inputs[2].default_value=(.009,.017,.034,1)
nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bg.inputs[0])
S.view_settings.exposure=.65
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
rng=random.Random(11);mats=[]
def mat(name,h,metal=.65,rough=.38,glow=0):
 m=D.materials.new('M_'+name);m.use_nodes=True;m.cycles.emission_sampling='NONE'; p=m.node_tree.nodes['Principled BSDF']
 c=tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
 m.diffuse_color=c;p.inputs['Base Color'].default_value=c;p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if glow:p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=glow
 mats.append(m);return len(mats)-1
black=mat('Carbon','14181D',.3);steel=mat('Alloy','2B3440',.85,.35);panel=mat('Plate','4A5563',.75,.36);edge=mat('Nickel','9AA7B4',.8,.25)
floor=mat('Deck','333A42',.43,.55);oxide=mat('Oxide','814831');amber=mat('Safety','E56C15',.36);window=mat('Onyx','10202D',.54,.14)
fire=mat('Ember','FF7A1A',.15,.27,5);blue=mat('Signal','35C4FF',.15,.25,3);ice=mat('Cold','D0ECFF',.1,.24,4);hot=mat('Plasma','FFAF40',.1,.24,11);mint=mat('Clear','39FFBD',.2,.28,4);paint=mat('Stencil','D3D7CE',.2)
geo=defaultdict(lambda:[[],[],[]]);colors=[fire,blue]
def group(key):
 global tag
 tag=key
def emit(v,f,m):
 vs,fs,ms=geo[tag];o=len(vs);vs.extend(v);fs.extend(tuple(i+o for i in q)for q in f);ms.extend([m]*len(f))
def solid(a,c,m):
 n=len(a);emit(a+c,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m)
def poly(q,z,h,m):
 solid([(x,y,z)for x,y in q],[(x,y,z+h)for x,y in q],m)
def box(x,y,z,w,d,h,m=steel,a=0,k=0):
 u=w/2;v=d/2;k=min(k,u*.98,v*.98)
 q=[(-u,-v),(u,-v),(u,v),(-u,v)] if not k else [(-u+k,-v),(u-k,-v),(u,-v+k),(u,v-k),(u-k,v),(-u+k,v),(-u,v-k),(-u,-v+k)]
 co=cos(a);si=sin(a);poly([(x+i*co-j*si,y+j*co+i*si) for i,j in q],z,h,m)
def rad(x,y,r,a):return (x+r*cos(a),y+r*sin(a))
def disk(x,y,z,r,h,m,n=24,r2=None):
 solid(*[[(*rad(x,y,rr,i*pi*2/n),zz) for i in range(n)]for rr,zz in [(r,z),(r if r2 is None else r2,z+h)]],m)
def ring(x,y,z,r,w,h,m,n=48,span=2*pi,start=0):
 v=[];f=[]
 for i in range(n+1):
  a=start+span*i/n
  v.extend([(*rad(x,y,R,a),Z) for R,Z in [(r-w/2,z),(r+w/2,z),(r+w/2,z+h),(r-w/2,z+h)]])
  if i:
   k=4*i
   for j in range(4):f.append((k-4+j,k-4+(j+1)%4,k+(j+1)%4,k+j))
 if span<6.28:f.extend([(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)])
 emit(v,f,m)
def beam(p,q,r,m,n=8):
 u=Vector(q)-Vector(p);rot=u.to_track_quat('Z','Y')
 solid(*[[Vector(t)+rot@Vector((r*cos(2*pi*j/n),r*sin(2*pi*j/n),0))for j in range(n)]for t in [p,q]],m)
def line(x,y,X,Y,z,w,h,m):box((x+X)/2,(y+Y)/2,z,hypot(x-X,y-Y),w,h,m,atan2(Y-y,X-x))
def path(points,z,w,h,m):
 for p,q in zip(points,points[1:]):line(*p,*q,z,w,h,m)
def orbit(n):
 for i in range(n):yield i,2*pi*i/n
def light(x,y,z,c,power,r=2):
 l=D.lights.new('Local','POINT');l.energy=power;l.color=c;l.shadow_soft_size=r
 o=D.objects.new('Local',l);S.collection.objects.link(o);o.location=x,y,z
orange=(1,.185,.026);cyan=(.04,.43,1)
def crate(x,y,z=0,s=1.6):
 box(x,y,z,s,s,s,steel,k=.14)
 for a in [-1,1]:
  box(x,y,z+s*(.45+.41*a),s+.08,s+.08,s*.13,panel,k=.18)
  box(x,y+a*s*.5,z+s*.54,s*.69,.045,s*.42,black)
  box(x,y+a*(s*.5+.03),z+s*.63,s*.39,.02,.09,amber)
  box(x+s*.3*a,y,z+s*.95,.105,s+.05,.1,edge)
 box(x,y,z+s,s*.45,s*.62,.04,panel,k=.1)
def column(x,y,h=11):
 box(x,y,0,.8,.8,h,steel,k=.11)
 for z in [0,h-.8,5.4]:
  if z<h:box(x,y,z,1.18,1.18,.68,panel,k=.14);box(x,y,z+.5,1.21,1.21,.09,oxide,k=.15)
 for s in [-1,1]:
  box(x+.39*s,y,1,.07,.38,h-2,edge)
  box(x,y+.41*s,h*.65,.17,.04,1.2,ice)
def rail(x,y,X,Y,z,c=blue):
 L=hypot(X-x,Y-y);n=max(1,round(L/3))
 for i in range(n+1):box(x+(X-x)*i/n,y+(Y-y)*i/n,z,.105,.105,1.1,panel)
 for dz,r,m in [(.38,.06,steel),(.95,.11,panel),(1.06,.05,c)]:line(x,y,X,Y,z+dz,r,r,m)
def bridge(x,y,X,Y,z,w=3.5,c=blue,rails=True):
 L=hypot(X-x,Y-y);a=atan2(Y-y,X-x);u=cos(a);v=sin(a)
 line(x,y,X,Y,z-.56,w,.56,panel)
 line(x,y,X,Y,z,w-.34,.032,floor)
 for s in [-1,1]:
  p=-s*v*(w/2-.08);q=s*u*(w/2-.08)
  line(x+p,y+q,X+p,Y+q,z-.36,.21,.12,c)
  line(x+p,y+q,X+p,Y+q,z-1.02,.19,.22,steel)
  if rails:rail(x+p,y+q,X+p,Y+q,z,c)
  n=max(1,round(L/2))
  for i in range(n):
   def pos(j):return x+p+u*L*j/n,y+q+v*L*j/n,z-.89+.67*(j%2)
   beam(pos(i),pos(i+1),.105,edge,4)
 for i in range(1,int(L/2)):box(x+2*i*u,y+2*i*v,z+.033,.055,w-.35,.012,steel,a)
def wall(x,y,X,Y,h=4.8):
 a=atan2(Y-y,X-x);L=hypot(X-x,Y-y);N=max(1,round(L/3));l=L/N
 line(x,y,X,Y,0,.64,h,black)
 for i in range(N):
  u=x+(X-x)*(i+.5)/N;v=y+(Y-y)*(i+.5)/N
  box(u,v,.31,l-.1,.85,h-.62,panel if i%4 else steel,a)
  box(u,v,h-.36,l-.17,.99,.29,steel,a)
  box(u,v,h-.54,l*.72,.91,.074,fire if not i%3 else edge,a)
  if i%3==0:box(u,v,0,.36,1.2,h+.13,edge,a)
def octagon(x,y,r,d,k):return [(x-r+k,y-d),(x+r-k,y-d),(x+r,y-d+k),(x+r,y+d-k),(x+r-k,y+d),(x-r+k,y+d),(x-r,y+d-k),(x-r,y-d+k),(x-r+k,y-d)]
group('L1_Slab')
poly(octagon(80,60,80,60,14)[:-1],-2,1.94,steel)
for j in range(60):
 for i in range(80):
  x=2*i+1;y=2*j+1
  if min(x,160-x)+min(y,120-y)<16:continue
  box(x,y,-.145,1.977,1.977,.145,rng.choice([floor]*9+[steel,panel]))
for i in range(6,78,4):
 for j in range(6,57,4):
  for t in range(5):box(i*2-.7+.18*t,j*2,.002,.083,.58,.007,black)
group('L1_Perimeter')
pts=octagon(80,60,77,57,13)
for p,q in zip(pts,pts[1:]):wall(*p,*q,6.5)
for v in (5.5,10.5):
 pts=octagon(80,60,80-v,60-v,12)
 path(pts,.015,.15,.02,amber)
for y in [30,60,90]:
 for s in [-1,1]:
  for x,X in [(9,71),(89,151)]:
   line(x,y+s*2.6,X,y+s*2.6,.01,.12,.02,steel)
   for i in range(x,X-1,4):box(i+1,y+s*2.6,.038,1.9,.075,.02,fire if i<80 else blue)
 for x in range(10,151,10):
  if (y==60 and (abs(x-30)<15 or abs(x-130)<15)) or 70<=x<=90:continue
  crate(x,y+(-1 if x%20 else 1)*1.83)
for x in [8,152]:
 for y in range(20,105,10):
  if y%20:box(x,y,0,2,.5,1,oxide)
  else:crate(x,y)
for x in range(25,146,10):
 for y in (8,112):
  if abs(x-80)>12:box(x,y,0,2,.5,1,panel);box(x,y,.86,2.05,.56,.13,amber)
# Partition utility rooms while leaving horizontal routes and north/south circulation.
for flip in (0,1):
 for row in (0,1):
  def pt(x,y):return (160-x if flip else x,120-y if row else y)
  for x,y,u,v in [(15,16,15,25),(15,15,35,15),(20,26,36,26),(39,15,39,24),(46,15,64,15),(45,16,45,24),(63,15,63,25),(50,26,58,26),(48,34,63,34),(63,34,63,45),(49,39,49,50),(55,49,59,49),(18,34,30,34),(14,35,14,42),(34,35,41,35),(67,18,67,27),(67,35,67,46),(67,51,67,56)]:
   wall(*pt(x,y),*pt(u,v),rng.choice([3.4,4.8,5.7]))
  for x,y in [(51,20),(56,22),(58,40),(53,43),(62,54),(24,39)]:crate(*pt(x,y))
  for x,y in [(51,18),(59,24),(57,38),(52,46),(62,52)]:crate(*pt(x,y),s=.76)
for X,c in [(30,fire),(130,blue)]:
 group('L1_Hall_'+str(X))
 for r,w,m in [(7.8,.18,edge),(8.2,.09,c),(11.8,.2,steel),(15.7,.14,amber)]:ring(X,60,.02,r,w,.025,m,80)
 for i,a in orbit(72):
  box(*rad(X,60,8.6,a),.05,.52 if i%3==0 else .23,.085,.02,c if i%3==0 else edge,a)
 for i,a in orbit(16):
  t=a+pi/16;x,y=rad(X,60,17.4,t)
  if abs(x-X)<4 or abs(y-60)<3:continue
  column(x,y,14)
  for j in [-1,1]:
   xx,yy=rad(x,y,.65,a+j*pi/2)
   disk(xx,yy,0,.16,13,oxide,10)
  if i%4 in (1,2):
   u,v=rad(X,60,18,a);p,q=rad(X,60,18,a+pi/8);wall(u,v,p,q,9.5)
 group('L2_Catwalk_'+str(X))
 for r,w,h,z,m in [(16,4,.61,5.39,panel),(14.1,.17,.14,5.7,c),(17.9,.2,.22,5.71,edge)]:ring(X,60,z,r,w,h,m,64)
 for i,a in orbit(32):
  if i%8 not in (0,7):rail(*rad(X,60,14,a),*rad(X,60,14,a+pi/16),6,c)
  box(*rad(X,60,16,a),6,3.9,.08,.012,steel,a)
 group('L3_Crown_'+str(X))
 for r,z,w,h,m in [(17.5,13.6,1.2,.65,steel),(17,13.65,.13,.15,c),(17,14.55,.53,.34,edge),(12,16.8,.7,.6,steel),(11.64,16.82,.12,.14,ice)]:
  ring(X,60,z,r,w,h,m,48)
 for i,a in orbit(24):
  beam((*rad(X,60,17.5,a),14),(*rad(X,60,12,a),17),.27,panel,6)
  beam((*rad(X,60,17.5,a),14),(*rad(X,60,12,a+pi/12),17),.115,edge,6)
 for s in [-1,1]:
  t=X+(14 if X==30 else -14);y=60+s*6
  group('L1_Signs_'+str(X))
  box(t,y,0,1.6,.36,3,black,k=.1)
  for f in [-1,1]:
   def glyph(points):
    for (u,v),(i,j) in zip(points,points[1:]):beam((t+f*u,y-f*.24,v),(t+f*i,y-f*.24,j),.085,c)
   if X==30:glyph([(-.52,.62),(0,2.47),(.52,.62)]);glyph([(-.34,1.25),(.34,1.25)])
   else:glyph([(-.46,.62),(-.46,2.4),(.22,2.4),(.46,2.22),(.46,1.8),(.19,1.54),(-.46,1.54),(.19,1.54),(.49,1.3),(.49,.89),(.22,.62),(-.46,.62)])
  box(t,y,2.86,1.66,.47,.09,c)
  box(t,y-s*2,0,.22,3,1.4,window);box(t,y-s*2,1.4,.25,3,.07,c)
group('L1_A_Reactor')
x=30;y=60
for z,r,h,m,r2 in [(0,7,.38,steel,7),(.38,7,.55,panel,6.45),(.93,6.45,.27,edge,6.45),(1.2,4.8,.55,black,4.45),(1.75,4.42,.23,oxide,4.42),(1.98,3.8,.7,steel,3.35),(2.68,2.16,5.15,oxide,2.16),(7.83,3.25,.82,panel,3.65),(8.65,3.7,.32,black,3.7),(8.97,3.58,.23,edge,3.31)]:
 disk(x,y,z,r,h,m,64,r2)
for z,r,m in [(.42,6.95,fire),(1.23,5.6,fire),(1.28,4.9,edge),(2.27,4,amber),(2.6,3.8,edge),(2.95,2.8,hot),(4.4,3.5,oxide),(6.7,3.5,edge),(7.6,2.7,hot),(8.45,3.65,fire),(9.21,2.8,fire),(9.24,2,black),(10.1,1.5,fire)]:
 ring(x,y,z,r,.2,.14,m,64)
for i,a in orbit(12):
 p,q=rad(x,y,3.15,a)
 box(p,q,2,.49,.42,6.6,steel,a,.07)
 for r in (2.7,3.54):
  u,v=rad(x,y,r,a);disk(u,v,2.2,.16,5.9,oxide if r>3 else edge,12)
  for z in [2.8,4.4,6.7,7.45]:disk(u,v,z,.24,.18,panel,12)
 box(*rad(x,y,3.42,a),3.25,.09,.1,3.1,fire,a)
 box(*rad(x,y,4.08,a),1.25,1.77,.83,.95,panel,a,.12)
 for z in [1.7,8.33]:
  beam((*rad(x,y,3.54,a),z),(*rad(x,y,4.62 if z<3 else 2.4,a),z+.74),.19,edge)
for i,a in orbit(40):
 box(*rad(x,y,2.18,a),2.63,.1,.09,rng.uniform(1.6,5.1),hot,a)
 box(*rad(x,y,6.12,a),1.2,.58,.17,.042,steel,a+.35)
for i,a in orbit(6):
 light(*rad(x,y,3.95,a),4.9,orange,620,1.7)
for u in [22,38]:
 for v in [52,68]:
  box(u,v,0,2.5,1,.37,steel)
  for s in [-1,1]:
   disk(u+s,v,.36,.26,1.45,oxide,12)
   for z in [.55,1.38]:disk(u+s,v,z,.33,.18,edge,12)
  beam((u-1,v,1.76),(u+1,v,1.76),.24,oxide,12)
  disk(u,v,1.65,.33,.5,steel)
  ring(u,v,2.16,.39,.085,.09,amber)
  path([(u,v),(u,60),(x,60)],.06,.22,.14,oxide)
group('L1_B_DataTower')
for z,r,h,m in [(0,5,.36,panel),(.36,4.5,.44,black),(.8,3.65,.24,edge),(1.04,3.2,.58,steel)]:
 disk(130,60,z,r,h,m,12,r-.25);ring(130,60,z+.1,r,.12,.08,blue,48)
box(130,60,1.5,3.6,3.6,8.5,window,k=.55)
for i,a in orbit(8):
 for j in [-1,0,1]:
  u,v=rad(130,60,2.13,a+j*.146);z=9.8-.7*abs(j)
  box(u,v,1.2,.37,.25,z-1,edge if not j else panel,a)
  box(*rad(130,60,2.34,a+j*.146),2.2,.06,.08,z-2.35,blue,a)
 for z in [1.8,3.7,6,8.9]:box(*rad(130,60,2.21,a),z,.83,1.24,.42,steel,a,.1)
for z,r in [(9.65,4.1),(10.1,4.08),(8.7,3.2),(11.6,1.5)]:
 ring(130,60,z,r,.15,.12,blue,64);ring(130,60,z-.18,r,.18,.09,edge,64)
disk(130,60,10,1.65,2.2,steel,8,.27);disk(130,60,12.2,.16,1.8,blue,8,.02)
for i,a in orbit(8):
 u,v=rad(130,60,10,a+pi/8)
 box(u,v,0,1.2,.8,2.2,black,a,.09)
 for j in range(7):
  box(u,v,.25+j*.26,1.25,.86,.19,panel,a)
  box(*rad(u,v,.45,a+pi/2),.3+j*.26,.7,.06,.055,blue,a)
for i,a in orbit(4):light(*rad(130,60,3.3,a),4,cyan,1050)
for z in [0,1,5.9]:disk(130,72,z,2.5,.35,steel);ring(130,72,z+.35,2.24,.15,.12,blue)
for i,a in orbit(6):disk(*rad(130,72,2,a),0,.22,6.7,panel,10)
disk(130,72,0,.32,7,blue);light(130,72,4,cyan,750)
group('L1_Station')
box(80,60,0,3.6,80,.16,black)
for s in [-1,1]:
 x=80+s*1.53
 box(x,60,.16,.21,80,.09,edge);box(x+s*.19,60,.16,.1,80,.06,blue)
 box(80+s*4,60,.01,3.92,80,.12,panel)
 for j in range(20):
  y=22+j*4
  if abs(y-60)>4 and abs(y-30)>3 and abs(y-90)>3:
   x=80+s*6;box(x,y,0,.2,3.9,2.5,window)
   box(x,y,2.42,.27,3.95,.14,panel);box(x,y,1.66,.24,3.51,.069,fire)
   box(x,y+1.92,0,.32,.2,2.6,edge)
  if j%2==0:box(80+s*8.6,y,.01,.8,2,1.1,steel);box(80+s*8.6,y,1.08,.84,2.04,.1,amber)
 for y in [40,80]:
  disk(80+6*s,y,0,.2,3,steel);disk(80+6*s,y,3,.23,.57,mint)
for i in range(80):box(80,20+i,.16,2.7,.19,.05,panel)
for y,L in [(68,18),(48,20),(28,20)]:
 group('L1_Maglev_'+str(y))
 front=y+L/2;back=y-L/2+.07;end=front-(5 if y==68 else .07)
 profile=[(-1.18,.38),(1.18,.38),(1.6,.83),(1.6,3.17),(1.08,4.05),(-1.08,4.05),(-1.6,3.17),(-1.6,.83)]
 def section(Y,w,h):return [(80+u*w,Y,.38+(z-.38)*h)for u,z in reversed(profile)]
 solid(section(back,1,1),section(end,1,1),panel)
 if y==68:
  solid(section(end,1,1),section(front-1,.82,.47),steel);solid(section(front-1,.82,.47),section(front,.64,.29),panel)
  for s in [-1,1]:
   beam((80+s*1.12,end,3.94),(80+s,front-.6,1.64),.052,fire)
   beam((80+s*.83,front,1.14),(80+s*.29,front,1.14),.08,ice)
  solid([(79,end+.31,3.92),(81,end+.31,3.92),(80.84,end+3.6,2.32),(79.16,end+3.6,2.32)],[(79,end+.31,3.76),(81,end+.31,3.76),(80.84,end+3.6,2.16),(79.16,end+3.6,2.16)],window)
 for s in [-1,1]:
  for z,m in [(.65,blue),(1.18,amber),(3.1,fire)]:box(80+s*1.58,(end+back)/2,z,.09,end-back,.087,m)
  for j in range(int((end-back)/2)):
   t=back+1+j*2
   box(80+s*1.6,t,1.79,.09,1.72,1.06,window,k=.035)
   box(80+s*1.62,t-.95,.99,.08,.08,2,edge)
   box(80+s*1.655,t,2.68,.04,1.3,.032,ice)
  for t in [back+2,end-2]:box(80+s*1.4,t,.29,.55,3,.38,steel);box(80+s*1.64,t,.31,.15,2.7,.14,blue)
 for t in range(int(back+2),int(end-1),4):
  box(80,t,4.05,1.86,2.74,.15,steel,k=.17)
  for j in range(6):box(80,t-.68+j*.26,4.2,1.48,.11,.05,black)
for s in [-1,1]:
 y=60+s*50;group('L1_Spawn_'+str(y))
 box(80,y,.01,16,10,.09,steel,k=.6)
 wall(72,y+4.8*s,88,y+4.8*s,5)
 for t in [-1,1]:
  wall(80+7.8*t,y-4.8,80+7.8*t,y+4.8,5)
  wall(80+t*4,y-s*5,80+t*8,y-s*5,5)
  box(80+4*t,y-s*5,0,.7,.85,5.2,panel)
  box(80+3.66*t,y-s*5,0,.11,.9,5,fire)
  box(80+6*t,y-s*3,.1,1.2,.8,1.8,steel)
  box(80+6*t,y-s*2.58,1,.95,.05,.7,blue)
  for h in (-1,1):
   disk(80+t*5.3,y+h,0,.75,1.2,panel)
   ring(80+t*5.3,y+h,1.2,.68,.09,.08,blue)
 box(80,y-s*5,5,9,1,.5,panel);box(80,y-s*5,4.9,8,.84,.1,fire)
 for i in range(17):box(76+i*.5,y-s*5,.1,.023,.025,4.8,fire)
 box(80,y+s*4,.1,10,.8,3.5,window)
 for i in range(10):
  box(75.5+i,y+s*3.55,.25,.8,.12,3,panel)
  box(75.5+i,y+s*3.45,2.94,.65,.04,.12,fire)
 for j in range(-2,3):
  disk(80+1.6*j,y,.1,.6,.2,edge);ring(80+1.6*j,y,.31,.54,.08,.03,fire)
 light(80,y-s*3,2,orange,900)
group('L1_Energy')
for x in (19,25,31):
 for y in (96,103):
  disk(x,y,0,1,3.5,panel)
  for z in (.32,2.78,3.3):disk(x,y,z,1.07,.13,fire if z==2.78 else steel)
  disk(x,y,3.5,.66,.28,steel)
  beam((x,y,3.72),(x,99.5,3.72),.15,oxide)
 box(x,107,0,2.5,1.2,1.5,oxide,k=.2)
 for j in range(6):box(x-1+j*.4,107,1.5,.13,1,.08,steel)
for y in (95,99,103,107):
 box(35,y,0,2.5,1.5,2.5,steel,k=.1);disk(35,y,2.5,.64,.1,black);ring(35,y,2.61,.55,.08,.08,blue)
group('L1_Freight')
for x in [130,139]:
 for y in [18,22,26]:
  box(x,y,0,6,2.4,2.6,oxide if y!=22 else panel,k=.1)
  for j in range(14):box(x-2.6+j*.4,y,0,.1,2.49,2.64,steel)
  for t in [-1,1]:box(x+t*2.85,y,0,.21,2.52,2.72,amber)
for x in [127,134,141,147]:
 for y in [12,30-1.7]:
  for j in range(4):box(x,y,j*.94,4,1,.14,panel)
  for s in [-1,1]:box(x+s*1.92,y,0,.13,1,3,amber)
for y in [18,24]:
 disk(146,y,0,.9,.7,black);beam((146,y,.7),(147,y,2.8),.42,amber);beam((147,y,2.8),(144.6,y,3.9),.32,amber)
 for x,z in [(147,2.8),(144.6,3.9)]:beam((x,y-.5,z),(x,y+.5,z),.46,panel)
for x in [12,149]:
 for j in range(6):
  y=(84 if x==12 else 34)+j*1.35;disk(x,y,0,.4,1.2,oxide,12);disk(x,y,.87,.42,.14,edge,12)
group('L2_Galleries')
for x in (56,104):
 bridge(x,24,x,96,6,4,blue,False)
 for y in (24,36,48,60,72,84,96):
  column(x+1.5,y)
 for y in (30,90):bridge(x,y,80+(-9 if x==56 else 9),y,6)
 for y in (44,60,76):
  bridge(x,y,x+(-13 if x==56 else 13),y,6,3.5,blue,False)
for x in (71,89):
 bridge(x,21,x,99,6,3.4,blue,False)
 for y in [22,34,46,58,70,82,94]:column(x+(-1.44 if x==71 else 1.44),y,6)
 for y in [21,36,51,66,81]:rail(x+(1.6 if x<80 else -1.6),y,x+(1.6 if x<80 else -1.6),y+10,6)
for y in [33,87]:bridge(71,y,89,y,6,4)
for x in (18,42,118,142):
 bridge(x,44 if x in (18,142) else 76,x,50 if x in (18,142) else 70,6,3.5,blue,False)
group('L3_Skyway')
for x in (56,104):
 bridge(x,15,x,105,11,3.5,blue,False)
 for y in [16,33,49,64,78,94]:
  for dx in [-1.65,1.65]:
   if (x,y,dx) in [(56,33,1.65),(104,78,-1.65)]:continue
   rail(x+dx,y,x+dx,y+9,11)
bridge(56,60,104,60,11)
for x in [56,104]:
 u=30 if x==56 else 130
 bridge(x,60,u+(11 if x==56 else -11),60,11,3.5,blue,False)
 ring(u,60,10.51,11,3.5,.49,panel,48)
 for r in (9.3,12.7):
  ring(u,60,11,r,.12,.1,blue,48)
  ring(u,60,12,r,.12,.1,edge,48,2*pi-.5,.25 if x==56 else pi+.25)
  for j,a in orbit(24):box(*rad(u,60,r,a),11,.13,.13,1,panel)
 for j,a in orbit(8):column(*rad(u,60,11,a+pi/8),11)
p=octagon(80,60,66,45,13)
for a,bp in zip(p,p[1:]):
 bridge(*a,*bp,11,3.5,blue,False)
 for j in range(math.ceil(math.dist(a,bp)/13)):
  t=j/math.ceil(math.dist(a,bp)/13);column(a[0]+t*(bp[0]-a[0]),a[1]+t*(bp[1]-a[1]))
for x,X in [(14,19),(141,146)]:bridge(x,60,X,60,11)
for x,y in [(44,44),(116,44),(80,82)]:
 group('L1_Lift_'+str(x))
 for dx in [-1.8,1.8]:
  for dy in [-1.8,1.8]:
   box(x+dx,y+dy,0,.4,.4,12,panel);box(x+dx,y+dy,0,.42,.14,11.8,blue)
 for z in [0,5.65,10.65]:
  for dx in [-1.88,1.88]:box(x+dx,y,z,.23,4,.35,edge)
 box(x,y,.01,3,3,.16,steel);box(x,y,12,4,4,.35,panel,k=.28)
 if x!=80:
  group('L3_LiftDock_'+str(x));bridge(x,44,56 if x<80 else 104,44,11,3.5,blue,False)
 else:
  group('L2_LiftDock');bridge(71,82,89,82,6,3.5,blue,False)
group('L2_Stairway')
for x,base,s in [(56,30,1),(104,90,-1)]:
 for j in range(30):
  z=6+(j+1)/6;y=base+s*(j+.5)*.28
  box(x+3*s,y,z-.19,2.4,.29,.19,panel)
  box(x+3*s,y-s*.12,z,2.4,.05,.01,amber if j%5==0 else edge)
 for t in (-1,1):
  X=x+3*s+1.2*t
  for h in (5.9,7.04):beam((X,base,h),(X,base+s*8.4,h+5),.095,edge)
  for j in range(6):box(X,base+s*1.68*j,6+j,.1,.1,1.08,steel)
 bridge(x,base+s*9.7,x+4.25*s,base+s*9.7,11,2.6,blue,False)
group('L1_Stairs')
for x,y,s in [(18,44,1),(42,76,-1),(118,76,-1),(142,44,1),(64,52,1),(96,68,-1),(71,21,1),(89,99,-1)]:
 for j in range(36):
  h=(j+1)/6;Y=y-s*(35.5-j)*.28
  box(x,Y,h-.19,2.4,.29,.19,panel);box(x,Y-s*.12,h,2.4,.045,.014,amber if j%6==5 else edge)
 for t in [-1,1]:
  for z in [-.22,1.03]:beam((x+t*1.2,y-10.08*s,z),(x+t*1.2,y,z+6),.09,edge)
  for j in range(7):box(x+t*1.2,y-s*1.68*j,5.88-j,.1,.1,1.18,steel)
 if x in (64,96):
  group('L2_Landing_'+str(x));bridge(x,y,71 if x==64 else 89,y,6,3,blue,False);group('L1_Stairs')
# Upper gallery shell and service conduits
for X,c in [(30,fire),(130,blue)]:
 group('L3_Clerestory_'+str(X))
 for j,a in orbit(32):
  p,q=rad(X,60,18.4,a+pi/32)
  box(p,q,7.25,.34,3.61,6.38,steel,a+pi/32)
  box(p,q,9.4,.56,3.35,3.21,window,a+pi/32)
  box(p,q,8.72,.64,3.5,.11,c,a+pi/32)
  for offset in [-1,0,1]:
   box(*rad(X,60,18.03,a+pi/32+.063*offset),9.2,.21,.12,3.83,edge,a+pi/32)
  if j%4==0:
   light(*rad(X,60,15.4,a),9,cyan if X==130 else orange,320,1.8)
 for r,z,w,m in [(17.6,7.5,.35,oxide),(17.8,8.12,.29,edge),(17.8,13,.32,panel),(17.7,13.4,.12,c),(12.8,16.28,.31,edge),(12.7,16.15,.1,c)]:
  ring(X,60,z,r,w,w,m,64)
 for j,a in orbit(16):
  for rr in (15.1,16.1):
   box(*rad(X,60,rr,a),5.25,.2,2.6,.09,ice,a)
  box(*rad(X,60,15.8,a),5.05,2.7,.35,.32,steel,a)
  box(*rad(X,60,10.85,a),10.35,.24,1.87,.16,c,a)
 group('L1_Guidance_'+str(X))
 for j,a in orbit(8):
  for s in [-1,1]:
   p=rad(X,60,10.25,a+s*.045);q=rad(X,60,9.67,a)
   line(*p,*q,.07,.13,.02,paint)
  for r in [10.7,11.05,11.4]:box(*rad(X,60,r,a),.07,.13,1.02,.03,amber,a+.24)
 for j,a in orbit(2):
  u,v=rad(X,60,6.8,a+pi/2)
  box(u,v,0,2,.9,1.2,steel,k=.09);box(u,v,1.2,1.7,.76,.08,c)
group('L2_StationRoof')
for x in [74,86]:
 for y in [27,51,74,93]:
  box(x,y,8.8,3.3,15,.36,panel,k=.32)
  for s in [-1,1]:
   box(x+s*1.42,y,8.66,.23,14.8,.14,ice)
   box(x+s*1.51,y,9.16,.09,14.5,.055,amber)
  for j in range(7):
   box(x,y-6+j*2,9.16,2.43,1.74,.07,steel,k=.13)
  for Y in [y-6,y+6]:
   box(x,Y,0,.36,.36,8.8,steel)
   for s in [-1,1]:beam((x,Y,7.3),(x+s*1.48,Y,8.8),.14,edge,4)
for y in [23,42,63,78,97]:
 for z in [7.3,7.75]:
  box(80,y,z,12,.23,.21,panel)
 for t in range(12):beam((74+t,y,7.3),(75+t,y,7.86),.07,edge,4)
 box(80,y,7.21,10,.1,.09,ice)
group('L1_TrackLamps')
for x in [76.8,83.2]:
 for y in [25,35,45,55,65,75,85,95]:
  box(x,y,.15,.1,7.8,.025,fire);light(x,y,1.6,cyan,80,1.1)
group('L1_Foundry')
for j,a in orbit(12):
 p,q=rad(30,60,3.75,a)
 for z in [2.84,7.42]:
  box(p,q,z,.67,.83,.59,steel,a,.13)
  box(*rad(30,60,4.1,a),z+.29,.08,.39,.09,fire,a)
 for k in range(6):
  box(*rad(30,60,3.67,a),5.1+k*.17,.2,.35,.08,edge,a)
for j,a in orbit(64):
 box(*rad(30,60,3.95,a),1.65,.4,.14,.6,oxide,a)
for i in range(420):
 a=rng.random()*pi*2;r=rng.uniform(2.35,4.9)
 disk(*rad(30,60,r,a),rng.uniform(2.1,8.62),.014,rng.uniform(.03,.13),hot,4)
# Assemble by zone. Use real mesh geometry, with render-only bevels.
for name,(v,f,ms) in geo.items():
 lay=name[:2];collection=D.collections.get(lay)
 if not collection:collection=D.collections.new(lay);S.collection.children.link(collection)
 mesh=D.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',ms)
 o=D.objects.new('SM_'+name+'_Intact',mesh);collection.objects.link(o)
 if name!='L1_Slab':
  mod=o.modifiers.new('Edge','BEVEL');mod.width=.028;mod.segments=1;mod.limit_method='ANGLE';mod.angle_limit=.58;mod.harden_normals=True
print('ZONES',len(geo),sum(len(g[0]) for g in geo.values()),flush=True)
O.object.select_all(action='DESELECT')
for o in S.objects:
 if o.type=='MESH':o.select_set(True)
O.export_scene.gltf(filepath=os.path.abspath('Furnace.glb'),use_selection=True,export_format='GLB',export_apply=False,export_animations=False)
O.object.select_all(action='DESELECT')
def sun(loc,target,energy,color):
 d=D.lights.new('Key','SUN');d.energy=energy;d.angle=.12;d.color=color
 o=D.objects.new('Key',d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sun((-60,-70,150),(0,0,0),4.5,(1,.87,.74))
sun((70,55,40),(0,0,0),1.6,(.6,.78,1))
for x in [74,86]:
 for y in [36,54,72,90]:light(x,y,5,(.5,.78,1),400)
O.object.camera_add();cam=C.object;S.camera=cam;cam.data.clip_end=600
S.use_nodes=True;nodes=S.node_tree.nodes;nodes.clear()
inp=nodes.new('CompositorNodeRLayers');out=nodes.new('CompositorNodeComposite');gl=nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.3;gl.size=7;gl.mix=-.2
S.node_tree.links.new(inp.outputs[0],gl.inputs[0]);S.node_tree.links.new(gl.outputs[0],out.inputs[0])
views={'overview':((122,-154,216),(80,60,3),0,201),'plan':((80,60,220),(80,60,0),0,168),'reactor':((39.2,48.5,2.15),(30,60,5.6),21,0),'hub':((118,52,2.7),(130,60,6.3),20,0),'station':((76.25,80.75,2.18),(81,70,2.68),26,0)}
def camera(k):
 p,t,l,scale=views[k];cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO' if scale else 'PERSP';cam.data.ortho_scale=scale or 10;cam.data.lens=l or 35
 S.render.resolution_x=1440;S.render.resolution_y=1120 if k=='plan' else 936 if scale else 810
 S.render.resolution_percentage=int(os.getenv('SIZE','100'));S.cycles.samples=int(os.getenv('SPP','14'))
 S.render.filepath=os.path.abspath(k+'.png')
camera('overview')
for a in C.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_end=900;v.region_3d.view_perspective='CAMERA';v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
O.wm.save_as_mainfile(filepath=os.path.abspath('Furnace.blend'),compress=True)
for k in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []):
 camera(k);O.render.render(write_still=True)
