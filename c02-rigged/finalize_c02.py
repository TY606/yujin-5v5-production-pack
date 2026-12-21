# C-02 材质+配枪：复用 finalize_h02.py/adjust_h02.py 方法
# 配色按生产卡：主色 #2E3530 深灰绿、辅 #3E4A42、点缀橙 #FF7A1A、单眼镜冷蓝 HUD
# 白膜本体无长枪（效果图磁轨狙击枪单体网格未生成）：暂绑 C-01 M13 验证握持，如实标注
import bpy, os, shutil
import numpy as np
from mathutils import Matrix

OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C02-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
M13 = os.path.expanduser('~/workspace/proactivity/yujin-characters/C01-4K重做/modules/M13/mesh-assembly.glb')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-02-绑骨成品.blend'))
mesh = bpy.data.objects['C-02_Sniper']
arm = bpy.data.objects['C-02_Armature_53']

n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x)

# 0轻甲/头盔/背心 1织物制服 2拟态披肩 3皮肤 4深色件(手套/天线/腰带) 5战靴 6单眼镜 7弹药包组
reg = np.ones(n, dtype=np.int32)
reg[(z > 1.04) & (z < 1.54) & (ax < 0.22) & (y < 0.06)] = 0          # 背心/胸甲
reg[z > 1.64] = 0                                                     # 头盔(天线后面覆盖)
reg[(z > 0.42) & (z < 0.64) & (y < -0.05) & (ax > 0.03) & (ax < 0.23)] = 0  # 护膝
reg[(z > 1.36) & (z < 1.54) & (ax >= 0.17) & (ax < 0.32) & (y < 0.0)] = 0   # 肩甲前
reg[(z > 1.08) & (z < 1.48) & (ax >= 0.22) & (y < -0.02)] = 0         # 前臂护甲
reg[(ax > 0.20) & (z > 0.82) & (z < 1.56) & (y > -0.04)] = 2          # 拟态披肩双侧
reg[(y > 0.14) & (z > 0.90) & (z < 1.56)] = 2                         # 背部披风
reg[z < 0.23] = 5                                                     # 战靴
reg[(z > 0.93) & (z < 1.05) & (ax >= 0.14)] = 7                       # 腰挂包
reg[(z > 1.06) & (z < 1.32) & (y < -0.15) & (ax < 0.21)] = 7          # 胸前弹药包组(突出前层)
reg[(z > 0.62) & (z < 0.98) & (ax > 0.21) & (y < 0.02)] = 7           # 腿挂枪套/包
reg[(z > 0.66) & (z < 0.94) & (ax > 0.24) & (y < 0.03)] = 4           # 战术手套(黑)
reg[(z > 0.95) & (z < 1.04) & (ax < 0.20) & (y < -0.08)] = 4          # 工具腰带
# 皮肤：面部前层（头盔下沿以下、单眼镜覆盖前）
reg[(z > 1.52) & (z < 1.70) & (y < -0.09) & (ax < 0.085)] = 3
reg[(z > 1.46) & (z < 1.56) & (y < -0.05) & (ax < 0.06)] = 3           # 脖颈前
# 单眼瞄准镜：角色右眼(x<0)前凸装置
reg[(z > 1.56) & (z < 1.74) & (x < -0.015) & (x > -0.17) & (y < -0.13)] = 6
# 天线/电台：左肩后细长件
reg[(x > 0.17) & (x < 0.30) & (y > 0.04) & (z > 1.28)] = 4
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(8)})

rng = np.random.default_rng(7)
cell = np.floor(w / 0.055).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
camo = 0.78 + 0.34 * (h > 0.45) + 0.18 * (h > 0.8)
fine = 0.94 + 0.12 * rng.random(n)
wear = 0.9 + 0.25 * np.clip(0.35 - z, 0, 0.35)
# 贴图相乘会压暗，顶点色按 adjust_h02 经验提亮，色相走深灰绿
tints = {
 0: (0.54, 0.62, 0.55),   # 轻甲深灰绿
 1: (0.44, 0.52, 0.45),   # 制服织物
 2: (0.64, 0.62, 0.50),   # 拟态披肩枯草灰绿
 3: (1.00, 0.78, 0.64),   # 皮肤
 4: (0.17, 0.18, 0.17),   # 手套/天线/腰带深色
 5: (0.74, 0.62, 0.50),   # 战靴棕灰
 6: (0.13, 0.16, 0.19),   # 单眼镜深色玻璃
 7: (0.68, 0.64, 0.54),   # 弹药包灰褐
}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (camo[m] if k in (0, 1, 2, 7) else 1.0) * (wear[m] if k in (1, 5) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
# 橙色点缀：腰带右侧小包标记带（效果图腰侧橙件）
acc = (z > 0.965) & (z < 1.005) & (x > 0.11) & (x < 0.17) & (y < -0.10)
col[acc, 0], col[acc, 1], col[acc, 2] = 1.0, 0.42, 0.07
col = np.clip(col, 0, 1)
if mesh.data.color_attributes:
    mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done, orange accent verts', int(acc.sum()))

def pbr_mat(name, folder, metallic, roughness, emission=None, emission_strength=1.2, tex_scale=2.0):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'
    if folder:
        base = os.path.join(TEX, folder)
        def tex(suffix, srgb=True):
            p = os.path.join(base, f'{folder}_{suffix}.png')
            img = bpy.data.images.load(p)
            img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
            node = nt.nodes.new('ShaderNodeTexImage'); node.image = img
            tc = nt.nodes.new('ShaderNodeTexCoord')
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (tex_scale,) * 3
            nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
            nt.links.new(mp.outputs['Vector'], node.inputs['Vector'])
            return node
        d = tex('D', True)
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
        nt.links.new(vc.outputs['Color'], mix.inputs[1])
        nt.links.new(d.outputs['Color'], mix.inputs[2])
        nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
        r = tex('R', False); nt.links.new(r.outputs['Color'], bsdf.inputs['Roughness'])
        nm = tex('N', False)
        nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 0.7
        nt.links.new(nm.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color'])
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

mats = [
 pbr_mat('C02_Armor_59', '59-装甲迷彩涂装', 0.65, 0.48),
 pbr_mat('C02_Fabric_52', '52-迷彩织物', 0.0, 0.92),
 pbr_mat('C02_Ghillie_52', '52-迷彩织物', 0.0, 0.95),
 pbr_mat('C02_Skin', None, 0.0, 0.55),
 pbr_mat('C02_DarkGear_16', '16-碳纤维', 0.25, 0.60),
 pbr_mat('C02_Boots_45', '45-皮革面', 0.0, 0.80),
 pbr_mat('C02_Scope_27', '27-深色染色玻璃', 0.10, 0.08,
         emission=(0.15, 0.55, 1.0), emission_strength=0.6),
 pbr_mat('C02_Pouches_52', '52-迷彩织物', 0.0, 0.90),
]
mesh.data.materials.clear()
for m in mats:
    mesh.data.materials.append(m)
np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32)
mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
face_reg = reg[lv[ls]]
mesh.data.polygons.foreach_set('material_index', face_reg.astype(np.int32))
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(8)})

# ---- M13 暂绑右手（磁轨狙击枪单体未生成，占位验证握持）----
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=M13)
gun = [o for o in bpy.data.objects if o not in before and o.type == 'MESH'][0]
gun.name = 'M13_Rifle_placeholder'
gn = len(gun.data.vertices)
gco = np.empty(gn * 3, dtype=np.float32); gun.data.vertices.foreach_get('co', gco)
g = gco.reshape(-1, 3).astype(np.float64)
GM = np.array(gun.matrix_world); g = g @ GM[:3, :3].T + GM[:3, 3]
print('GUN raw bbox', g.min(0), g.max(0))
gs = 0.95 / (g[:, 0].max() - g[:, 0].min())   # 拉长至 0.95m 接近狙击枪长
g = g * gs
grip_local = np.array([-0.20 * gs / (0.85 / 1.003), 0.0, -0.10])  # 沿用 H02 握把近似(已缩放系)
grip_local = np.array([-0.225, 0.0, -0.11])
def rotY90(p):
    return np.stack([p[:, 2], p[:, 1], -p[:, 0]], axis=1)
g2 = rotY90(g)
grip_world_target = np.array([-0.315, -0.07, 0.86])  # 右手掌心
g2 = g2 - rotY90(grip_local[None, :])[0] + grip_world_target
# 镜像翻转使瞄具/弹匣朝外（adjust_h02 经验），随后翻法线
g2[:, 0] = 2 * grip_world_target[0] - g2[:, 0]
g2[:, 1] = 2 * grip_world_target[1] - g2[:, 1]
gun.matrix_world = Matrix.Identity(4)
gun.data.vertices.foreach_set('co', g2.astype(np.float32).ravel())
gun.data.update()
bpy.ops.object.select_all(action='DESELECT'); gun.select_set(True)
bpy.context.view_layer.objects.active = gun
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
print('GUN placed bbox', g2.min(0), g2.max(0), 'verts', gn)
for mat in gun.data.materials:
    if mat and mat.use_nodes:
        bsdf = [nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'][0]
        bsdf.inputs['Metallic'].default_value = 0.85
        bsdf.inputs['Roughness'].default_value = 0.38
        nt = mat.node_tree
        for suffix in ('N', 'R'):
            p = os.path.join(TEX, '61-钛合金', f'61-钛合金_{suffix}.png')
            img = bpy.data.images.load(p); img.colorspace_settings.name = 'Non-Color'
            node = nt.nodes.new('ShaderNodeTexImage'); node.image = img
            if suffix == 'N':
                nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 0.5
                nt.links.new(node.outputs['Color'], nmap.inputs['Color'])
                nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
            else:
                nt.links.new(node.outputs['Color'], bsdf.inputs['Roughness'])
grp = gun.vertex_groups.new(name='hand_r')
grp.add(list(range(gn)), 1.0, 'REPLACE')
mod = gun.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
gun.parent = arm
print('GUN bound hand_r')

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('59-装甲迷彩涂装', '52-迷彩织物', '45-皮革面', '16-碳纤维', '27-深色染色玻璃', '61-钛合金'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied')

blend_path = os.path.join(OUT, 'C-02-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path))
glb_path = os.path.join(OUT, 'C-02-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=False,
                          export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('EXPORTED', glb_path, os.path.getsize(glb_path))
print('FINALIZE_DONE')
