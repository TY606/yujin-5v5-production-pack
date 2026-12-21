import bpy, os
import numpy as np
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/C04-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'C-04-绑骨成品.blend'))
mesh=[o for o in bpy.data.objects if o.type=='MESH'][0]
n=len(mesh.data.vertices)
co=np.empty(n*3,dtype=np.float32); mesh.data.vertices.foreach_get('co',co)
w=co.reshape(-1,3).astype(np.float64); x,y,z=w[:,0],w[:,1],w[:,2]; ax=np.abs(x)
reg=np.ones(n,dtype=np.int32)
reg[(z>1.30)&(z<1.52)&(ax>0.15)&(ax<0.31)]=2
reg[(z>0.40)&(z<0.64)&(y<-0.04)&(ax>0.04)&(ax<0.25)]=2
reg[(z>0.80)&(z<1.00)&(y>0.05)&(ax<0.21)]=2
reg[(z>1.02)&(z<1.44)&(ax<0.235)&(y<-0.07)]=3
reg[(y>0.11)&(z>0.94)&(z<1.52)&(ax<0.30)]=3
reg[(z>0.94)&(z<1.05)&(ax<0.26)]=3
reg[(z>0.94)&(z<1.10)&(ax>=0.24)&(ax<0.34)]=3
reg[(ax>0.265)&(z<1.02)&(z>0.18)]=7
reg[(z>1.08)&(z<1.34)&(ax>0.27)]=7
reg[z<0.21]=6
reg[(z>0.68)&(z<0.96)&(ax>0.325)]=5
reg[(z>0.98)&(z<1.06)&(ax>0.335)&(y<0.0)]=4   # small bare forearm only
reg[(z>1.60)&(ax<0.15)]=0
reg[(z>1.52)&(z<1.66)&(ax>0.095)&(ax<0.16)]=0
reg[(z>1.52)&(z<1.66)&(y<-0.05)&(ax<0.095)]=4  # face
reg[(z>1.50)&(z<1.575)&(y<-0.06)&(ax<0.085)]=10 # beard after face
reg[(z>1.66)&(z<1.77)&(y<-0.15)&(ax<0.085)]=9
stripe=((x*20)%1.0)<0.35
reg[(z>1.13)&(z<1.31)&(ax<0.16)&(y<-0.165)&stripe]=8
diag=(((x+z)*18)%1.0)<0.5
reg[(z>0.22)&(z<0.305)&(ax>0.05)&(ax<0.27)&diag]=8
reg[(z>1.23)&(z<1.295)&(ax>0.29)&diag]=8
print('REGIONS',{int(k):int((reg==k).sum()) for k in range(11)},flush=True)
rng=np.random.default_rng(11); fine=0.90+0.18*rng.random(n)
cell=np.floor(w/0.05).astype(np.int64)
h=((cell[:,0]*73856093)^(cell[:,1]*19349663)^(cell[:,2]*83492791))&0xffff; h=h/65535.0
grime=0.72+0.32*(h>0.4)+0.12*(h>0.8)
wear=0.78+0.30*np.clip(0.4-z,0,0.4)
tints={0:(0.50,0.48,0.46),1:(0.55,0.48,0.32),2:(0.55,0.57,0.59),3:(0.42,0.41,0.39),
4:(0.22,0.12,0.08),5:(0.28,0.25,0.23),6:(0.58,0.50,0.44),7:(0.34,0.34,0.36),
8:(0.75,0.52,0.34),9:(0.25,0.28,0.35),10:(0.03,0.025,0.02)}
col=np.ones((n,4),dtype=np.float32)
for k,t in tints.items():
    m=reg==k
    f=fine[m]*(grime[m] if k in (1,2,3) else 1.0)*(wear[m] if k in (1,6) else 1.0)
    col[m,0]=t[0]*f; col[m,1]=t[1]*f; col[m,2]=t[2]*f
ca=mesh.data.color_attributes['Color']
ca.data.foreach_set('color',np.clip(col,0,1).ravel())
lv=np.empty(len(mesh.data.loops),dtype=np.int32); mesh.data.loops.foreach_get('vertex_index',lv)
ls=np.empty(len(mesh.data.polygons),dtype=np.int32); mesh.data.polygons.foreach_get('loop_start',ls)
mesh.data.polygons.foreach_set('material_index',reg[lv[ls]].astype(np.int32))
# soften orange emission
for mat in bpy.data.materials:
    if mat.name=='C04_Orange_25':
        bsdf=[nd for nd in mat.node_tree.nodes if nd.type=='BSDF_PRINCIPLED'][0]
        bsdf.inputs['Emission Strength'].default_value=0.1
print('RECOLOR done',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'C-04-绑骨成品.blend'))
print('SAVED blend',os.path.getsize(os.path.join(OUT,'C-04-绑骨成品.blend')),flush=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'C-04-绑骨成品.glb'),export_format='GLB',export_apply=False,export_def_bones=False,export_skins=True,export_vertex_color='ACTIVE',export_animations=False)
print('EXPORTED glb',os.path.getsize(os.path.join(OUT,'C-04-绑骨成品.glb')),flush=True)
