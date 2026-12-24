# -*- coding: utf-8 -*-
"""余烬热武器 v37 真建模:按 v31 定版轮廓 loft/剖面挤出建真网格,骨骼动画,渲染,导出。
坐标:cm,X 枪口方向(步枪托后端0/枪口84),Z 上,Y 宽。核心轴 Z=0。
"""
import bpy, bmesh, math, os, json, shutil
from mathutils import Vector

ROOT = os.path.expanduser("~/workspace/proactivity/yujin-weapons-minimal/engineering-pack-v37-hot-true")
SRC_TEX = os.path.expanduser("~/workspace/proactivity/yujin-weapons-minimal/engineering-pack-v35/02-热武器-步枪狙击变形/05-材质PBR")
FINAL = os.path.expanduser("~/workspace/proactivity/yujin-weapons-minimal/design-v31-hot-fixed")
for d in ["01-形态效果图/定版原图","02-白膜多视角","03-爆炸分解","04-分件单图","05-材质PBR","06-拓扑UV/分件UV","07-尺寸标注","09-模型文件"]:
    os.makedirs(os.path.join(ROOT,d), exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=0.01

# ---------- materials ----------
MATDEF = {
 'M01':('M01-珍珠白','M01_珍珠白',(0.92,0.93,0.94),0.32,0.05,None),
 'M02':('M02-深红熔融核心','M02_深红熔融核心',(0.45,0.03,0.02),0.45,0.1,(1,0.08,0.02)),
 'M03':('M03-黑菱握把','M03_黑菱握把',(0.02,0.02,0.025),0.85,0.0,None),
 'M04':('M04-深色金属','M04_深色金属',(0.08,0.09,0.11),0.38,0.85,None),
 'M05':('M05-青蓝发光光块','M05_青蓝发光光块',(0.05,0.55,0.85),0.25,0.0,(0.1,0.75,1.0)),
}
mats={}
for code,(folder,prefix,color,rough,metal,emit) in MATDEF.items():
    dst=os.path.join(ROOT,"05-材质PBR",folder); os.makedirs(dst,exist_ok=True)
    for suf in ["BaseColor","Normal","Roughness"]:
        s=os.path.join(SRC_TEX,folder,f"{prefix}_{suf}.png")
        if os.path.exists(s): shutil.copy(s,os.path.join(dst,f"{prefix}_{suf}.png"))
    m=bpy.data.materials.new(code+"_"+folder); m.use_nodes=True
    bsdf=m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value=(*color,1)
    bsdf.inputs["Roughness"].default_value=rough
    bsdf.inputs["Metallic"].default_value=metal
    if emit:
        bsdf.inputs["Emission Color"].default_value=(*emit,1)
        bsdf.inputs["Emission Strength"].default_value=0.55 if code=='M02' else 2.2
    # link textures if present
    def tex(suf,noncolor=False):
        p=os.path.join(dst,f"{prefix}_{suf}.png")
        if not os.path.exists(p): return None
        img=bpy.data.images.load(p)
        n=m.node_tree.nodes.new("ShaderNodeTexImage"); n.image=img
        if noncolor: img.colorspace_settings.name='Non-Color'
        return n
    bc=tex("BaseColor")
    if bc: m.node_tree.links.new(bc.outputs["Color"],bsdf.inputs["Base Color"])
    rg=tex("Roughness",True)
    if rg: m.node_tree.links.new(rg.outputs["Color"],bsdf.inputs["Roughness"])
    nm=tex("Normal",True)
    if nm:
        nrm=m.node_tree.nodes.new("ShaderNodeNormalMap"); nrm.inputs["Strength"].default_value=0.7
        m.node_tree.links.new(nm.outputs["Color"],nrm.inputs["Color"])
        m.node_tree.links.new(nrm.outputs["Normal"],bsdf.inputs["Normal"])
    mats[code]=m
white=bpy.data.materials.new("白膜"); white.use_nodes=True
white.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.85,0.86,0.88,1)
white.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.6

# ---------- mesh helpers ----------
objs=[]; PARTS={}
def finish(name,verts,faces,uvs,mat,bone,part):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    uv=me.uv_layers.new(name="UVMap")
    for loop in me.loops: uv.data[loop.index].uv=uvs[loop.vertex_index]
    o=bpy.data.objects.new(name,me); scene.collection.objects.link(o)
    o.data.materials.append(mats[mat])
    for p in me.polygons: p.use_smooth=True
    vg=o.vertex_groups.new(name=bone); vg.add(list(range(len(verts))),1.0,'REPLACE')
    objs.append(o); PARTS.setdefault(part,[]).append(o)
    return o

def superellipse(a,exp=0.65):
    c,s=math.cos(a),math.sin(a)
    return (math.copysign(abs(c)**exp,c), math.copysign(abs(s)**exp,s))

def loft(name,stations,mat,bone,part,seg=20,exp=0.65,cap=True):
    """stations:(x,z,half_h,half_w[,y]) 沿 XZ 路径扫掠超椭圆截面"""
    verts=[];uvs=[];faces=[];dist=0;prev=None
    for i,st in enumerate(stations):
        x,z,hh,hw=st[:4]; y=st[4] if len(st)>4 else 0
        if prev: dist+=math.hypot(x-prev[0],z-prev[1])
        prev=(x,z)
        a=stations[max(0,i-1)]; b=stations[min(len(stations)-1,i+1)]
        tx,tz=b[0]-a[0],b[1]-a[1]; L=math.hypot(tx,tz) or 1; tx,tz=tx/L,tz/L
        px,pz=-tz,tx
        for j in range(seg):
            ang=2*math.pi*j/seg; cu,sv=superellipse(ang,exp)
            verts.append((x+px*cu*hh, y+sv*hw, z+pz*cu*hh))
            uvs.append((dist/12.0, j/seg))
    n=len(stations)
    for i in range(n-1):
        for j in range(seg):
            j2=(j+1)%seg
            faces.append((i*seg+j,(i+1)*seg+j,(i+1)*seg+j2,i*seg+j2))
    if cap:
        for idx,st in [(0,stations[0]),(n-1,stations[-1])]:
            ci=len(verts); verts.append((st[0],st[4] if len(st)>4 else 0,st[1])); uvs.append((0.5,0.5))
            for j in range(seg):
                j2=(j+1)%seg
                faces.append((ci,idx*seg+j2,idx*seg+j) if idx==0 else (ci,idx*seg+j,idx*seg+j2))
    return finish(name,verts,faces,uvs,mat,bone,part)

def profile(name,pts,width,mat,bone,part,bevel=0.35):
    """XZ 剖面多边形沿 Y 挤出,两侧收分倒角"""
    cx=sum(p[0] for p in pts)/len(pts); cz=sum(p[1] for p in pts)/len(pts)
    layers=[(-width/2,bevel),(-width/2+bevel,0),(width/2-bevel,0),(width/2,bevel)]
    verts=[];uvs=[];faces=[]
    for y,ins in layers:
        for (x,z) in pts:
            dx,dz=x-cx,z-cz; L=math.hypot(dx,dz) or 1
            verts.append((x-dx/L*ins,y,z-dz/L*ins)); uvs.append((x/12.0,z/12.0))
    n=len(pts)
    for li in range(3):
        for j in range(n):
            j2=(j+1)%n
            faces.append((li*n+j,li*n+j2,(li+1)*n+j2,(li+1)*n+j))
    for li,flip in [(0,True),(3,False)]:
        ci=len(verts); verts.append((cx,layers[li][0],cz)); uvs.append((cx/12,cz/12))
        for j in range(n):
            j2=(j+1)%n
            faces.append((ci,li*n+j,li*n+j2) if flip else (ci,li*n+j2,li*n+j))
    return finish(name,verts,faces,uvs,mat,bone,part)

def cyl_x(name,x0,x1,r,mat,bone,part,z=0,y=0,seg=36,r1=None):
    return loft(name,[(x0,z,r,r,y),( (x0+x1)/2,z,(r+(r1 or r))/2,(r+(r1 or r))/2,y),(x1,z,r1 or r,r1 or r,y)],mat,bone,part,seg=seg,exp=1.0)
def cyl_y(name,x,z,r,length,mat,bone,part,seg=20):
    verts=[];uvs=[];faces=[]
    for yi,y in enumerate([-length/2,length/2]):
        for j in range(seg):
            a=2*math.pi*j/seg; verts.append((x+math.cos(a)*r,y,z+math.sin(a)*r)); uvs.append((j/seg,yi))
    for j in range(seg):
        j2=(j+1)%seg; faces.append((j,seg+j,seg+j2,j2))
    for yi in range(2):
        ci=len(verts); verts.append((x,[-length/2,length/2][yi],z)); uvs.append((.5,.5))
        for j in range(seg):
            j2=(j+1)%seg; faces.append((ci,yi*seg+j2,yi*seg+j) if yi==0 else (ci,yi*seg+j,yi*seg+j2))
    return finish(name,verts,faces,uvs,mat,bone,part)
def rbox(name,center,size,mat,bone,part,rad=0.5):
    bpy.ops.mesh.primitive_cube_add(location=center)
    o=bpy.context.object; o.name=name; o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bev=o.modifiers.new("bev",'BEVEL'); bev.width=rad; bev.segments=4
    bpy.ops.object.modifier_apply(modifier=bev.name)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15); bpy.ops.object.mode_set(mode='OBJECT')
    o.data.materials.append(mats[mat])
    for p in o.data.polygons: p.use_smooth=True
    vg=o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
    objs.append(o); PARTS.setdefault(part,[]).append(o); return o

# ---------- build parts (v31 定版轮廓) ----------
# H01 机匣:渐变截面扫掠,前端收尖入开放窗根部
loft("H01_机匣主体",[(13,1.6,3.3,2.25),(18,1.9,3.7,2.3),(24,2.1,3.7,2.3),(30,2.0,3.4,2.2),(35,1.4,2.5,1.95),(38,0.8,1.5,1.5)],'M01','bone_receiver','H01',seg=24)
# 机匣侧板(定版侧面凹板)
# H02 握把黑菱:后倾弯曲扫掠,底部喇叭口
loft("H02_握把黑菱",[(24.8,-0.6,2.7,1.85),(23.4,-3.5,2.55,1.8),(21.8,-6.5,2.45,1.75),(20.4,-9.0,2.5,1.8),(20.0,-9.9,2.45,1.85)],'M03','bone_receiver','H02',seg=24)
# H03 扳机 / H04 护圈
loft("H03_扳机",[(26.8,-2.2,0.42,0.36),(27.6,-4.2,0.4,0.34),(27.0,-6.0,0.36,0.32)],'M04','bone_trigger','H03',seg=12)
loft("H04_扳机护圈",[(24.8,-3.0,0.5,0.5),(27.8,-3.4,0.48,0.48),(29.2,-5.2,0.48,0.48),(27.5,-6.8,0.5,0.5),(25.2,-6.6,0.5,0.5)],'M01','bone_receiver','H04',seg=12)
# H05 上护盖臂:弯曲薄臂,前端尖喙
loft("H05_上护盖臂",[(27,3.4,1.6,1.95),(36,4.9,1.25,1.9),(48,5.5,1.05,1.8),(62,5.1,1.0,1.7),(74,4.2,1.1,1.6),(80.5,3.1,1.35,1.5),(84,2.35,0.18,0.6)],'M01','bone_receiver','H05',seg=24)
# H06 下护盖臂:自握把底斜上再水平,前端尖喙(固定,不随核心)
loft("H06_下护盖臂",[(17.5,-10.7,1.5,1.8),(23,-8.0,1.45,1.85),(30,-5.6,1.35,1.9),(42,-4.9,1.1,1.8),(58,-4.95,1.05,1.7),(72,-4.6,1.1,1.6),(80.5,-3.7,1.35,1.5),(84,-3.1,0.18,0.6)],'M01','bone_receiver','H06',seg=24)
# H07 深红核心 50 长 x34-84
cyl_x("H07_深红核心",34,84,1.8,'M02','bone_core','H07',seg=48)
# H08/H09 双环 环距21 (48/69) / H10 枪口环+内膛
cyl_x("H08_核心后环",47.2,48.8,2.2,'M04','bone_core','H08',seg=48)
cyl_x("H09_核心前环",68.2,69.8,2.2,'M04','bone_core','H09',seg=48)
cyl_x("H10_枪口环",81,84,2.4,'M01','bone_core','H10',seg=48)
cyl_x("H10_枪口内圈",83.0,84.0,1.15,'M02','bone_core','H10',seg=36)
cyl_x("H10_枪口膛孔",82.6,83.05,0.95,'M03','bone_core','H10',seg=36)
# H11 青蓝光轨:双臂两侧细管
for s in (-1,1):
    loft(f"H11_上光轨{'L' if s<0 else 'R'}",[(32,4.2,0.17,0.12,s*1.92),(48,4.95,0.17,0.12,s*1.82),(64,4.55,0.17,0.12,s*1.72),(78,3.3,0.15,0.1,s*1.55)],'M05','bone_receiver','H11',seg=10,exp=1.0)
    loft(f"H11_下光轨{'L' if s<0 else 'R'}",[(24,-7.2,0.17,0.12,s*1.88),(36,-5.2,0.17,0.12,s*1.85),(58,-5.55,0.17,0.12,s*1.72),(78,-4.3,0.15,0.1,s*1.55)],'M05','bone_receiver','H11',seg=10,exp=1.0)
    loft(f"H11_机匣光轨{'L' if s<0 else 'R'}",[(15,3.6,0.16,0.1,s*2.32),(24,4.0,0.16,0.1,s*2.32),(31,3.6,0.16,0.1,s*2.2)],'M05','bone_receiver','H11',seg=10,exp=1.0)
# H12 后托框架:上梁+立柱+下斜臂 三成员三角框
loft("H12_后托上梁",[(1.5,3.9,1.75,1.8),(8,4.25,1.7,1.8),(15,4.0,1.65,1.85),(20,3.3,1.7,1.9)],'M01','bone_stock','H12',seg=20)
loft("H12_后托立柱",[(1.8,4.6,1.45,1.8),(1.4,0.5,1.35,1.8),(1.8,-3.5,1.4,1.8),(2.4,-5.6,1.45,1.8)],'M01','bone_stock','H12',seg=20)
loft("H12_后托下斜臂",[(2.4,-5.6,1.4,1.75),(8,-7.9,1.3,1.7),(13.5,-9.6,1.25,1.65),(17.2,-10.55,0.5,1.2)],'M01','bone_stock','H12',seg=20)
# H13 托底垫
profile("H13_托底垫",[(0.45,-6.2),(1.7,-6.0),(1.7,5.6),(0.45,5.9)],3.7,'M01','bone_stock','H13',bevel=0.4)
profile("H13_托底胶垫",[(0,-6.0),(0.5,-5.9),(0.5,5.7),(0,5.8)],3.5,'M04','bone_stock','H13',bevel=0.2)
# H14 贴腮板
profile("H14_贴腮板",[(2.2,5.55),(14.5,5.7),(15.5,6.35),(13,6.95),(3,6.9),(2.0,6.3)],3.4,'M01','bone_cheek','H14',bevel=0.35)
# H15 双导杆 x6-28 间距5.5
cyl_x("H15_导杆上",16,28,0.45,'M04','bone_stock','H15',z=3.3,seg=20)
cyl_x("H15_导杆下",16,28,0.45,'M04','bone_stock','H15',z=0.9,seg=20)
# H16 鳍形瞄具
profile("H16_鳍形瞄具",[(25.5,5.6),(35.5,5.9),(36.5,6.4),(30.5,7.5),(26.5,7.1)],0.85,'M01','bone_fin','H16',bevel=0.25)
# H18 舱盖(握把正上方 x20.5-29.5) / H19 光块 / H20 舱座
profile("H18_光块舱盖",[(20.5,5.65),(29.5,5.8),(29.8,6.45),(21,6.55)],4.0,'M01','bone_hatch','H18',bevel=0.3)
rbox("H19_光块",(25,0,3.9),(7.5,3.0,2.6),'M05','bone_cell','H19',rad=0.55)
rbox("H20_光块舱座",(25,0,2.2),(8.5,3.6,1.6),'M04','bone_receiver','H20',rad=0.35)
for i,dx in enumerate((-2.4,0,2.4)):
    rbox(f"H20_触点{i+1}",(25+dx,0,3.15),(1.1,1.6,0.35),'M05','bone_receiver','H20',rad=0.12)
# H21 滑道衬套
cyl_x("H21_衬套前",33,36,1.92,'M04','bone_receiver','H21',seg=36)
cyl_x("H21_衬套后",30,33,1.92,'M04','bone_receiver','H21',seg=36)
# H22 销钉组
pins=[(30,4.6),(30,-5.2),(15,4.0),(36,4.9),(36,-5.0),(20,5.9),(25,-1.2),(3,4.2),(3,-4.8),(17,-10.2),(62,5.1),(62,-4.95)]
for i,(x,z) in enumerate(pins):
    cyl_y(f"H22_销钉{i+1:02d}",x,z,0.38,4.15,'M04','bone_receiver' if x>=15 else 'bone_stock','H22')
# H17 悬浮镜投影环(虚拟,无碰撞)
bpy.ops.mesh.primitive_torus_add(major_radius=3.0,minor_radius=0.13,major_segments=48,minor_segments=10,location=(30,0,13.5),rotation=(0,math.radians(90),0))
holo=bpy.context.object; holo.name="H17_悬浮镜投影环"; holo.data.materials.append(mats['M05'])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
objs.append(holo); PARTS['H17']=[holo]
for nm,rot in [("H17_投影十字H",(0,0,0)),("H17_投影十字V",(0,0,0))]:
    pass
rbox("H17_投影十字横",(30,0,13.5),(0.12,5.6,0.12),'M05','bone_receiver','H17',rad=0.05)
rbox("H17_投影十字竖",(30,0,13.5),(0.12,0.12,5.6),'M05','bone_receiver','H17',rad=0.05)
# fix: cross bars belong to holo visibility group, remove their vg effect by renaming group
for o in PARTS['H17'][1:]:
    if o.vertex_groups: o.vertex_groups.remove(o.vertex_groups[0])

# ---------- armature ----------
arm_data=bpy.data.armatures.new("Armature"); arm=bpy.data.objects.new("Armature",arm_data)
scene.collection.objects.link(arm)
BONES={'bone_receiver':(20,0,0),'bone_core':(34,0,0),'bone_stock':(10,0,0),'bone_cheek':(2.2,0,6.0),
       'bone_fin':(26.5,0,5.8),'bone_hatch':(20.5,0,6.0),'bone_cell':(25,0,3.9),'bone_trigger':(26.8,0,-2.2)}
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
for b,(x,y,z) in BONES.items():
    eb=arm_data.edit_bones.new(b); eb.head=(x,y,z); eb.tail=(x+10,y,z)
    if b in ('bone_cheek',): eb.parent=arm_data.edit_bones['bone_stock']
bpy.ops.object.mode_set(mode='OBJECT')
for o in objs:
    if o.name.startswith("H17"): continue
    mod=o.modifiers.new("Armature",'ARMATURE'); mod.object=arm
    o.parent=arm

def local_axis(bone,world):
    m=arm.pose.bones[bone].bone.matrix_local.to_3x3()
    for i in range(3):
        col=Vector((m[0][i],m[1][i],m[2][i]))
        if abs(col.dot(Vector(world)))>0.9:
            return i, (1 if col.dot(Vector(world))>0 else -1)
    return 1,1
# keyframes: 1步枪 30狙击 60步枪 90装弹
for bone,vals in [('bone_core',{1:0,30:34,60:0,90:0}),('bone_stock',{1:0,30:-10,60:0,90:0})]:
    pb=arm.pose.bones[bone]
    for f,dx in vals.items(): pb.location=(0,dx,0); pb.keyframe_insert('location',frame=f)
for bone,vals in [('bone_fin',{1:0,30:-38,60:0,90:0}),('bone_cheek',{1:0,30:16,60:0,90:0}),
                  ('bone_hatch',{1:0,30:0,60:0,90:-68}),('bone_trigger',{1:0,30:0,60:0,90:0})]:
    i,sign=local_axis(bone,(0,1,0)); pb=arm.pose.bones[bone]; pb.rotation_mode='XYZ'
    for f,deg in vals.items():
        e=[0,0,0]; e[i]=sign*math.radians(deg); pb.rotation_euler=e; pb.keyframe_insert('rotation_euler',frame=f)
i,sign=local_axis('bone_cell',(0,0,1)); pb=arm.pose.bones['bone_cell']
for f,dz in {1:0,30:0,60:0,90:4.6}.items():
    loc=[0,0,0]; loc[i]=sign*dz; pb.location=loc; pb.keyframe_insert('location',frame=f)
# holo visibility/scale
for o in PARTS['H17']:
    for f,s in {1:0.001,24:0.001,30:1.0,54:1.0,60:0.001,90:0.001}.items():
        o.scale=(s,s,s); o.keyframe_insert('scale',frame=f)
    o.scale=(0.001,0.001,0.001)
if arm.animation_data and arm.animation_data.action:
    for fc in arm.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
scene.frame_start=1; scene.frame_end=90

# ---------- collision proxies (hidden collection) ----------
col=bpy.data.collections.new("Collision_UCX"); scene.collection.children.link(col)
def proxy(name,center,size):
    bpy.ops.mesh.primitive_cube_add(location=center); o=bpy.context.object; o.name=name; o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); o.hide_render=True; return o
proxy("UCX_机匣",(24,0,1.5),(24,4.8,9)); proxy("UCX_上臂",(56,0,4.0),(56,3.9,3.2))
proxy("UCX_下臂",(50,0,-5.5),(68,3.9,4.5)); proxy("UCX_核心",(59,0,0),(50,4.4,4.4))
proxy("UCX_后托",(9,0,-1),(20,4.0,14)); proxy("UCX_握把",(21.5,0,-6),(6,3.6,11))
col.hide_viewport=True

# ---------- measure ----------
def bbox(frame):
    scene.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get()
    xs=[];ys=[];zs=[]
    for o in objs:
        if o.name.startswith("H17"): continue
        eo=o.evaluated_get(dg)
        for c in eo.bound_box:
            v=eo.matrix_world@Vector(c); xs.append(v.x);ys.append(v.y);zs.append(v.z)
    return [min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)]
report={"bbox":{str(f):bbox(f) for f in (1,30,60,90)},"parts":{}}
for part,os_ in sorted(PARTS.items()):
    tris=0;verts=0;nonman=0
    for o in os_:
        me=o.data; me.calc_loop_triangles(); tris+=len(me.loop_triangles); verts+=len(me.vertices)
        bm=bmesh.new(); bm.from_mesh(me)
        nonman+=sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    report["parts"][part]={"objects":[o.name for o in os_],"tris":tris,"verts":verts,"nonmanifold_edges":nonman}
report["total_tris"]=sum(p["tris"] for p in report["parts"].values())
print("REPORT",json.dumps(report,ensure_ascii=False))

# ---------- renders ----------
scene.render.engine='CYCLES'
scene.cycles.samples=8; scene.cycles.device='CPU'; scene.cycles.use_denoising=False
scene.cycles.max_bounces=3; scene.cycles.diffuse_bounces=1; scene.cycles.glossy_bounces=1
scene.render.resolution_x=1600; scene.render.resolution_y=800
scene.render.film_transparent=False
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1)
world.node_tree.nodes["Background"].inputs[1].default_value=1.15
scene.view_settings.view_transform='Standard'
def light(loc,energy=900):
    ld=bpy.data.lights.new("L",'AREA'); ld.energy=energy; ld.shape='RECTANGLE'; ld.size=120; ld.size_y=60
    o=bpy.data.objects.new("L",ld); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=((Vector((45,0,0))-Vector(loc)).to_track_quat('-Z','Y')).to_euler(); return o
light((45,-140,90)); light((45,140,40),450); light((-60,-80,120),350)
cam_data=bpy.data.cameras.new("Cam"); cam_data.type='ORTHO'; cam=bpy.data.objects.new("Cam",cam_data)
scene.collection.objects.link(cam); scene.camera=cam
def shot(path,loc,target=(45,0,0),ortho=105):
    cam.location=loc; cam_data.ortho_scale=ortho
    cam.rotation_euler=((Vector(target)-Vector(loc)).to_track_quat('-Z','Y')).to_euler()
    scene.render.filepath=path; bpy.ops.render.render(write_still=True)
STATES=[(1,"步枪形态-84cm"),(30,"狙击形态-128cm"),(90,"光块装弹-84cm")]
VIEWS=[("侧面",(45,-220,0),105),("45度",(-70,-190,95),115),("顶面",(45,0,230),105),("正面",(240,0,0),34),("背面",(-160,0,0),34)]
# effect + white membrane (material override via swapping slots)
orig_mats={o.name:[s.material for s in o.material_slots] for o in objs}
for frame,label in STATES:
    scene.frame_set(frame)
    cx=42 if frame!=30 else 54; ortho=100 if frame!=30 else 142
    shot(os.path.join(ROOT,"01-形态效果图",label+"-效果侧面.png"),(cx,-220,2),(cx,0,0),ortho)
    shot(os.path.join(ROOT,"01-形态效果图",label+"-效果45度.png"),(cx-95,-185,95),(cx,0,0),ortho+14)
for o in objs:
    for s in o.material_slots: s.material=white
for frame,label in STATES:
    scene.frame_set(frame); cx=42 if frame!=30 else 54
    for vname,loc,ortho in VIEWS:
        l=(cx+loc[0]-45,loc[1],loc[2]); t=(cx,0,0)
        if vname in ("正面","背面"): l=(loc[0]+(30 if frame==30 else 0),0,0)
        shot(os.path.join(ROOT,"02-白膜多视角",f"{label}-白膜{vname}.png"),l,t,ortho if frame!=30 else ortho*1.35)
# topology wireframe overlay renders (side+45, rifle+sniper)
for o in objs:
    for s in o.material_slots: s.material=white
    wm=o.modifiers.new("wire",'WIREFRAME'); wm.thickness=0.045; wm.use_replace=False; wm.material_offset=1
    if len(o.material_slots)<2: o.data.materials.append(mats['M04'])
    else: o.material_slots[1].material=mats['M04']
for frame,label in [(1,"步枪形态-84cm"),(30,"狙击形态-128cm")]:
    scene.frame_set(frame); cx=42 if frame!=30 else 54; ortho=100 if frame!=30 else 142
    shot(os.path.join(ROOT,"06-拓扑UV",label+"-拓扑线框侧面.png"),(cx,-220,2),(cx,0,0),ortho)
    shot(os.path.join(ROOT,"06-拓扑UV",label+"-拓扑线框45度.png"),(cx-95,-185,95),(cx,0,0),ortho+14)
for o in objs:
    if "wire" in o.modifiers: o.modifiers.remove(o.modifiers["wire"])
    for s,m in zip(o.material_slots,orig_mats[o.name]): s.material=m
# exploded (rifle frame, offset object locations, restore after)
scene.frame_set(1)
OFF={'H05':(0,0,13),'H06':(0,0,-13),'H07':(16,0,0),'H08':(16,0,7),'H09':(16,0,-7),'H10':(26,0,0),
     'H12':(-15,0,0),'H13':(-24,0,0),'H14':(-15,0,9),'H15':(-8,0,0),'H16':(0,0,15),'H18':(0,0,12),
     'H19':(0,0,20),'H02':(0,0,-9),'H01':(0,0,0),'H11':(0,10,0),'H22':(0,-10,0),'H21':(8,0,6),'H20':(0,0,7),'H03':(6,0,-8),'H04':(3,0,-13)}
saved={o.name:tuple(o.location) for o in objs}
for part,os_ in PARTS.items():
    if part=='H17': continue
    for o in os_: o.location=Vector(saved[o.name])+Vector(OFF.get(part,(0,0,0)))
shot(os.path.join(ROOT,"03-爆炸分解","爆炸分解-侧面.png"),(45,-240,2),(45,0,0),125)
shot(os.path.join(ROOT,"03-爆炸分解","爆炸分解-45度.png"),(-60,-205,105),(45,0,0),135)
for o in objs: o.location=saved[o.name]
# per-part single renders (effect side+45, white side), rifle frame
scene.frame_set(1); scene.render.resolution_x=900; scene.render.resolution_y=560
for part,os_ in sorted(PARTS.items()):
    d=os.path.join(ROOT,"04-分件单图",part); os.makedirs(d,exist_ok=True)
    for o in objs: o.hide_render=o not in os_
    if part=='H17':
        for o in os_: o.scale=(1,1,1)
    # part center/size from bound boxes (world, frame1; holo at origin scale)
    dg=bpy.context.evaluated_depsgraph_get(); pts=[]
    for o in os_:
        eo=o.evaluated_get(dg)
        pts += [eo.matrix_world@Vector(c) for c in eo.bound_box]
    cx=(min(p.x for p in pts)+max(p.x for p in pts))/2; cz=(min(p.z for p in pts)+max(p.z for p in pts))/2
    size=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.z for p in pts)-min(p.z for p in pts),4)
    shot(os.path.join(d,part+"-效果侧面.png"),(cx,-160,cz),(cx,0,cz),size*1.35)
    shot(os.path.join(d,part+"-效果45度.png"),(cx-size*0.8,-135,cz+size*0.75),(cx,0,cz),size*1.5)
    for o in os_:
        for s in o.material_slots: s.material=white
    shot(os.path.join(d,part+"-白膜侧面.png"),(cx,-160,cz),(cx,0,cz),size*1.35)
    for o in os_:
        for s,m in zip(o.material_slots,orig_mats[o.name]): s.material=m
    if part=='H17':
        for o in os_: o.scale=(0.001,0.001,0.001)
for o in objs: o.hide_render=False
scene.render.resolution_x=1600; scene.render.resolution_y=800

# UV export data
uvdata={}
for part,os_ in PARTS.items():
    polys=[]
    for o in os_:
        me=o.data; uv=me.uv_layers.active
        for p in me.polygons:
            polys.append([[uv.data[li].uv.x,uv.data[li].uv.y] for li in p.loop_indices])
    uvdata[part]=polys
with open(os.path.join(ROOT,"06-拓扑UV","uv-data.json"),"w") as f: json.dump(uvdata,f)
with open(os.path.join(ROOT,"08-施工文档","measure-report.json"),"w") as f: json.dump(report,f,ensure_ascii=False,indent=1)

# ---------- export ----------
scene.frame_set(1)
for o in objs: o.select_set(True)
arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"09-模型文件","yujin-hot-weapon-v37.blend"))
def export_glb(path,decimate=None):
    if decimate:
        for o in objs:
            dm=o.modifiers.new("lod",'DECIMATE'); dm.ratio=decimate
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,
        export_animations=True,export_apply=True,export_yup=True)
    if decimate:
        for o in objs:
            if "lod" in o.modifiers: o.modifiers.remove(o.modifiers["lod"])
export_glb(os.path.join(ROOT,"09-模型文件","yujin-hot-weapon-v37-LOD0.glb"))
export_glb(os.path.join(ROOT,"09-模型文件","yujin-hot-weapon-v37-LOD1.glb"),0.5)
export_glb(os.path.join(ROOT,"09-模型文件","yujin-hot-weapon-v37-LOD2.glb"),0.22)
# OBJ static rifle (apply pose frame1 via evaluated mesh copy is complex; export selection)
bpy.ops.wm.obj_export(filepath=os.path.join(ROOT,"09-模型文件","yujin-hot-weapon-v37-rifle.obj"),export_selected_objects=True,apply_modifiers=True)
# copy final reference images
for f in os.listdir(FINAL):
    if f.endswith(".webp"): shutil.copy(os.path.join(FINAL,f),os.path.join(ROOT,"01-形态效果图","定版原图",f))
print("DONE total_tris",report["total_tris"],"bbox",report["bbox"])
