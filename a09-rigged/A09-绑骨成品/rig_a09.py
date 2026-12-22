# A-09 废墟拾荒者绑骨：复用 H-02/C-02 方法适配
# 身高口径：人物1.74m（生产卡），含背包卷毯顶总高1.82m；53骨区域平滑权重
# 巨型背包/卷毯/侧挂罐体线缆归躯干不跟臂不跟头；融体土制枪归右手hand_r
import bpy, os
import numpy as np
from mathutils import Matrix
SRC='/tmp/a09/A-09_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb'
RIG=os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/A09-绑骨成品')
TOTAL_H=1.82
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh=[o for o in bpy.data.objects if o.type=='MESH'][0]
mesh.name='A-09_Scavenger'
n=len(mesh.data.vertices); co=np.empty(n*3,dtype=np.float32); mesh.data.vertices.foreach_get('co',co)
w=co.reshape(-1,3).astype(np.float64); M=np.array(mesh.matrix_world); w=w@M[:3,:3].T+M[:3,3]
mn,mx=w.min(0),w.max(0); s=TOTAL_H/(mx[2]-mn[2])
w=(w-np.array([(mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]]))*s
mesh.matrix_world=Matrix.Identity(4)
mesh.data.vertices.foreach_set('co',w.astype(np.float32).ravel()); mesh.data.update()
print('MESH scaled bbox',w.min(0),w.max(0),'verts',n,'polys',len(mesh.data.polygons),flush=True)
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=RIG)
arm=None
for o in list(bpy.data.objects):
    if o not in before:
        if o.type=='ARMATURE': arm=o
        else: bpy.data.objects.remove(o,do_unlink=True)
arm.name='A-09_Armature_53'
print('BONES',len(arm.data.bones),[b.name for b in arm.data.bones],flush=True)
# 骨位按生产卡1.74m+层切：肩1.42 肘1.09 腕0.84 髋0.90 膝0.50 踝0.10，前=-Y，躯干轴y≈-0.08
POS={
 'Root':((0,-0.08,0),(0,-0.08,0.90)),
 'pelvis':((0,-0.08,0.90),(0,-0.08,0.99)),
 'spine_01':((0,-0.08,0.99),(0,-0.08,1.07)),
 'spine_02':((0,-0.08,1.07),(0,-0.09,1.15)),
 'spine_03':((0,-0.09,1.15),(0,-0.10,1.40)),
 'neck_01':((0,-0.11,1.44),(0,-0.12,1.52)),
 'head':((0,-0.12,1.52),(0,-0.13,1.71)),
 'clavicle_l':((0.02,-0.09,1.40),(0.20,-0.08,1.42)),
 'upperarm_l':((0.20,-0.08,1.42),(0.26,-0.13,1.09)),
 'lowerarm_l':((0.26,-0.13,1.09),(0.27,-0.19,0.84)),
 'hand_l':((0.27,-0.19,0.84),(0.27,-0.21,0.70)),
 'clavicle_r':((-0.02,-0.09,1.40),(-0.20,-0.08,1.42)),
 'upperarm_r':((-0.20,-0.08,1.42),(-0.26,-0.13,1.09)),
 'lowerarm_r':((-0.26,-0.13,1.09),(-0.27,-0.19,0.84)),
 'hand_r':((-0.27,-0.19,0.84),(-0.27,-0.21,0.70)),
 'thigh_l':((0.10,-0.08,0.89),(0.14,-0.11,0.50)),
 'calf_l':((0.14,-0.11,0.50),(0.16,-0.09,0.10)),
 'foot_l':((0.16,-0.09,0.10),(0.17,-0.24,0.03)),
 'ball_l':((0.17,-0.24,0.03),(0.17,-0.33,0.02)),
 'thigh_r':((-0.10,-0.08,0.89),(-0.14,-0.11,0.50)),
 'calf_r':((-0.14,-0.11,0.50),(-0.16,-0.09,0.10)),
 'foot_r':((-0.16,-0.09,0.10),(-0.17,-0.24,0.03)),
 'ball_r':((-0.17,-0.24,0.03),(-0.17,-0.33,0.02)),
}
for side,sx in (('l',1),('r',-1)):
    hx=sx*0.27
    for fname,off in {'index':-0.030,'middle':-0.010,'ring':0.010,'pinky':0.028}.items():
        x0=hx+sx*off
        POS[f'{fname}_01_{side}']=((x0,-0.205,0.72),(x0,-0.215,0.67))
        POS[f'{fname}_02_{side}']=((x0,-0.215,0.67),(x0,-0.225,0.635))
        POS[f'{fname}_03_{side}']=((x0,-0.225,0.635),(x0,-0.235,0.605))
    tx=hx-sx*0.035
    POS[f'thumb_01_{side}']=((tx,-0.22,0.78),(tx-sx*0.01,-0.25,0.73))
    POS[f'thumb_02_{side}']=((tx-sx*0.01,-0.25,0.73),(tx-sx*0.015,-0.27,0.69))
    POS[f'thumb_03_{side}']=((tx-sx*0.015,-0.27,0.69),(tx-sx*0.02,-0.285,0.66))
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='EDIT')
for name,(h,t) in POS.items():
    b=arm.data.edit_bones[name]; b.head=h; b.tail=t; b.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT')
x,y,z=w[:,0],w[:,1],w[:,2]; ax=np.abs(x); side_l=x>=0
def ss(a,b,v):
    t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def band(v,lo,hi,feather=0.06):
    return ss(lo-feather,lo+feather,v)*(1-ss(hi-feather,hi+feather,v))
W={}
def add(name,weight): W[name]=W.get(name,0)+weight
add('pelvis',band(z,0.78,1.01,0.07))
add('spine_01',band(z,0.95,1.10,0.05))
add('spine_02',band(z,1.04,1.19,0.05))
add('spine_03',band(z,1.13,1.45,0.06))
add('neck_01',band(z,1.40,1.56,0.04)*(1-ss(0.02,0.10,y)))
# 头：仅前层中部（面罩/面部/头灯），卷毯在后不跟头
head_f=ss(1.50,1.57,z)*(1-ss(-0.04,0.03,y))*(1-ss(0.13,0.18,ax))
add('head',head_f*2)
add('clavicle_l',band(z,1.34,1.48,0.04)*ss(0.03,0.11,x)*(1-ss(0.20,0.27,x)))
add('clavicle_r',band(z,1.34,1.48,0.04)*ss(0.03,0.11,-x)*(1-ss(0.20,0.27,-x)))
# 背包/卷毯/侧挂：后层+顶部+外侧挂件归躯干
pack_f=np.maximum(ss(0.04,0.14,y)*ss(0.72,0.85,z), ss(1.52,1.62,z)*ss(-0.06,0.02,y))
pack_f=np.maximum(pack_f, ss(0.30,0.36,ax)*band(z,0.90,1.55,0.08))  # 侧罐/线缆外缘
# 融体枪：右手下方垂枪
gun_f=ss(0.19,0.24,-x)*(1-ss(0.82,0.92,z))*ss(0.18,0.30,z)*(1-ss(-0.02,0.06,y))
arm_f=ss(0.18,0.25,ax)*ss(0.58,0.68,z)*(1-ss(1.44,1.52,z))*(1-ss(-0.01,0.07,y))
arm_f=arm_f*(1-pack_f)*(1-gun_f)
def chain(zones):
    ms=[band(z,lo,hi,0.045) for lo,hi in zones]; tot=np.maximum(sum(ms),1e-6)
    return [m/tot for m in ms]
up,low,hand=chain([(1.06,1.50),(0.81,1.15),(0.52,0.89)])
for sfx,smask in (('l',side_l),('r',~side_l)):
    f=arm_f*smask
    add(f'upperarm_{sfx}',f*up*2); add(f'lowerarm_{sfx}',f*low*2); add(f'hand_{sfx}',f*hand*2)
    distal=f*(1-ss(0.70,0.78,z))
    add(f'middle_01_{sfx}',distal*0.5)
    add(f'index_01_{sfx}',distal*0.25*ss(0.0,0.03,-x if sfx=='l' else x))
    add(f'ring_01_{sfx}',distal*0.25*ss(0.0,0.03,x if sfx=='l' else -x))
add('hand_r',gun_f*3)
leg_f=(1-ss(0.87,0.97,z))*ss(0.015,0.06,ax)*(1-gun_f)
thigh,calf,foot=chain([(0.46,0.99),(0.08,0.54),(-0.05,0.16)])
ball_f=(1-ss(-0.26,-0.18,y))*(1-ss(0.06,0.12,z))
for sfx,smask in (('l',side_l),('r',~side_l)):
    f=leg_f*smask
    add(f'thigh_{sfx}',f*thigh*2); add(f'calf_{sfx}',f*calf*2)
    add(f'foot_{sfx}',f*foot*2*(1-ball_f*0.7)); add(f'ball_{sfx}',f*foot*2*ball_f*0.7)
add('spine_03',pack_f*ss(0.95,1.15,z)*2)
add('spine_02',pack_f*band(z,0.75,1.15,0.08)*1.5)
add('pelvis',pack_f*(1-ss(0.85,1.0,z))*1.5)
add('clavicle_l',pack_f*side_l*ss(1.35,1.50,z)*0.8)
add('clavicle_r',pack_f*(~side_l)*ss(1.35,1.50,z)*0.8)
names=list(W.keys())
A=np.stack([np.broadcast_to(W[k],(n,)).astype(np.float32) if np.ndim(W[k])==0 else W[k].astype(np.float32) for k in names],axis=1)
A=np.maximum(A,0)
damp=(1-0.85*np.maximum(np.maximum(arm_f,leg_f),gun_f)).astype(np.float32)
for i,k in enumerate(names):
    if k in ('pelvis','spine_01','spine_02','spine_03','neck_01'): A[:,i]*=damp
tot=A.sum(1,keepdims=True); zero=(tot[:,0]<=1e-6); A[zero,names.index('pelvis')]=1.0
tot=A.sum(1,keepdims=True); A/=tot
idx=np.argpartition(-A,4,axis=1)[:,:4]; mask=np.zeros_like(A,dtype=bool)
np.put_along_axis(mask,idx,True,axis=1); A=np.where(mask,A,0); A/=np.maximum(A.sum(1,keepdims=True),1e-6)
print('WEIGHTS bones used',{names[i]:int((A[:,i]>0.01).sum()) for i in range(len(names)) if (A[:,i]>0.01).any()},flush=True)
print('PACK verts',int((pack_f>0.5).sum()),'GUN verts',int((gun_f>0.5).sum()),'HEAD verts',int((head_f>0.5).sum()),flush=True)
for i,name in enumerate(names):
    col=A[:,i]; sel=np.where(col>0.008)[0]
    if len(sel)==0: continue
    grp=mesh.vertex_groups.new(name=name)
    q=np.round(col[sel]*64).astype(int)
    for qv in np.unique(q):
        grp.add(sel[q==qv].tolist(),float(qv)/64.0,'REPLACE')
    print('GROUP',name,len(sel),flush=True)
mod=mesh.modifiers.new('Armature','ARMATURE'); mod.object=arm; mesh.parent=arm
os.makedirs(OUT,exist_ok=True)
blend_path=os.path.join(OUT,'A-09-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED',blend_path,os.path.getsize(blend_path),flush=True)
print('RIG_DONE bones',len(arm.data.bones),flush=True)
