# -*- coding: utf-8 -*-
"""余烬冷兵器 v38 真建模:按 v31 定版四态 loft/剖面挤出真网格,骨骼动画,渲染,导出。
坐标 cm,X 武器长轴,Z 上,Y 宽。中央界面黑握15(-12..3)+深红9(3..12)冻结。
四态:原型55(-27.5..27.5)/短刃55(-15..40)/长剑85(-15..70)/长枪185(-92.5..92.5)
"""
import bpy, bmesh, math, os, json, shutil
from mathutils import Vector
ROOT=os.path.expanduser("~/workspace/proactivity/yujin-weapons-minimal/engineering-pack-v38-cold-true")
SRC_TEX=os.path.expanduser("~/workspace/proactivity/yujin-weapons-minimal/engineering-pack-v37-hot-true/05-材质PBR")
FINAL=os.path.expanduser("~/workspace/proactivity/yujin-weapons-minimal/design-v31-cold-fixed")
for d in ["01-形态效果图/定版原图","02-白膜多视角","03-爆炸分解","04-分件单图","05-材质PBR","06-拓扑UV/分件UV","07-尺寸标注","09-模型文件"]:
    os.makedirs(os.path.join(ROOT,d),exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=0.01
MATDEF={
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
        bsdf.inputs["Emission Strength"].default_value=0.35 if code=='M02' else 2.2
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
def superellipse(a,exp=0.85):
    c,s=math.cos(a),math.sin(a)
    return (math.copysign(abs(c)**exp,c),math.copysign(abs(s)**exp,s))
def loft(name,stations,mat,bone,part,seg=24,exp=0.85,cap=True):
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
            verts.append((x+px*cu*hh,y+sv*hw,z+pz*cu*hh)); uvs.append((dist/12.0,j/seg))
    n=len(stations)
    for i in range(n-1):
        for j in range(seg):
            j2=(j+1)%seg; faces.append((i*seg+j,(i+1)*seg+j,(i+1)*seg+j2,i*seg+j2))
    if cap:
        for idx,st in [(0,stations[0]),(n-1,stations[-1])]:
            ci=len(verts); verts.append((st[0],st[4] if len(st)>4 else 0,st[1])); uvs.append((0.5,0.5))
            for j in range(seg):
                j2=(j+1)%seg
                faces.append((ci,idx*seg+j2,idx*seg+j) if idx==0 else (ci,idx*seg+j,idx*seg+j2))
    return finish(name,verts,faces,uvs,mat,bone,part)
def profile(name,pts,width,mat,bone,part,bevel=0.18,y0=0):
    cx=sum(p[0] for p in pts)/len(pts); cz=sum(p[1] for p in pts)/len(pts)
    layers=[(-width/2,bevel),(-width/2+bevel,0),(width/2-bevel,0),(width/2,bevel)]
    verts=[];uvs=[];faces=[]
    for y,ins in layers:
        for (x,z) in pts:
            dx,dz=x-cx,z-cz; L=math.hypot(dx,dz) or 1
            verts.append((x-dx/L*ins,y0+y,z-dz/L*ins)); uvs.append((x/12.0,z/12.0))
    n=len(pts)
    for li in range(3):
        for j in range(n):
            j2=(j+1)%n; faces.append((li*n+j,li*n+j2,(li+1)*n+j2,(li+1)*n+j))
    for li,flip in [(0,True),(3,False)]:
        ci=len(verts); verts.append((cx,y0+layers[li][0],cz)); uvs.append((cx/12,cz/12))
        for j in range(n):
            j2=(j+1)%n
            faces.append((ci,li*n+j,li*n+j2) if flip else (ci,li*n+j2,li*n+j))
    return finish(name,verts,faces,uvs,mat,bone,part)
def cyl_x(name,x0,x1,r,mat,bone,part,z=0,y=0,seg=36,r1=None):
    return loft(name,[(x0,z,r,r,y),((x0+x1)/2,z,(r+(r1 or r))/2,(r+(r1 or r))/2,y),(x1,z,r1 or r,r1 or r,y)],mat,bone,part,seg=seg,exp=1.0)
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

# ---- 中央冻结件 ----
loft("C01_黑菱握把",[(-12,0,2.05,2.05),(-11,0,2.35,2.35),(-4,0,2.38,2.38),(2,0,2.35,2.35),(3,0,2.15,2.15)],'M03','bone_center','C01',seg=40,exp=0.95)
loft("C02_深红段",[(3,0,2.2,2.2),(3.8,0,2.45,2.45),(11.2,0,2.45,2.45),(12,0,2.2,2.2)],'M02','bone_center','C02',seg=40,exp=0.95)
# 尾盖(原型位)
loft("C03_左尾盖",[(-27.5,0,1.7,1.7),(-27.2,0,2.25,2.25),(-26,0,2.32,2.32),(-25.5,0,2.15,2.15)],'M01','bone_tailL','C03',seg=36,exp=0.95)
loft("C05_右尾盖",[(25.5,0,2.15,2.15),(26,0,2.32,2.32),(27.2,0,2.25,2.25),(27.5,0,1.7,1.7)],'M01','bone_tailR','C05',seg=36,exp=0.95)
# 开放框架:上下轨+中央脊+青蓝线(原型位,滑入握把隐藏)
def frame(part,bone,x0,x1,label):
    s=1 if x1>x0 else -1
    for zs,zn in [(1,'上轨'),(-1,'下轨')]:
        loft(f"{part}_{label}{zn}",[(x0,zs*1.68,0.34,1.12),((x0+x1)/2,zs*1.5,0.3,1.05),(x1,zs*1.7,0.36,1.15)],'M01',bone,part,seg=20)
    loft(f"{part}_{label}中央脊",[(x0,0,0.72,1.28),((x0+x1)/2,0,0.62,1.2),(x1,0,0.78,1.32)],'M01',bone,part,seg=20)
    for ys in (-1,1):
        cyl_x(f"{part}_{label}青蓝线{'L' if ys<0 else 'R'}",min(x0,x1)+1,max(x0,x1)-1,0.1,'M05',bone,part,y=ys*1.3,seg=10)
frame('C04','bone_frameL',-25.5,-12,'左框架')
frame('C06','bone_frameR',25.5,12,'右框架')
# 刃段(长剑位几何:段1 12..42 段2 40..70尖) 上下刃轨+中央脊,双叶Y错开嵌套
def blade(part,bone,x0,x1,h0,h1,tip,y0,label):
    if tip:
        top=[(x0,h0),(x1-7,h1),(x1,0),(x1-7,0.42),(x0,0.5)]
        bot=[(x0,-0.5),(x1-7,-0.42),(x1,0),(x1-7,-h1),(x0,-h0)]
        spine=[(x0,0.34),(x1-4,0.2),(x1,0),(x1-4,-0.2),(x0,-0.34)]
    else:
        top=[(x0,h0),(x1,h1),(x1,0.55),(x0,0.5)]
        bot=[(x0,-0.5),(x1,-0.55),(x1,-h1),(x0,-h0)]
        spine=[(x0,0.34),(x1,0.3),(x1,-0.3),(x0,-0.34)]
    profile(f"{part}_{label}上刃轨",top,0.62,'M01',bone,part,bevel=0.14,y0=y0)
    profile(f"{part}_{label}下刃轨",bot,0.62,'M01',bone,part,bevel=0.14,y0=y0)
    profile(f"{part}_{label}中央脊",spine,0.5,'M04',bone,part,bevel=0.1,y0=y0)
    for ys in (-1,1):
        cyl_x(f"{part}_{label}青蓝线{'L' if ys<0 else 'R'}",x0+1,x1-(3 if tip else 1),0.09,'M05',bone,part,y=y0+ys*0.36,seg=10)
blade('C07','bone_blade1',12,42,1.85,1.55,False,-0.36,'刃段1')
blade('C08','bone_blade2',40,70,1.5,1.15,True,0.36,'刃段2')
# 长枪杆段(长枪位几何,每段22可见20重叠2,半径递减伸缩)
def shaft(part,bone,x0,x1,r,label):
    loft(f"{part}_{label}杆筒",[(x0,0,r*0.92,r*0.92),(x0+(x1-x0)*0.12,0,r,r),(x1-(x1-x0)*0.12,0,r,r),(x1,0,r*0.92,r*0.92)],'M01',bone,part,seg=36,exp=0.95)
    for ys in (-1,1):
        profile(f"{part}_{label}青蓝槽{'L' if ys<0 else 'R'}",
                [(min(x0,x1)+3,0.38),(max(x0,x1)-3,0.38),(max(x0,x1)-2,0),(max(x0,x1)-3,-0.38),(min(x0,x1)+3,-0.38),(min(x0,x1)+2,0)],
                0.3,'M05',bone,part,bevel=0.08,y0=ys*(r-0.08))
shaft('C09','bone_shaftL1',-34,-12,2.18,'左杆段1')
shaft('C10','bone_shaftL2',-54,-32,2.06,'左杆段2')
shaft('C11','bone_shaftL3',-74,-52,1.94,'左杆段3')
shaft('C12','bone_shaftR1',12,34,2.18,'右杆段1')
shaft('C13','bone_shaftR2',32,54,2.06,'右杆段2')
shaft('C14','bone_shaftR3',52,74,1.94,'右杆段3')
# 长枪双端刃(长枪位,20.5)
def spear_blade(part,bone,x_root,x_tip,label):
    # 以根->尖方向建 profile(点序任意)
    top=[(x_root,1.55),(x_root+(x_tip-x_root)*0.55,1.05),(x_tip,0),(x_root+(x_tip-x_root)*0.55,0.35),(x_root,0.45)]
    bot=[(x_root,-0.45),(x_root+(x_tip-x_root)*0.55,-0.35),(x_tip,0),(x_root+(x_tip-x_root)*0.55,-1.05),(x_root,-1.55)]
    spine=[(x_root,0.3),(x_root+(x_tip-x_root)*0.8,0.16),(x_tip,0),(x_root+(x_tip-x_root)*0.8,-0.16),(x_root,-0.3)]
    profile(f"{part}_{label}上刃轨",top,0.58,'M01',bone,part,bevel=0.13)
    profile(f"{part}_{label}下刃轨",bot,0.58,'M01',bone,part,bevel=0.13)
    profile(f"{part}_{label}中央脊",spine,0.46,'M04',bone,part,bevel=0.09)
    for ys in (-1,1):
        cyl_x(f"{part}_{label}青蓝线{'L' if ys<0 else 'R'}",min(x_root,x_tip)+2.5,max(x_root,x_tip)-2.5,0.09,'M05',bone,part,y=ys*0.34,seg=10)
spear_blade('C15','bone_spearL',-72,-92.5,'左枪刃')
spear_blade('C16','bone_spearR',72,92.5,'右枪刃')
# 中央青蓝线/压缩叠环/接缝环销/内芯
for ys in (-1,1):
    cyl_x(f"C17_中央青蓝线{'L' if ys<0 else 'R'}",-12,12,0.1,'M05','bone_center','C17',y=ys*2.42,seg=10)
for i in range(3):
    cyl_x(f"C18_压缩叠环{i+1}",-14.1+i*0.65,-13.55+i*0.65,2.28,'M01','bone_ring','C18',seg=36)
for i,x in enumerate([-12.3,2.7,12.0]):
    cyl_x(f"C19_接缝环{i+1}",x,x+0.55,2.52,'M04','bone_center','C19',seg=40)
for i,(x,z) in enumerate([(-12,0),(3,0),(12,0),(-25.5,0),(25.5,0)]):
    cyl_y(f"C19_销钉{i+1}",x,z,0.34,4.9,'M04','bone_center' if abs(x)<=12 else ('bone_tailL' if x<0 else 'bone_tailR'),'C19')
cyl_x("C20_内芯导杆",-12,12,0.52,'M04','bone_center','C20',seg=20)
for ys in (-1,1):
    cyl_x(f"C20_内芯青蓝线{'L' if ys<0 else 'R'}",-11,11,0.09,'M05','bone_center','C20',y=ys*0.55,seg=10)

# ---- 骨骼 ----
arm_data=bpy.data.armatures.new("Armature"); arm=bpy.data.objects.new("Armature",arm_data)
scene.collection.objects.link(arm)
BONES=['bone_center','bone_tailL','bone_tailR','bone_frameL','bone_frameR','bone_blade1','bone_blade2',
'bone_shaftL1','bone_shaftL2','bone_shaftL3','bone_shaftR1','bone_shaftR2','bone_shaftR3',
'bone_spearL','bone_spearR','bone_ring']
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
for b in BONES:
    eb=arm_data.edit_bones.new(b); eb.head=(0,0,0); eb.tail=(10,0,0)
    if b!='bone_center': eb.parent=arm_data.edit_bones['bone_center']
bpy.ops.object.mode_set(mode='OBJECT')
for o in objs:
    mod=o.modifiers.new("Armature",'ARMATURE'); mod.object=arm; o.parent=arm
# 四态骨骼X位移(刚性平移,不缩放):帧1原型 30短刃 60长剑 90长枪 120原型
# 刃几何在长剑位;杆/枪刃几何在长枪位;框架/尾盖在原型位;叠环在短刃位
DX={
 'bone_center':[0,0,0,0,0],
 'bone_tailL':[0,12.5,12.5,-44.5,0],
 'bone_tailR':[0,-36,-36,44.5,0],
 'bone_frameL':[0,12.5,12.5,12.5,0],
 'bone_frameR':[0,-24,-24,-24,0],
 'bone_blade1':[-39,-16,0,-39,-39],
 'bone_blade2':[-67,-30,0,-67,-67],
 'bone_shaftL1':[22,22,22,0,22],
 'bone_shaftL2':[42,42,42,0,42],
 'bone_shaftL3':[62,62,62,0,62],
 'bone_shaftR1':[-22,-22,-22,0,-22],
 'bone_shaftR2':[-42,-42,-42,0,-42],
 'bone_shaftR3':[-62,-62,-62,0,-62],
 'bone_spearL':[80.5,80.5,80.5,0,80.5],
 'bone_spearR':[-80.5,-80.5,-80.5,0,-80.5],
 'bone_ring':[-13.2,0,0,-13.2,-13.2],
}
FRAMES=[1,30,60,90,120]
for bone,vals in DX.items():
    pb=arm.pose.bones[bone]
    for f,dx in zip(FRAMES,vals):
        pb.location=(0,dx,0); pb.keyframe_insert('location',frame=f)
if arm.animation_data and arm.animation_data.action:
    for fc in arm.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
scene.frame_start=1; scene.frame_end=120

# 碰撞代理
col=bpy.data.collections.new("Collision_UCX"); scene.collection.children.link(col)
def proxy(name,center,size):
    bpy.ops.mesh.primitive_cube_add(location=center); o=bpy.context.object; o.name=name; o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); o.hide_render=True; return o
proxy("UCX_中央界面",(0,0,0),(24,5.1,5.1)); proxy("UCX_原型左框架",(-19,0,0),(17,4.7,4.7))
proxy("UCX_原型右框架",(19,0,0),(17,4.7,4.7)); proxy("UCX_长剑刃",(41,0,0),(58,1.6,3.8))
proxy("UCX_长枪左杆",(-52,0,0),(81,4.4,4.4)); proxy("UCX_长枪右杆",(52,0,0),(81,4.4,4.4))
col.hide_viewport=True

# 实测
def bbox(frame):
    scene.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get()
    xs=[];ys=[];zs=[]
    for o in objs:
        eo=o.evaluated_get(dg)
        for c in eo.bound_box:
            v=eo.matrix_world@Vector(c); xs.append(v.x);ys.append(v.y);zs.append(v.z)
    return [min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)]
report={"bbox":{str(f):bbox(f) for f in FRAMES},"parts":{}}
for part,os_ in sorted(PARTS.items()):
    tris=verts=nonman=0
    for o in os_:
        me=o.data; me.calc_loop_triangles(); tris+=len(me.loop_triangles); verts+=len(me.vertices)
        bm=bmesh.new(); bm.from_mesh(me)
        nonman+=sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    report["parts"][part]={"objects":[o.name for o in os_],"tris":tris,"verts":verts,"nonmanifold_edges":nonman}
report["total_tris"]=sum(p["tris"] for p in report["parts"].values())
print("REPORT",json.dumps(report,ensure_ascii=False))

# 渲染
scene.render.engine='CYCLES'; scene.cycles.samples=8; scene.cycles.device='CPU'
scene.cycles.use_denoising=False; scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=1; scene.cycles.glossy_bounces=1
scene.render.resolution_x=1600; scene.render.resolution_y=800; scene.render.film_transparent=False
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1)
world.node_tree.nodes["Background"].inputs[1].default_value=1.15
scene.view_settings.view_transform='Standard'
def light(loc,energy=900):
    ld=bpy.data.lights.new("L",'AREA'); ld.energy=energy; ld.shape='RECTANGLE'; ld.size=160; ld.size_y=70
    o=bpy.data.objects.new("L",ld); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=((Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y')).to_euler(); return o
light((0,-160,100)); light((0,160,50),450); light((-80,-90,130),350)
cam_data=bpy.data.cameras.new("Cam"); cam_data.type='ORTHO'; cam=bpy.data.objects.new("Cam",cam_data)
scene.collection.objects.link(cam); scene.camera=cam
def shot(path,loc,target=(0,0,0),ortho=70):
    cam.location=loc; cam_data.ortho_scale=ortho
    cam.rotation_euler=((Vector(target)-Vector(loc)).to_track_quat('-Z','Y')).to_euler()
    scene.render.filepath=path; bpy.ops.render.render(write_still=True)
STATES=[(1,"原型短棍-55cm",0,68),(30,"短刃-55cm",12.5,68),(60,"长剑-85cm",27.5,100),(90,"长枪-185cm",0,205)]
for frame,label,cx,ortho in STATES:
    scene.frame_set(frame)
    shot(os.path.join(ROOT,"01-形态效果图",label+"-效果侧面.png"),(cx,-240,2),(cx,0,0),ortho)
    shot(os.path.join(ROOT,"01-形态效果图",label+"-效果45度.png"),(cx-ortho*0.55,-210,ortho*0.55),(cx,0,0),ortho+14)
orig_mats={o.name:[s.material for s in o.material_slots] for o in objs}
for o in objs:
    for s in o.material_slots: s.material=white
for frame,label,cx,ortho in STATES:
    scene.frame_set(frame)
    for vname,loc,tgt,oo in [("侧面",(cx,-240,0),(cx,0,0),ortho),("45度",(cx-ortho*0.55,-210,ortho*0.55),(cx,0,0),ortho+14),
            ("顶面",(cx,0,260),(cx,0,0),ortho),("正面",(cx+260,0,0),(cx,0,0),18),("背面",(cx-260,0,0),(cx,0,0),18)]:
        shot(os.path.join(ROOT,"02-白膜多视角",f"{label}-白膜{vname}.png"),loc,tgt,oo)
# 拓扑线框 原型+长枪
for o in objs:
    wm=o.modifiers.new("wire",'WIREFRAME'); wm.thickness=0.045; wm.use_replace=False; wm.material_offset=1
    if len(o.material_slots)<2: o.data.materials.append(mats['M04'])
    else: o.material_slots[1].material=mats['M04']
for frame,label,cx,ortho in [(1,"原型短棍-55cm",0,68),(90,"长枪-185cm",0,205)]:
    scene.frame_set(frame)
    shot(os.path.join(ROOT,"06-拓扑UV",label+"-拓扑线框侧面.png"),(cx,-240,2),(cx,0,0),ortho)
    shot(os.path.join(ROOT,"06-拓扑UV",label+"-拓扑线框45度.png"),(cx-ortho*0.55,-210,ortho*0.55),(cx,0,0),ortho+14)
for o in objs:
    if "wire" in o.modifiers: o.modifiers.remove(o.modifiers["wire"])
    for s,m in zip(o.material_slots,orig_mats[o.name]): s.material=m
# 爆炸分解(长枪态展开,分件错开)
scene.frame_set(90)
OFF={'C01':(0,0,14),'C02':(0,0,14),'C03':(-10,0,10),'C05':(10,0,10),'C04':(-6,0,-14),'C06':(6,0,-14),
'C07':(0,12,-16),'C08':(14,12,-16),'C09':(0,0,9),'C10':(0,0,16),'C11':(0,0,23),'C12':(0,0,9),'C13':(0,0,16),'C14':(0,0,23),
'C15':(-12,0,0),'C16':(12,0,0),'C17':(0,14,14),'C18':(-16,0,-8),'C19':(0,-14,8),'C20':(0,0,-22)}
saved={o.name:tuple(o.location) for o in objs}
for part,os_ in PARTS.items():
    for o in os_: o.location=Vector(saved[o.name])+Vector(OFF.get(part,(0,0,0)))
shot(os.path.join(ROOT,"03-爆炸分解","爆炸分解-侧面.png"),(0,-260,2),(0,0,0),235)
shot(os.path.join(ROOT,"03-爆炸分解","爆炸分解-45度.png"),(-120,-220,120),(0,0,0),250)
for o in objs: o.location=saved[o.name]
# 分件单图(长枪态取杆刃/原型取框架尾盖,统一长枪态+隐藏其余;框架尾盖在长枪位亦可见)
scene.frame_set(90); scene.render.resolution_x=900; scene.render.resolution_y=560
for part,os_ in sorted(PARTS.items()):
    d=os.path.join(ROOT,"04-分件单图",part); os.makedirs(d,exist_ok=True)
    for o in objs: o.hide_render=o not in os_
    dg=bpy.context.evaluated_depsgraph_get(); pts=[]
    for o in os_:
        eo=o.evaluated_get(dg); pts+=[eo.matrix_world@Vector(c) for c in eo.bound_box]
    cx=(min(p.x for p in pts)+max(p.x for p in pts))/2; cz=(min(p.z for p in pts)+max(p.z for p in pts))/2
    size=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.z for p in pts)-min(p.z for p in pts),5)
    shot(os.path.join(d,part+"-效果侧面.png"),(cx,-170,cz),(cx,0,cz),size*1.3)
    shot(os.path.join(d,part+"-效果45度.png"),(cx-size*0.8,-145,cz+size*0.75),(cx,0,cz),size*1.45)
    for o in os_:
        for s in o.material_slots: s.material=white
    shot(os.path.join(d,part+"-白膜侧面.png"),(cx,-170,cz),(cx,0,cz),size*1.3)
    for o in os_:
        for s,m in zip(o.material_slots,orig_mats[o.name]): s.material=m
for o in objs: o.hide_render=False
scene.render.resolution_x=1600; scene.render.resolution_y=800
# UV数据/报告
uvdata={}
for part,os_ in PARTS.items():
    polys=[]
    for o in os_:
        me=o.data; uv=me.uv_layers.active
        for p in me.polygons: polys.append([[uv.data[li].uv.x,uv.data[li].uv.y] for li in p.loop_indices])
    uvdata[part]=polys
with open(os.path.join(ROOT,"06-拓扑UV","uv-data.json"),"w") as f: json.dump(uvdata,f)
with open(os.path.join(ROOT,"08-施工文档","measure-report.json"),"w") as f: json.dump(report,f,ensure_ascii=False,indent=1)
# 导出
scene.frame_set(1)
for o in objs: o.select_set(True)
arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"09-模型文件","yujin-cold-weapon-v38.blend"))
def export_glb(path,decimate=None):
    if decimate:
        for o in objs: o.modifiers.new("lod",'DECIMATE').ratio=decimate
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,
        export_animations=True,export_apply=True,export_yup=True)
    if decimate:
        for o in objs:
            if "lod" in o.modifiers: o.modifiers.remove(o.modifiers["lod"])
export_glb(os.path.join(ROOT,"09-模型文件","yujin-cold-weapon-v38-LOD0.glb"))
export_glb(os.path.join(ROOT,"09-模型文件","yujin-cold-weapon-v38-LOD1.glb"),0.5)
export_glb(os.path.join(ROOT,"09-模型文件","yujin-cold-weapon-v38-LOD2.glb"),0.22)
bpy.ops.wm.obj_export(filepath=os.path.join(ROOT,"09-模型文件","yujin-cold-weapon-v38-staff.obj"),export_selected_objects=True,apply_modifiers=True)
for f in sorted(os.listdir(FINAL)):
    if f.endswith(".webp"): shutil.copy(os.path.join(FINAL,f),os.path.join(ROOT,"01-形态效果图","定版原图",f))
print("DONE total_tris",report["total_tris"],"bbox",report["bbox"])
