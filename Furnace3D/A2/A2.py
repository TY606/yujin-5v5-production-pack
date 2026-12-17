"""Furnace A2. Blender 4.3.2. blender -b -t 8 -P A2.py -- hall core"""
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
mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.44,.56,.74,1);mix.inputs[2].default_value=(.004,.008,.018,1)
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
from math import radians
tau=2*pi
R=rng.uniform
warm=mat('Filament','FF6415',.12,.25,18);white=mat('Arc','FFE1A0',0,.1,65)
sky=mat('Skylight','92CFFF',0,.2,3)
bronze=mat('HeatShield','936241',.87,.32)
wet=mat('OiledTile','344052',.65,.21)
carbon=mat('Weave','242A31',.52,.61)
nickel=mat('Machined','77838D',.9,.26)
dust=mat('Coal','191D21',.6,.48)
def texture(m):
 nt=m.node_tree;ns=nt.nodes;link=nt.links.new;p=ns.get('Principled BSDF')
 def new(t,u,v):
  o=ns.new('ShaderNode'+t);o.location=(u,v);return o
 coord=new('TexCoord',-1260,200)
 def noise(sc,y,det=4):
  t=new('TexNoise',-1030,y);link(coord.outputs['Object'],t.inputs[0]);t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;t.inputs['Roughness'].default_value=.67;return t
 macro=noise(2.2 if m==wet else 4.6,140)
 grain=noise(51,-190,2)
 def ramp(source,u,v,lo,hi,colors):
  t=new('ValToRGB',u,v);link(source,t.inputs[0]);l,h=t.color_ramp.elements
  l.position=lo;h.position=hi;l.color,h.color=colors;return t.outputs[0]
 c=tuple(m.diffuse_color)[:3];low,high=(.065,.28) if m==wet else (.22,.61)
 link(ramp(macro.outputs[0],-600,90,.31,.69,[(low,)*3+(1,),(high,)*3+(1,)]),p.inputs['Roughness'])
 link(ramp(macro.outputs[0],-640,420,.24,.7,[tuple(t*.46 for t in c)+(1,),tuple(t*1.6+.011 for t in c)+(1,)]),p.inputs['Base Color'])
 bump=new('Bump',-315,-130);bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.0015 if m==wet else .0025;link(grain.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
for k in [black,steel,panel,edge,oxide,bronze,wet,carbon,nickel,dust]:texture(mats[k])
def P(r,a,z):return (r*cos(a),r*sin(a),z)
def tile(r,a,z,w,d,h,m,k=0):box(*P(r,a,z),w,d,h,m,a,k)
def band(r,z,w,h,m,n=96):ring(0,0,z,r,w,h,m,n)
def circle(r,z,h,m,r2=None):disk(0,0,z,r,h,m,96,r2)
def hose(points,r,m,n=9):
 pts=list(map(Vector,points));v=[];f=[];axis=None
 for i,p in enumerate(pts):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  axis=d.orthogonal().normalized() if axis is None else (axis-d*axis.dot(d)).normalized()
  y=d.cross(axis)
  for j in range(n):
   u=tau*j/n;v.append(p+r*(axis*cos(u)+y*sin(u)))
   if i:
    h=i*n+j;k=i*n+(j+1)%n;f.append((h-n,k-n,k,h))
 emit(v,f,m)
def bend(a,r,z,dr,dz,rr,m):
 hose([P(r+dr*(1-cos(pi*j/16)),a,z+dz*sin(pi*j/16)) for j in range(9)],rr,m,12)
def stack(r,a,z,h,w,m,n=12):
 disk(*P(r,a,z),w,h,m,n)
def segment(r,z,w,h,m,count,gap=.035,off=0):
 for i,a in orbit(count):ring(0,0,z,r,w,h,m,max(3,96//count),tau/count-gap,a+off+gap/2)
def fence(r,z,a,l,n):
 for h,w,m in [(.12,.065,steel),(.47,.024,edge),(.88,.038,nickel)]:ring(0,0,z+h,r,w,w,m,n*3,l,a)
 for i in range(n+1):stack(r,a+l*i/n,z,.92,.042,panel,6)
group('01_Foundation')
for z,r,h,m,r2 in [(0,7,.15,black,7),(.15,7,.21,panel,6.83),(.36,6.8,.57,steel,6.8),(.93,6.8,.22,panel,6.63),(1.15,6.62,.05,black,6.62)]:circle(r,z,h,m,r2)
for z,r,w,h,m in [(.1,6.99,.09,.08,nickel),(.31,6.91,.12,.07,bronze),(.42,6.8,.17,.05,edge),(.86,6.81,.13,.12,black),(.92,6.86,.06,.04,nickel),(1.17,6.59,.08,.07,edge),(1.18,5.8,.2,.04,bronze),(1.18,5.54,.08,.04,edge)]:band(r,z,w,h,m)
for r,w in [(6.2,.61),(5.1,.75),(4.5,.36)]:segment(r,1.185,w,.045,panel,48,.005)
for i,a in orbit(48):
 tile(6.82,a,.48,.16,.76,.34,panel,.05);tile(6.92,a,.55,.05,.53,.17,black)
 for j in range(4):tile(6.96,a+(j-1.5)*.014,.6,.034,.047,.085,fire if i%4==0 else edge)
 stack(6.41,a,1.226,.04,.052,nickel,6)
for i,a in orbit(16):
 tile(6.85,a,0,.56,.27,.99,steel,.05);tile(7.12,a,.3,.07,.12,.45,bronze)
for a in [radians(-64),radians(116)]:
 for i in range(8):
  r=8.94-i*.285;tile(r,a,0,.293,2.15,(i+1)*.15,panel)
  tile(r+.116,a,(i+1)*.15,.039,2.14,.014,amber if i%3==1 else edge)
 for t in [-1,1]:
  def st(r,h):return Vector(P(r,a,h))+Vector(P(1.12,a+t*pi/2,0))
  for h in [.03,.96]:beam(st(9.08,h),st(6.73,h+1.22),.045,nickel)
  for j in range(4):beam(st(9.06-j*.76,.39*j),st(9.06-j*.76,.39*j+.98),.04,steel)
for a in [-.87,2.27]:fence(6.52,1.22,a,2.63,15)
group('02_Armature')
for z,r,h,r2,m in [(1.2,4.52,.19,4.52,steel),(1.39,4.52,.37,4.21,panel),(1.76,4.18,.51,4,black),(2.27,4,.32,3.66,steel),(2.59,3.66,.25,3.5,nickel),(2.84,3.52,.41,2.94,steel),(3.25,2.94,.15,2.78,black),(7.49,2.87,.43,3.45,steel),(7.92,3.51,.61,3.51,black),(8.53,3.58,.25,3.43,panel),(8.78,3.44,.4,2.91,steel),(9.18,2.87,.24,2.43,carbon),(9.42,1.7,.21,1.54,panel)]:
 circle(r,z,h,m,r2)
for z,r in [(1.32,4.53),(1.79,4.21),(2.25,4.05),(2.77,3.67),(3.26,3.01),(7.5,3.04),(7.88,3.56),(8.44,3.56),(8.72,3.52),(9.2,2.91)]:
 band(r,z,.17,.105,nickel)
 band(r-.035,z-.086,.14,.046,bronze)
for z,r in [(1.88,4.18),(8.06,3.51)]:
 segment(r,z,.23,.32,panel,24,.021)
 for i,a in orbit(24):
  a+=pi/24
  tile(r+.12,a,z+.045,.07,.67,.22,dust)
  for j in range(3):tile(r+.165,a,z+.067+.071*j,.015,.58,.028,fire if i%3==0 else edge)
for z,r in [(3.37,2.74),(7.46,2.78),(9.63,1.42)]:band(r,z,.09,.05,warm)
for i,a in orbit(10):
 group('03_Ribs')
 a+=.012
 for r,z,h,w,d,m in [(3.0,2.7,5.34,.32,.68,steel),(3.19,2.79,5.34,.09,.43,black),(3.25,3.48,3.79,.08,.23,panel),(3.31,4.76,1.23,.08,.09,bronze),(3.53,7.71,.97,.58,.92,panel),(3.79,7.92,.61,.21,.64,steel),(3.58,2.33,.74,.63,1,steel),(4,1.52,.88,.89,1.02,carbon)]:
  tile(r,a,z,w,d,h,m,.05)
 for z in [3.22,3.4,5.2,6.35,7.32]:
  tile(3.27,a,z,.31,.57,.09,nickel)
  for s in [-1,1]:beam(P(3.39,a+.06*s,z+.045),P(3.46,a+.06*s,z+.045),.042,bronze,6)
 for j in range(5):tile(3.42,a,4.13+j*.11,.08,.42,.046,edge)
 group('04_Pipework')
 for s in [-1,1]:
  for a2,r,w,m in [(a+s*.116,3.36,.108,nickel),(a+s*.079,3.51,.072,bronze),(a+s*.16,3.23,.052,oxide)]:
   stack(r,a2,3.19,5.22,w,m)
   bend(a2,r,8.41,-.72,.81,w,m)
   bend(a2,r,3.19,.81,-.72,w,m)
   beam(P(r-.72,a2,9.22),P(2.23,a2,9.22),w,m)
   for z in [3.53,5.21,7.35,8.17]:
    stack(r,a2,z,.12,w*1.31,steel)
    stack(r,a2,z+.092,.03,w*1.39,edge)
  a2=a+s*.051
  bend(a2,4.11,2.19,.72,-.68,.165,panel)
  stack(4.11,a2,2.18,.26,.21,nickel)
  hose([P(4.83,a2+s*.24*j/14,1.51)for j in range(15)],.165,steel)
  for t in [.046,.172,.232]:beam(P(4.83,a2+s*t,1.51),P(4.83,a2+s*(t+.024),1.51),.204,bronze if t==.172 else edge,12)
 for z in [4.48,6.65]:
  if i%2==0:
   hose([P(3.54,a+.63*j/19,z+.18*sin(pi*j/19)**2) for j in range(20)],.071,nickel)
for j in range(5):band(2.27-j*.15,9.4,.08,.047,edge if j%2 else steel)
group('05_Containment')
for z,r in [(3.48,2.4),(3.72,2.14),(3.94,1.85),(6.99,1.9),(7.24,2.29)]:
 band(r,z,.32,.135,bronze);band(r-.15,z+.092,.05,.042,warm)
for j,a in orbit(48):
 tile(2.57,a,3.32,.24,.21,.39,steel)
 tile(2.57,a,7.12,.24,.21,.39,steel)
 if j%4==0:stack(2.46,a,3.58,3.57,.035,bronze)
# Spatially turbulent molten plasma and static arc paths
plasma=mat('PlasmaCloud','FF4810',.05,.6,1)
m=mats[plasma];nt=m.node_tree;ns=nt.nodes;link=nt.links.new;p=ns['Principled BSDF']
co=ns.new('ShaderNodeTexCoord');co.location=(-790,0)
n=ns.new('ShaderNodeTexNoise');n.location=(-540,0);n.inputs['Scale'].default_value=4.65;n.inputs['Detail'].default_value=7;n.inputs['Distortion'].default_value=1.7
link(co.outputs['Object'],n.inputs[0]);g=ns.new('ShaderNodeValToRGB');g.location=(-260,0)
g.color_ramp.elements[0].color=(.28,.012,.001,1);g.color_ramp.elements[0].position=.35
g.color_ramp.elements[1].color=(1,.79,.28,1);g.color_ramp.elements[1].position=.66
g.color_ramp.elements.new(.52).color=(1,.109,.003,1)
link(n.outputs[0],g.inputs[0]);link(g.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=6
group('06_Flux')
v=[];f=[]
for j in range(57):
 z=3.43+j*.072
 for i,a in orbit(64):
  r=.34+.58*sin(j*pi/56)**2+.22*cos(5*a+j*.23)+R(-.11,.11)
  v.append(P(r,a,z))
  if j:
   k=j*64+i;l=j*64+(i+1)%64;f.append((k-64,l-64,l,k))
emit(v,f,plasma)
for i,a in orbit(28):
 hose([P(1.28+.54*cos(a+q*.42)+R(-.11,.13),a+q*.12+R(-.13,.13),3.64+q*.11)for q in range(34)],R(.007,.018),rng.choice([warm,white,fire]),4)
for i in range(1900):
 a=R(0,tau);r=R(1,3.05);z=R(3.37,7.45);l=R(.006,.068)
 beam(P(r,a,z),P(r+l*.56,a+.009,z+l),R(.003,.013),rng.choice([warm,white,hot]),3)
for i,a in orbit(8):light(*P(1.87,a,5.38),orange,430,.91)
group('11_Deck')
box(0,0,-.31,56,56,.2,black)
for i in range(-12,12):
 for j in range(-11,12):
  x=i*2+1;y=j*2+1
  if hypot(x,y)>24:continue
  if hypot(x,y)<5:continue
  box(x,y,-.24,1.985,1.985,.24,wet,k=.075)
  if y<4 and abs(x)<15:
   for s in [-1,1]:
    box(x+s*.91,y,.001,.021,1.76,.004,steel)
    for t in [-1,1]:disk(x+s*.84,y+t*.86,.001,.033,.007,nickel,6)
   if (i+j)%4==0:
    box(x,y-.7,.005,.92,.23,.014,black)
    for k in range(12):box(x-.412+k*.075,y-.7,.019,.031,.22,.012,panel)
for r,w,m in [(7.47,.2,edge),(9.48,.07,bronze),(9.58,.044,amber),(11.86,.3,dust),(12.12,.084,nickel)]:band(r,.015,w,.014,m)
for i,a in orbit(112):
 tile(11.87,a,.03,.27,.057,.012,edge);tile(9.78,a,.01,.22,.041,.02,bronze)
 if i%7==0:tile(11.87,a,.04,.19,.32,.01,fire)
for s in [-1,1]:
 for k in range(9):
  x=4.98*s;y=-16+k*1.31
  box(x,y,.02,.38,1.27,.036,black)
  for j in range(7):box(x,y-.52+j*.176,.051,.33,.063,.028,edge)
  if k%4==0:box(x+.29*s,y,.05,.06,.71,.024,fire)
group('12_FoundryWall')
for i,a in orbit(40):
 tile(22,a,-.2,.64,3.48,15.95,steel)
 for z in [0,5.2,10.4]:
  tile(21.59,a,z+.21,.36,3.16,4.49,carbon)
  tile(21.32,a,z+1,.27,2.76,3.32,window if i%4 else panel)
  for j in range(-2,3):tile(21.13,a+.024*j,z+1,.12,.06,3.36,nickel)
  for j in range(5):
   tile(21.06,a,z+1.25+j*.66,.15,2.76,.053,steel)
  if i%2==0:
   tile(21,a,z+4.5,.18,1.77,.14,black)
   tile(20.89,a,z+4.52,.066,1.43,.053,ice if i%6==0 else fire)
 for da in [-.073,.073]:
  stack(21.08,a+da,0,15.5,.15,bronze if i%3 else steel,10)
  for z in range(1,16,2):stack(21.08,a+da,z,.12,.19,nickel,10)
for r,z in [(20.7,4.57),(20.6,9.8),(19.9,14.1)]:
 band(r,z,2.4,.49,steel,120);band(r-1.24,z+.13,.11,.08,nickel,120)
 for h in [.57,1,1.36]:band(r-1.11,z+h,.05,.05,edge,120)
 for i,a in orbit(84):stack(r-1.1,a,z+.48,.91,.04,nickel,5)
 for i,a in orbit(32):tile(r-1.2,a,z+.31,.19,1.4,.033,fire if i%3 else ice)
group('13_Pylons')
for i,a in orbit(12):
 a+=pi/12
 tile(18.47,a,-.2,1.11,1.25,15.3,steel,.1)
 for s in [-1,1]:
  for r in [17.86,18.9]:
   stack(r,a+.036*s,0,14.9,.125,nickel)
 for z in [0,1,4,5,8.9,10,13.4,14.2]:
  tile(18.47,a,z,1.61,1.75,.23,panel,.12)
  tile(18.47,a,z+.23,1.46,1.64,.063,bronze)
 for z in [1.54,5.6,10.8]:
  tile(17.87,a,z,.29,.96,1.93,black)
  for j in range(6):tile(17.65,a,z+.34*j,.15,.82,.12,edge)
  tile(17.86,a,z-.17,.38,.48,.05,fire)
 light(*P(16.93,a,2.25),cyan if i in [0,1,2,4,7] else orange,540,1)
group('14_UpperTrusses')
for i,a in orbit(5):
 a+=.23
 if sin(a)<-.55:continue
 for z in [5.9,10.6]:
  tile(12.5,a,z,16,2.45,.38,steel)
  for s in [-1,1]:
   def pt(r,h):return Vector(P(r,a,h))+Vector(P(s*1.18,a+pi/2,0))
   for h in [-.61,-.12,.34,.84,1.36]:beam(pt(4.6,z+h),pt(20.42,z+h),.093 if h<.45 else .032,nickel)
   for j in range(13):
    t=4.6+j*1.2
    beam(pt(t,z-.61),pt(t+1.2,z),.08,panel,5)
    beam(pt(t,z),pt(t,z+1.36),.041,nickel,5)
    if j%4==0:beam(pt(t,z+.15),pt(t+.7,z+.15),.03,fire)
group('15_Oculus')
circle(22.6,17.8,.32,sky)
for r in [2.8,4.7,6.3,8.4,10.5,12.5,15,18,21]:
 z=16.83-(r-3)*.12
 band(r,z,.2,.31,steel,112);band(r,z-.12,.24,.073,edge,112)
 if r>7:band(r+.99,z+.17,2.24,.17,carbon,112)
 if r>7:band(r+.12,z-.19,.052,.04,fire if r==12.5 else bronze,112)
for i,a in orbit(48):
 beam(P(1,a,17.2),P(21.65,a,14.64),.095 if i%4==0 else .038,steel,6)
 if i%2==0:
  beam(P(6.3,a,16.24),P(12.51,a+.125,15.4),.078,nickel,6)
  beam(P(10.64,a,15.8),P(10.64,a,13.55),.028,bronze)
  tile(10.64,a,13.55,.31,.52,.2,dust)
  tile(10.64,a,13.48,.22,.47,.08,ice)
group('16_Service')
for j,a in enumerate([-2.34,-.51,.31,2.3,1.24]):
 for k in range(4):
  r=10.6+k*.97
  tile(r,a,0,.94,1.36,1.28,steel,.09)
  for h in [.12,1.07]:tile(r,a,h,.99,1.43,.12,panel,.06)
  for s in [-1,1]:
   tile(r+.25*s,a,0,.075,1.45,1.32,edge)
   tile(r,a+.056*s,.73,.36,.13,.08,amber)
for j,a in orbit(12):
 light(*P(5.36,a,2.7),orange,190,.61)
 light(*P(8.36,a,10.6),(.61,.79,1),540,1.7)
def area(loc,t,c,power,w,d):
 l=D.lights.new('Strip','AREA');l.energy=power;l.color=c;l.shape='RECTANGLE';l.size=w;l.size_y=d
 o=D.objects.new('Strip',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area((0,1,16.9),(0,0,0),(.46,.72,1),5900,10,10)
area((7,4,9),(2,-3,2),(.27,.59,1),3800,1.2,7)
area((-9,2,8),(-2,-4,3),(.95,.32,.11),2050,2,6)
area((-2,-10,8),(0,0,4),(.72,.8,1),1210,7,1.1)
area((0,0,9.93),(0,-9,0),(.96,.32,.095),840,5,1)
for a in [-2.37,-.73,0,1.3,2.3]:
 area(P(13,a,5.4),P(17,a,1),(.21,.54,1) if a>-.74 else orange,780,1.3,3.5)
group('17_BridgeSockets')
for i,a in orbit(5):
 a+=.23
 if sin(a)<-.55:continue
 # Independent service gantries with load-bearing fork braces
 for s in [-1,1]:
  def end(r,z):return Vector(P(r,a,z))+Vector(P(1.04*s,a+pi/2,0))
  beam(end(5.17,1.22),end(5.17,11.16),.155,steel,8)
  for z in [1.22,2.1,5.06,5.77,9.67,10.36]:
   beam(end(5.17,z),end(5.17,z+.28),.234,panel)
  for z in (5.9,10.6):
   beam(end(5.17,z-2.44),end(7.61,z-.56),.18,nickel,6)
   beam(end(5.17,z-1.25),end(4.59,z-.5),.135,panel,6)
   beam(end(4.59,z+.34),end(4.59,z+1.4),.071,nickel)
   beam(end(4.59,z+1.37),end(4.59,z+1.37)-Vector(P(2.08*s,a+pi/2,0)),.046,edge)
   for r in [9.4,14.2]:
    beam(end(r,z),end(r,15.2),.038,nickel)
   for k in range(3):
    beam(end(4.55,z-.32-.118*k),end(20.47,z-.32-.118*k),.056,bronze if k==1 else steel)
group('18_RoofDrum')
for j,r in enumerate([4,5.2,6.6,7.8,9.2,11,13,15,16.5,18.4]):
 z=16.83-(r-3)*.12
 for dh,m in [(0,panel),(-.17,bronze),(-.25,steel)]:
  band(r,z+dh,.09,.066,m,112)
for i,a in orbit(32):
 beam(P(4.1,a,16.56),P(8.6,a+.195,15.97),.034,edge,5)
 beam(P(6.7,a,16.25),P(10.35,a-.195,15.7),.028,nickel,5)
 stack(9.2,a,14.96,.98,.045,edge,5)
for j in range(6):
 band(8.54+.51*j,15.84-.064*j,.12,.06,bronze if j%3 else edge)
group('19_Utilities')
for a in [-2.54,-.455]:
 for j in range(3):
  r=12.3+j*.21
  ring(0,0,.135,r,.15,.15,panel if j else bronze,34,.74,a-.37)
 for j in range(6):tile(12.51,a-.35+j*.14,.05,.84,.08,.3,edge)
for a in [-2.15,-1.06]:
 for j in range(3):
  tile(10.18+j*.7,a,.01,.62,.97,.07,steel,.05)
  tile(10.18+j*.7,a,.08,.44,.84,.04,carbon,.03)
  for k in range(6):tile(10.18+j*.7,a-.03+k*.012,.124,.41,.034,.02,nickel)
 for r in [8.22,9,12.8]:
  tile(r,a,.01,.52,1.29,.14,black,.055)
  tile(r,a,.15,.35,1.12,.09,panel,.045)
  tile(r,a,.24,.18,.75,.019,fire)
for i,a in orbit(20):
 if sin(a)<-.72:continue
 for j in range(6):
  z=1.95+j*.16
  tile(19.65,a,z,.58,2.96,.109,panel)
  tile(19.32,a,z,.08,1.37,.048,bronze)
 for k in range(3):
  for z in [2.94,7.86,12.92]:
   ring(0,0,z+.21*k,19.84,.16,.14,bronze if k==1 else nickel,7,.31,a)
for i,a in orbit(220):
 r=R(7.7,17.7)
 if sin(a)>0:continue
 tile(r,a,.027,.22,.055,.011,oxide if i%3 else amber)

# Scene collections distinguish the reusable reactor from the presentation hall.
geoCount=0
for name,(v,f,ms) in geo.items():
 layer='Reactor' if name.startswith('0') else 'Hall'
 coll=D.collections.get(layer)
 if not coll:coll=D.collections.new(layer);S.collection.children.link(coll)
 me=D.meshes.new(name);me.from_pydata(v,[],f);me.update()
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',ms)
 o=D.objects.new(name,me);coll.objects.link(o);geoCount+=len(f)
 if name not in ['04_Pipework','06_Flux','15_Oculus']:
  mod=o.modifiers.new('Machined edges','BEVEL');mod.width=.012 if layer=='Reactor' else .021;mod.segments=1;mod.limit_method='ANGLE';mod.angle_limit=.68;mod.harden_normals=True
print('Geometry',geoCount,flush=True)
# A low-density volume catches the cool light from above.
O.mesh.primitive_cube_add(size=2,location=(0,0,8));fog=C.object;fog.name='Air';fog.scale=(23,23,9);fog.display_type='WIRE'
vol=D.materials.new('Air');vol.use_nodes=True;n=vol.node_tree.nodes;n.remove(n['Principled BSDF']);scatter=n.new('ShaderNodeVolumeScatter');scatter.inputs['Density'].default_value=.00068;scatter.inputs['Anisotropy'].default_value=.31;vol.node_tree.links.new(scatter.outputs[0],n['Material Output'].inputs['Volume']);fog.data.materials.append(vol)
O.object.select_all(action='DESELECT')
O.object.camera_add();cam=C.object;S.camera=cam
S.use_nodes=True;nodes=S.node_tree.nodes;nodes.clear()
inp=nodes.new('CompositorNodeRLayers');out=nodes.new('CompositorNodeComposite');gl=nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=2.5;gl.size=7;gl.mix=-.33
S.node_tree.links.new(inp.outputs[0],gl.inputs[0]);S.node_tree.links.new(gl.outputs[0],out.inputs[0])
S.view_settings.exposure=-.78
S.cycles.samples=int(os.getenv('SPP','24'));S.cycles.volume_bounces=0
S.render.resolution_percentage=int(os.getenv('SIZE','100'))
views={'hall':((.4,-18.0,1.38),(0,0,5.53),20,1728,972),'core':((8,-13,10.83),(0,0,4.57),30,1280,1280),'detail':((3.5,-7.1,3.1),(.4,0,4.88),31,1536,864)}
def view(k):
 loc,t,l,w,h=views[k];cam.location=loc;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=l;S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=os.path.abspath(k+'.png')
view('hall')
for a in C.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
if not os.getenv('TEST'):O.wm.save_as_mainfile(filepath=os.path.abspath('Furnace-A2.blend'),compress=True)
if '--' in sys.argv:
 for k in sys.argv[sys.argv.index('--')+1:]:
  view(k);O.render.render(write_still=True)
