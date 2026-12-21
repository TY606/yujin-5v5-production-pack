import bpy, os
import numpy as np
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/C04-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'C-04-绑骨成品.blend'))
mesh=[o for o in bpy.data.objects if o.type=='MESH'][0]
n=len(mesh.data.vertices)
co=np.empty(n*3,dtype=np.float32); mesh.data.vertices.foreach_get('co',co)
w=co.reshape(-1,3).astype(np.float64); x,y,z=w[:,0],w[:,1],w[:,2]; ax=np.abs(x); side_l=x>=0
def ss(a,b,v):
    t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def band(v,lo,hi,f=0.06): return ss(lo-f,lo+f,v)*(1-ss(hi-f,hi+f,v))
W={}
def add(name,weight): W[name]=W.get(name,0)+weight
add('pelvis',band(z,0.82,1.07,0.07)); add('spine_01',band(z,1.00,1.15,0.05))
add('spine_02',band(z,1.09,1.24,0.05)); add('spine_03',band(z,1.18,1.48,0.06))
add('neck_01',band(z,1.44,1.58,0.04)); add('head',ss(1.52,1.60,z))
add('clavicle_l',band(z,1.36,1.54,0.04)*ss(0.03,0.10,x)*(1-ss(0.24,0.30,x)))
add('clavicle_r',band(z,1.36,1.54,0.04)*ss(0.03,0.10,-x)*(1-ss(0.24,0.30,-x)))
pack_f=ss(0.08,0.14,y)*band(z,0.90,1.54,0.08)
hand_zone=ss(0.68,0.74,z)*(1-ss(0.94,1.0,z))*ss(0.32,0.36,ax)
hang_f=ss(0.26,0.31,ax)*(1-ss(0.92,1.00,z))*(1-hand_zone)
# STRICT arm: only clearly-arm outer column, never back/torso
arm_f=ss(0.265,0.315,ax)*ss(0.66,0.76,z)*(1-ss(1.46,1.54,z))
arm_f=arm_f*(1-pack_f)*(1-hang_f)
arm_f=arm_f*(1-ss(0.0,0.07,y)*(1-ss(0.33,0.37,ax)))   # back exclusion
arm_f=arm_f*(1-ss(-0.10,-0.16,-y)*(1-ss(0.30,0.34,ax))*band(z,1.0,1.45,0.06))  # vest front exclusion (y<-0.10)
arm_f=np.maximum(arm_f,hand_zone)
def chain(zones):
    ms=[band(z,lo,hi,0.045) for lo,hi in zones]; tot=np.maximum(sum(ms),1e-6)
    return [m/tot for m in ms]
up,low,hand=chain([(1.12,1.54),(0.90,1.22),(0.60,0.98)])
for sfx,smask in (('l',side_l),('r',~side_l)):
    f=arm_f*smask
    add(f'upperarm_{sfx}',f*up*3); add(f'lowerarm_{sfx}',f*low*3); add(f'hand_{sfx}',f*hand*3)
    distal=f*(1-ss(0.79,0.87,z))
    add(f'middle_01_{sfx}',distal*0.5)
    add(f'index_01_{sfx}',distal*0.25*ss(0.0,0.03,-x if sfx=='l' else x))
    add(f'ring_01_{sfx}',distal*0.25*ss(0.0,0.03,x if sfx=='l' else -x))
leg_f=(1-ss(0.93,1.03,z))*ss(0.015,0.06,ax)*(1-hand_zone)
thigh,calf,foot=chain([(0.48,1.05),(0.10,0.56),(-0.05,0.18)])
ball_f=(1-ss(-0.16,-0.08,y))*(1-ss(0.07,0.13,z))
for sfx,smask in (('l',side_l),('r',~side_l)):
    f=leg_f*smask
    add(f'thigh_{sfx}',f*thigh*2); add(f'calf_{sfx}',f*calf*2)
    add(f'foot_{sfx}',f*foot*2*(1-ball_f*0.7)); add(f'ball_{sfx}',f*foot*2*ball_f*0.7)
    hf=hang_f*smask
    add(f'thigh_{sfx}',hf*band(z,0.35,1.0,0.15)*3)
    add('pelvis',hf*ss(0.85,0.95,z)*2)
    add(f'calf_{sfx}',hf*(1-ss(0.30,0.45,z))*2)
add('spine_03',pack_f*band(z,0.95,1.34,0.1)*3)
add('spine_02',pack_f*band(z,0.90,1.10,0.08)*2)
add('clavicle_l',pack_f*ss(1.30,1.44,z)*ss(0.05,0.15,x)*1.5)
add('clavicle_r',pack_f*ss(1.30,1.44,z)*ss(0.05,0.15,-x)*1.5)
names=list(W.keys())
A=np.stack([np.broadcast_to(W[k],(n,)).astype(np.float32) if np.ndim(W[k])==0 else W[k].astype(np.float32) for k in names],axis=1)
A=np.maximum(A,0)
damp=(1-0.95*np.maximum(arm_f,leg_f)).astype(np.float32)
for i,k in enumerate(names):
    if k in ('pelvis','spine_01','spine_02','spine_03','neck_01','clavicle_l','clavicle_r'): A[:,i]*=damp
tot=A.sum(1,keepdims=True); zero=(tot[:,0]<=1e-6)
A[zero,names.index('pelvis')]=1.0; tot=A.sum(1,keepdims=True); A/=tot
idx=np.argpartition(-A,4,axis=1)[:,:4]
mask=np.zeros_like(A,dtype=bool); np.put_along_axis(mask,idx,True,axis=1)
A=np.where(mask,A,0); A/=np.maximum(A.sum(1,keepdims=True),1e-6)
print('WEIGHTS',{names[i]:int((A[:,i]>0.01).sum()) for i in range(len(names)) if (A[:,i]>0.01).any()},flush=True)
mesh.vertex_groups.clear()
for i,name in enumerate(names):
    col=A[:,i]; sel=np.where(col>0.008)[0]
    if len(sel)==0: continue
    grp=mesh.vertex_groups.new(name=name)
    q=np.round(col[sel]*64).astype(int)
    for qv in np.unique(q): grp.add(sel[q==qv].tolist(),float(qv)/64.0,'REPLACE')
    print('GROUP',name,len(sel),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'C-04-绑骨成品.blend'))
print('SAVED blend',os.path.getsize(os.path.join(OUT,'C-04-绑骨成品.blend')),flush=True)
