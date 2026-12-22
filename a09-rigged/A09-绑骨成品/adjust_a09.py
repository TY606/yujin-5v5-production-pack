# A-09 调整：正面首渲过暗+头灯区过大发光糊脸 -> 缩头灯/皮肤区、提亮顶点色、降发光
import bpy, os
import numpy as np
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/A09-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'A-09-绑骨成品.blend'))
mesh=bpy.data.objects['A-09_Scavenger']
n=len(mesh.data.vertices); co=np.empty(n*3,dtype=np.float32); mesh.data.vertices.foreach_get('co',co)
w=co.reshape(-1,3).astype(np.float64); x,y,z=w[:,0],w[:,1],w[:,2]; ax=np.abs(x)
reg=np.ones(n,dtype=np.int32)
reg[(z>0.92)&(z<1.52)&(ax<0.24)&(y<0.04)]=0
reg[(z>0.78)&(z<1.50)&(ax>=0.18)&(ax<0.34)&(y<0.0)]=0
reg[(y>0.06)&(z>0.72)]=2; reg[(z>1.52)&(y>-0.04)]=2; reg[(ax>0.30)&(z>0.85)&(z<1.58)]=2
reg[z<0.24]=5; reg[(z>0.24)&(z<0.42)]=1
reg[(z>0.86)&(z<0.98)&(ax>=0.15)]=9; reg[(z>0.88)&(z<0.97)&(ax<0.20)&(y<-0.12)]=4
reg[(z>0.62)&(z<0.86)&(ax>0.23)&(y<-0.05)]=4
reg[(z>1.40)&(z<1.64)&(y<-0.10)&(ax<0.17)]=7   # 面罩兜帽扩大
reg[(z>1.58)&(z<1.68)&(y<-0.23)&(ax<0.09)]=3    # 眼周皮肤缩小
reg[(z>0.60)&(z<0.74)&(ax>0.23)&(y<-0.18)]=3
reg[(z>0.62)&(z<0.86)&(ax>0.26)&(y<-0.08)]=4
reg[(z>1.665)&(z<1.725)&(ax<0.05)&(y<-0.26)]=6  # 头灯小装置
reg[(x<-0.24)&(z>1.02)&(z<1.42)&(y>-0.16)]=8
reg[(x<-0.19)&(z>0.18)&(z<0.86)&(y<-0.04)]=8
reg[(z>1.10)&(z<1.38)&(ax<0.20)&(y<-0.26)]=8
reg[(z>1.05)&(z<1.48)&(ax>0.10)&(ax<0.20)&(y<-0.24)]=9
print('REGIONS',{int(k):int((reg==k).sum()) for k in range(10)},flush=True)
rng=np.random.default_rng(9); cell=np.floor(w/0.05).astype(np.int64)
h=((cell[:,0]*73856093)^(cell[:,1]*19349663)^(cell[:,2]*83492791))&0xffff; h=h/65535.0
patch=0.82+0.34*(h>0.42)+0.16*(h>0.78); fine=0.94+0.12*rng.random(n)
wear=0.92+0.22*np.clip(0.40-z,0,0.40)
tints={0:(0.95,0.98,0.92),1:(1.0,0.92,0.78),2:(1.0,0.96,0.82),3:(1.0,0.78,0.62),4:(0.55,0.53,0.50),
5:(1.0,0.84,0.68),6:(1.0,0.95,0.82),7:(0.88,0.90,0.78),8:(0.98,0.90,0.80),9:(1.0,0.88,0.72)}
col=np.ones((n,4),dtype=np.float32)
for k,t in tints.items():
    m=reg==k; f=fine[m]*(patch[m] if k in (0,1,2,7,9) else 1.0)*(wear[m] if k in (1,5) else 1.0)
    col[m,0]=t[0]*f; col[m,1]=t[1]*f; col[m,2]=t[2]*f
acc=(z>1.18)&(z<1.30)&(x>-0.20)&(x<-0.13)&(y<-0.24)
col[acc,0],col[acc,1],col[acc,2]=1.0,0.45,0.10
col=np.clip(col,0,1)
ca=mesh.data.color_attributes['Color']; ca.data.foreach_set('color',col.ravel())
mesh.data.color_attributes.active_color=ca
np_=len(mesh.data.polygons); lv=np.empty(len(mesh.data.loops),dtype=np.int32)
mesh.data.loops.foreach_get('vertex_index',lv)
ls=np.empty(np_,dtype=np.int32); mesh.data.polygons.foreach_get('loop_start',ls)
mesh.data.polygons.foreach_set('material_index',reg[lv[ls]].astype(np.int32))
mat=bpy.data.materials['A09_Headlamp_20']
mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0.7
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'A-09-绑骨成品.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'A-09-绑骨成品.glb'),export_format='GLB',export_apply=False,export_def_bones=False,export_skins=True,export_vertex_color='ACTIVE')
print('ADJUST_DONE',os.path.getsize(os.path.join(OUT,'A-09-绑骨成品.glb')),flush=True)
