# A-09 材质：按生产卡§4/§11.3 主色#5E5248 辅#463E36 点缀#D8C8A0 头灯暖白
# 44织物/53污渍锈痕/06锈蚀金属/18波纹钢/20冷白灯带/28黑塑料/52迷彩改灰褐/45皮革（2048源如实标注）
import bpy, os, shutil
import numpy as np
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/A09-绑骨成品')
TEX=os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'A-09-绑骨成品.blend'))
mesh=bpy.data.objects['A-09_Scavenger']; arm=bpy.data.objects['A-09_Armature_53']
n=len(mesh.data.vertices); co=np.empty(n*3,dtype=np.float32); mesh.data.vertices.foreach_get('co',co)
w=co.reshape(-1,3).astype(np.float64); x,y,z=w[:,0],w[:,1],w[:,2]; ax=np.abs(x)
# 0拼凑外套44 1长裤内衬53 2背包卷毯52 3皮肤 4深色件手套腰带28 5战靴45
# 6头灯20 7面罩兜帽44橄榄灰 8锈金属片/罐体/融体枪06 9挂包绑带45
reg=np.ones(n,dtype=np.int32)
reg[(z>0.92)&(z<1.52)&(ax<0.24)&(y<0.04)]=0                 # 外套躯干
reg[(z>0.78)&(z<1.50)&(ax>=0.18)&(ax<0.34)&(y<0.0)]=0       # 袖子
reg[(y>0.06)&(z>0.72)]=2                                     # 背包后层
reg[(z>1.52)&(y>-0.04)]=2                                    # 卷毯
reg[(ax>0.30)&(z>0.85)&(z<1.58)]=2                           # 侧挂包/线缆外缘
reg[z<0.24]=5                                                # 战靴
reg[(z>0.24)&(z<0.42)]=1                                     # 绑腿裤脚
reg[(z>0.86)&(z<0.98)&(ax>=0.15)]=9                          # 腰挂包
reg[(z>0.88)&(z<0.97)&(ax<0.20)&(y<-0.12)]=4                 # 工具腰带
reg[(z>0.62)&(z<0.86)&(ax>0.23)&(y<-0.05)]=4                 # 手套
reg[(z>1.44)&(z<1.62)&(y<-0.13)&(ax<0.15)]=7                 # 布面罩
reg[(z>1.38)&(z<1.52)&(ax<0.20)&(y<-0.06)]=7                 # 兜帽领口
# 皮肤：眼周面部前层+手指
reg[(z>1.56)&(z<1.70)&(y<-0.20)&(ax<0.11)]=3
reg[(z>0.60)&(z<0.76)&(ax>0.22)&(y<-0.16)]=3
reg[(z>0.62)&(z<0.86)&(ax>0.26)&(y<-0.08)]=4                 # 手套背盖回
# 头灯：额前小装置
reg[(z>1.63)&(z<1.73)&(ax<0.075)&(y<-0.24)]=6
# 锈金属：右肩侧罐体、融体枪、胸前金属片
reg[(x<-0.24)&(z>1.02)&(z<1.42)&(y>-0.16)]=8
reg[(x<-0.19)&(z>0.18)&(z<0.86)&(y<-0.04)]=8
reg[(z>1.10)&(z<1.38)&(ax<0.20)&(y<-0.26)]=8
# 背包肩带
reg[(z>1.05)&(z<1.48)&(ax>0.10)&(ax<0.20)&(y<-0.24)]=9
print('REGIONS',{int(k):int((reg==k).sum()) for k in range(10)},flush=True)
rng=np.random.default_rng(9)
cell=np.floor(w/0.05).astype(np.int64)
h=((cell[:,0]*73856093)^(cell[:,1]*19349663)^(cell[:,2]*83492791))&0xffff; h=h/65535.0
patch=0.72+0.42*(h>0.42)+0.22*(h>0.78)   # 拼布补丁色块
fine=0.92+0.16*rng.random(n)
wear=0.88+0.28*np.clip(0.40-z,0,0.40)
# 顶点色为贴图乘数（贴图本身偏暗，乘数提亮；色相按设计图灰褐/蓝灰/橄榄）
tints={
 0:(0.78,0.80,0.76),  # 外套蓝灰拼凑
 1:(0.92,0.82,0.68),  # 长裤灰褐
 2:(0.95,0.90,0.74),  # 背包卷毯橄榄褐
 3:(1.00,0.76,0.60),  # 皮肤
 4:(0.42,0.40,0.37),  # 手套腰带深色
 5:(0.95,0.78,0.62),  # 战靴棕
 6:(1.00,0.94,0.80),  # 头灯暖白
 7:(0.72,0.74,0.64),  # 面罩橄榄灰
 8:(0.85,0.78,0.70),  # 锈金属
 9:(0.88,0.76,0.60),  # 挂包绑带
}
col=np.ones((n,4),dtype=np.float32)
for k,t in tints.items():
    m=reg==k
    f=fine[m]*(patch[m] if k in (0,1,2,7,9) else 1.0)*(wear[m] if k in (1,5) else 1.0)
    col[m,0]=t[0]*f; col[m,1]=t[1]*f; col[m,2]=t[2]*f
# 橙色小工具点缀（设计图右胸橙件）
acc=(z>1.18)&(z<1.30)&(x>-0.20)&(x<-0.13)&(y<-0.24)
col[acc,0],col[acc,1],col[acc,2]=1.0,0.45,0.10
col=np.clip(col,0,1)
if mesh.data.color_attributes: mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca=mesh.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
ca.data.foreach_set('color',col.ravel()); mesh.data.color_attributes.active_color=ca
print('VERTEX COLORS done orange',int(acc.sum()),flush=True)
def pbr_mat(name,folder,metallic,roughness,emission=None,estr=1.0,tex_scale=2.0):
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    nt=mat.node_tree; bsdf=nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value=metallic; bsdf.inputs['Roughness'].default_value=roughness
    vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Color'
    if folder:
        base=os.path.join(TEX,folder)
        def tex(suffix,srgb=True):
            p=os.path.join(base,f'{folder}_{suffix}.png'); img=bpy.data.images.load(p)
            img.colorspace_settings.name='sRGB' if srgb else 'Non-Color'
            node=nt.nodes.new('ShaderNodeTexImage'); node.image=img
            tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value=(tex_scale,)*3
            nt.links.new(tc.outputs['UV'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],node.inputs['Vector'])
            return node
        d=tex('D',True); mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1
        nt.links.new(vc.outputs['Color'],mix.inputs[1]); nt.links.new(d.outputs['Color'],mix.inputs[2])
        nt.links.new(mix.outputs['Color'],bsdf.inputs['Base Color'])
        r=tex('R',False); nt.links.new(r.outputs['Color'],bsdf.inputs['Roughness'])
        nm=tex('N',False); nmap=nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value=0.7
        nt.links.new(nm.outputs['Color'],nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'],bsdf.inputs['Normal'])
    else:
        nt.links.new(vc.outputs['Color'],bsdf.inputs['Base Color'])
    if emission:
        bsdf.inputs['Emission Color'].default_value=(*emission,1); bsdf.inputs['Emission Strength'].default_value=estr
    return mat
mats=[
 pbr_mat('A09_Coat_44','44-织物座椅面',0.0,0.92),
 pbr_mat('A09_Pants_53','53-污渍锈痕叠加面',0.0,0.92),
 pbr_mat('A09_Backpack_52','52-迷彩织物',0.0,0.92),
 pbr_mat('A09_Skin',None,0.0,0.55),
 pbr_mat('A09_DarkGear_28','28-黑色塑料',0.0,0.70),
 pbr_mat('A09_Boots_45','45-皮革面',0.0,0.80),
 pbr_mat('A09_Headlamp_20','20-冷白灯带面',0.0,0.30,emission=(1.0,0.88,0.66),estr=1.6),
 pbr_mat('A09_Mask_44','44-织物座椅面',0.0,0.95),
 pbr_mat('A09_RustMetal_06','06-锈蚀战损金属',0.35,0.78),
 pbr_mat('A09_Pouches_45','45-皮革面',0.0,0.88),
]
mesh.data.materials.clear()
for m in mats: mesh.data.materials.append(m)
np_=len(mesh.data.polygons); lv=np.empty(len(mesh.data.loops),dtype=np.int32)
mesh.data.loops.foreach_get('vertex_index',lv)
ls=np.empty(np_,dtype=np.int32); mesh.data.polygons.foreach_get('loop_start',ls)
face_reg=reg[lv[ls]]; mesh.data.polygons.foreach_set('material_index',face_reg.astype(np.int32))
print('FACE MATS',{int(k):int((face_reg==k).sum()) for k in range(10)},flush=True)
tex_out=os.path.join(OUT,'材质贴图_PBR')
for folder in ('44-织物座椅面','53-污渍锈痕叠加面','52-迷彩织物','28-黑色塑料','45-皮革面','20-冷白灯带面','06-锈蚀战损金属','18-集装箱波纹钢'):
    dst=os.path.join(tex_out,folder); os.makedirs(dst,exist_ok=True)
    for f in os.listdir(os.path.join(TEX,folder)): shutil.copy2(os.path.join(TEX,folder,f),os.path.join(dst,f))
print('TEXTURES copied',flush=True)
blend_path=os.path.join(OUT,'A-09-绑骨成品.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED',blend_path,os.path.getsize(blend_path),flush=True)
glb_path=os.path.join(OUT,'A-09-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb_path,export_format='GLB',export_apply=False,export_def_bones=False,export_skins=True,export_vertex_color='ACTIVE')
print('EXPORTED',glb_path,os.path.getsize(glb_path),flush=True)
print('FINALIZE_DONE',flush=True)
