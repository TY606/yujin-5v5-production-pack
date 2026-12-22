# A-15 材质：按效果图/生产卡配色 主#4A161E暗红 辅#2E0E14 点缀荧光黄绿#A6FF3E
# 材质映射：肌肉/菌毯48-焦黑烧蚀面(占位口径,专属生物质烘焙待做) 荧光脉络08-能量发光面改黄绿
# 背鳍/利爪骨质45-皮革面(占位口径)；贴图源2048如实标注。无武器(爪击/飞扑)
import bpy, os, shutil
import numpy as np

OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/A15-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'A-15-绑骨成品.blend'))
mesh = bpy.data.objects['A-15_Runner']
mesh.data.materials.clear()
for _m in list(bpy.data.materials):
    if _m.name.startswith('A15_'):
        bpy.data.materials.remove(_m)

n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x)

# 0肌肉主 1肌肉暗/菌毯 2骨质(爪/牙/骨刺) 3荧光脉络 4眼 5头面苍白红
reg = np.zeros(n, dtype=np.int32)
# 菌毯暗区：背部/躯干后层/腋下胯部
reg[(y > 0.06) & (z > 0.80) & (z < 1.50) & (ax < 0.24)] = 1
reg[(z > 0.78) & (z < 1.02) & (ax < 0.17)] = 1
reg[(ax > 0.16) & (ax < 0.27) & (z > 1.05) & (z < 1.42)] = 1  # 上臂内侧暗
# 背鳍膜暗红(靠后高)，骨刺尖端骨质(更靠后/更高外侧)
reg[(y > 0.16) & (z > 0.85)] = 1
reg[(y > 0.27) & (z > 0.95)] = 2
reg[(ax > 0.27) & (z > 1.34) & (y > 0.02)] = 2   # 肩背骨刺
reg[(ax > 0.30) & (z < 0.56)] = 2                  # 巨爪下段
reg[(ax > 0.34) & (z < 0.68)] = 2                  # 爪指
reg[(z < 0.07) & (y < -0.10)] = 2                  # 足爪趾尖
reg[(z > 1.50) & (z < 1.64) & (ax < 0.075) & (y < -0.15)] = 2  # 獠牙口腔前凸
# 头面苍白红
reg[(z > 1.56) & (ax < 0.13) & (y < 0.04)] = 5
reg[(z > 1.50) & (z <= 1.56) & (ax < 0.10) & (y < -0.08)] = 5
# 眼：双眼小点(黄)
reg[(z > 1.600) & (z < 1.620) & (ax > 0.038) & (ax < 0.055) & (y < -0.175)] = 4

# 荧光脉络：正面/外侧血管状折线网络（xz平面距离，限前层与四肢外侧）
rng = np.random.default_rng(15)
segs = []
def vein(x0, z0, length, drift):
    px, pz = x0, z0
    steps = int(length / 0.07)
    for i in range(steps):
        nx = px + drift + rng.normal(0, 0.018)
        nz = pz - 0.07
        segs.append((px, pz, nx, nz))
        if rng.random() < 0.22:  # 分支
            bx, bz = nx, nz
            bd = drift + rng.choice([-1, 1]) * rng.uniform(0.02, 0.05)
            for j in range(rng.integers(2, 5)):
                bnx, bnz = bx + bd + rng.normal(0, 0.012), bz - 0.06
                segs.append((bx, bz, bnx, bnz)); bx, bz = bnx, bnz
        px, pz = nx, nz
# 躯干正面脉络（胸口汇聚向下）
for sx in (-1, 1):
    vein(sx * 0.02, 1.44, 0.62, sx * 0.012)
    vein(sx * 0.10, 1.42, 0.55, sx * 0.008)
    vein(sx * 0.16, 1.36, 0.42, -sx * 0.010)
    vein(sx * 0.05, 1.20, 0.38, sx * 0.015)
    # 手臂外侧
    vein(sx * 0.24, 1.40, 0.75, sx * 0.020)
    vein(sx * 0.30, 1.15, 0.55, sx * 0.018)
    # 大腿/小腿正面
    vein(sx * 0.11, 0.92, 0.55, sx * 0.006)
    vein(sx * 0.15, 0.55, 0.42, sx * 0.004)
    vein(sx * 0.07, 0.85, 0.45, -sx * 0.005)
    # 颈/面侧
    vein(sx * 0.06, 1.56, 0.20, sx * 0.010)
S = np.array(segs)  # x1 z1 x2 z2
print('VEIN segs', len(S), flush=True)
nn = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('normal', nn)
nn = nn.reshape(-1, 3).astype(np.float64)
front_facing = (nn[:, 1] < -0.30) | ((np.abs(nn[:, 0]) > 0.65) & (ax > 0.20))
cand = np.where(front_facing & (y < 0.02) & (z > 0.10) & (z < 1.62) & (reg != 2) & (reg != 4))[0]
mind = np.full(len(cand), 9.9)
cx, cz = x[cand], z[cand]
for i in range(0, len(cand), 60000):
    px = cx[i:i+60000][:, None]; pz = cz[i:i+60000][:, None]
    vx = S[None, :, 2] - S[None, :, 0]; vz = S[None, :, 3] - S[None, :, 1]
    t = np.clip(((px - S[None, :, 0]) * vx + (pz - S[None, :, 1]) * vz) /
                np.maximum(vx * vx + vz * vz, 1e-9), 0, 1)
    dx = px - (S[None, :, 0] + t * vx); dz = pz - (S[None, :, 1] + t * vz)
    mind[i:i+60000] = np.sqrt((dx * dx + dz * dz).min(1))
vein_mask = np.zeros(n, dtype=bool)
vein_mask[cand[mind < 0.0028]] = True
reg[vein_mask] = 3
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(6)}, flush=True)

# 顶点色：贴图相乘压暗，tint提亮；48图均值0.165灰，45图(0.258,0.14,0.083)，08图(0.293,0.191,0.148)
cell = np.floor(w / 0.045).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
patch = 0.78 + 0.30 * (h > 0.42) + 0.14 * (h > 0.78)   # 菌毯斑块
fine = 0.90 + 0.20 * rng.random(n)
tints = {
 0: (1.00, 0.09, 0.08),   # 肌肉暗红(乘48后≈0.165,0.056,0.059)
 1: (0.70, 0.06, 0.10),   # 菌毯深暗红紫
 2: (0.72, 0.52, 0.40),   # 骨质/利爪(乘45后棕骨色)
 3: (0.55, 1.00, 0.18),   # 荧光黄绿
 4: (0.90, 0.52, 0.08),   # 眼黄
 5: (1.00, 0.22, 0.18),   # 头面苍白红
}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (patch[m] if k in (0, 1) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
col = np.clip(col, 0, 1)
if mesh.data.color_attributes:
    mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done', flush=True)

def pbr_mat(name, folder, metallic, roughness, emission=None, emission_strength=1.0, tex_scale=2.5, rough_tex=True, normal_strength=0.7):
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
        if rough_tex:
            r = tex('R', False); nt.links.new(r.outputs['Color'], bsdf.inputs['Roughness'])
        nm = tex('N', False)
        nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = normal_strength
        nt.links.new(nm.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color'])
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

mats = [
 pbr_mat('A15_Muscle_48', '48-焦黑烧蚀面', 0.05, 0.52, rough_tex=False, normal_strength=0.45),
 pbr_mat('A15_Mycelium_48', '48-焦黑烧蚀面', 0.04, 0.58, rough_tex=False, normal_strength=0.45),
 pbr_mat('A15_BoneClaw_45', '45-皮革面', 0.05, 0.55),
 pbr_mat('A15_Vein_08', '08-能量发光面', 0.0, 0.30,
         emission=(0.42, 0.90, 0.03), emission_strength=0.75),
 pbr_mat('A15_Eye_08', '08-能量发光面', 0.0, 0.25,
         emission=(0.95, 0.55, 0.08), emission_strength=0.7),
 pbr_mat('A15_Head_48', '48-焦黑烧蚀面', 0.05, 0.50, rough_tex=False, normal_strength=0.45),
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
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(6)}, flush=True)

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('48-焦黑烧蚀面', '08-能量发光面', '45-皮革面'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied', flush=True)

blend_path = os.path.join(OUT, 'A-15-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('GLB export via export_a15.py', flush=True)
print('FINALIZE_DONE', flush=True)
