# C-07 材质：按效果图/生产卡 深黑#1C1F24+辅#2E333B+橙光#FF7A1A；图面为风化灰褐迷彩织物+深色板载背心
# 区域顶点色 x PBR贴图(2048源)；映射:甲板/盔59/织物52/警示罐07/橙光10/面罩27玻璃/枪09/靴45/护膝28/背包44
import bpy, os, shutil
import numpy as np

OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C07-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-07-绑骨成品.blend'))
mesh = bpy.data.objects['C-07_Breacher']

n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
ZS = 1.79 / 1.74
x, y, z = w[:, 0] / ZS, w[:, 1] / ZS, w[:, 2] / ZS; ax = np.abs(x)

# regions: 0 armor59 1 fabric52 2 helmet59 3 gun09 4 visor27 5 hazard07 6 boots45
#          7 kneepad28 8 orangeglow10 9 glove 10 skin 11 pack44 12 pouch52dark
reg = np.ones(n, dtype=np.int32)
reg[(z > 0.98) & (z < 1.44) & (ax < 0.26) & (np.abs(y) > 0.04)] = 0          # plate carrier front/back
reg[(z > 0.84) & (z < 1.00) & (ax < 0.27)] = 12                              # belt + pouches
reg[(y > 0.15) & (z > 0.82) & (z < 1.64)] = 11                              # core pack / backpack behind
reg[z > 1.46] = 2                                                           # helmet shell
reg[(z > 0.42) & (z < 0.62) & (y < -0.055) & (ax > 0.05) & (ax < 0.27)] = 7  # knee pads
reg[(ax > 0.20) & (z > 1.28) & (z < 1.48)] = 0                               # shoulder pads
reg[z < 0.17] = 6                                                           # boots
reg[(x < -0.26) & (z < 1.08)] = 3                                           # carbine fused right
reg[(x < -0.20) & (x > -0.30) & (z > 0.50) & (z < 0.90) & (y < -0.02)] = 3   # thigh holster pistol
reg[(x > 0.285) & (z > 1.00) & (z < 1.20)] = 3                              # left forearm defuse tools (metal)
reg[(z > 0.46) & (z < 1.00) & (ax > 0.235) & (ax < 0.46)] = 9
reg[(x > 0.175) & (x < 0.34) & (z > 0.54) & (z < 1.00) & (y < -0.04)] = 9  # left glove (x~0.24, inside arm threshold)               # gloves
reg[(x < -0.26) & (z < 1.08)] = 3                                           # gun re-assert over glove
reg[(x > 0.285) & (z > 1.00) & (z < 1.20)] = 3
# hazard canister on left chest (viewer right): cylinder x .17-.30 z 1.04-1.36 front
reg[(x > 0.17) & (x < 0.31) & (z > 1.04) & (z < 1.17) & (y < -0.05)] = 5  # hazard stripes lower band only (per design)
reg[(x > 0.17) & (x < 0.31) & (z > 1.17) & (z < 1.37) & (y < -0.05)] = 0  # canister body dark
reg[(x > 0.17) & (x < 0.31) & (z > 1.30) & (z < 1.37) & (y < -0.05)] = 0     # canister cap dark
# neck skin sliver under helmet
reg[(z > 1.42) & (z < 1.52) & (ax < 0.08) & (y < 0.02)] = 10
# blue visor band
reg[(z > 1.50) & (z < 1.65) & (y < -0.07) & (ax < 0.13)] = 4
# orange accents: chest tag, belt buckle dot, gun light, pack core slit (back), visor lower edge dots
acc = (((x > 0.04) & (x < 0.065) & (z > 1.255) & (z < 1.285) & (y < -0.155)) |
       ((x > 0.115) & (x < 0.14) & (z > 0.925) & (z < 0.95) & (y < -0.135)) |
       ((ax < 0.028) & (z > 1.22) & (z < 1.32) & (y > 0.22)))
reg[acc] = 8
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(13)}, flush=True)

rng = np.random.default_rng(7)
cell = np.floor(w / 0.05).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
patch = 0.78 + 0.38 * (h > 0.5) + 0.18 * (h > 0.85)     # weathered patch variation
fine = 0.92 + 0.16 * rng.random(n)
wear = 0.84 + 0.32 * np.clip((0.45 - z), 0, 0.45)       # dustier low
# tint multipliers over texture D (means: 59=.34 52=(.40,.41,.36) 07=(.56,.33,.15) 10=(.15,.12,.09) 27=.11 09=.14 45=(.26,.14,.08) 28=.14 44=.28)
# target: armor #1C1F24 dark but weathered lift, fabric grey-brown ~(.30,.27,.22), glow #FF7A1A
tints = {
 0: (0.24, 0.23, 0.22),   # plate carrier / armor, weathered dark grey-brown
 1: (0.36, 0.33, 0.27),   # uniform camo fabric grey-brown
 2: (0.29, 0.27, 0.25),   # helmet shell
 3: (0.52, 0.52, 0.55),   # gun/tool metal
 4: (0.35, 0.90, 1.30),   # visor blue glass over 27 tex (clipped)
 5: (0.17, 0.15, 0.13),    # hazard stripes keep orange/black
 6: (0.50, 0.55, 0.58),   # boots brown
 7: (0.48, 0.46, 0.42),   # knee pads
 8: (0.85, 0.32, 0.05),    # orange glow (emission carries)
 9: (0.008, 0.008, 0.009),  # no-tex: linear albedo # gloves (no tex)
 10: (0.045, 0.020, 0.013),  # no-tex: linear albedo  # neck skin (no tex)
 11: (0.34, 0.32, 0.27),  # core pack fabric/armor
 12: (0.27, 0.25, 0.21),  # belt/pouches darker fabric
}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (patch[m] if k in (0, 1, 2, 11, 12) else 1.0) * (wear[m] if k in (1, 6, 11) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
col = np.clip(col, 0, 1)
while mesh.data.color_attributes:
    mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done', flush=True)

def pbr_mat(name, folder, metallic, roughness, emission=None, emission_strength=2.2, tex_scale=2.0):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = ca.name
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
 pbr_mat('C07_Armor_59', '59-装甲迷彩涂装', 0.65, 0.48),
 pbr_mat('C07_Fabric_52', '52-迷彩织物', 0.0, 0.92),
 pbr_mat('C07_Helmet_59', '59-装甲迷彩涂装', 0.50, 0.55),
 pbr_mat('C07_Gun_09', '09-深黑枪械金属', 0.60, 0.50),
 pbr_mat('C07_Visor_27', '27-深色染色玻璃', 0.90, 0.08),
 pbr_mat('C07_Hazard_07', '07-警示斜纹', 0.20, 0.55),
 pbr_mat('C07_Boots_45', '45-皮革面', 0.0, 0.80),
 pbr_mat('C07_KneePad_28', '28-黑色塑料', 0.10, 0.65),
 pbr_mat('C07_OrangeGlow_10', '10-余烬橙发光条面', 0.0, 0.35, emission=(1.0, 0.42, 0.08), emission_strength=1.6),
 pbr_mat('C07_Glove_Rubber', None, 0.0, 0.85),
 pbr_mat('C07_Skin', None, 0.0, 0.65),
 pbr_mat('C07_CorePack_44', '44-织物座椅面', 0.25, 0.80),
 pbr_mat('C07_Pouch_52', '52-迷彩织物', 0.0, 0.92),
]
for _m in (mats[9], mats[10]):
    _b = _m.node_tree.nodes['Principled BSDF']
    _b.inputs['Specular IOR Level'].default_value = 0.0
    _b.inputs['Roughness'].default_value = 0.98
mesh.data.materials.clear()
for m in mats:
    mesh.data.materials.append(m)
np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32)
mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
face_reg = reg[lv[ls]]
mesh.data.polygons.foreach_set('material_index', face_reg.astype(np.int32))
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(13)}, flush=True)

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('59-装甲迷彩涂装', '52-迷彩织物', '07-警示斜纹', '10-余烬橙发光条面', '27-深色染色玻璃',
               '09-深黑枪械金属', '45-皮革面', '28-黑色塑料', '44-织物座椅面'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied', flush=True)

blend_path = os.path.join(OUT, 'C-07-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('EXPORT_SKIPPED use export_c07.py', flush=True)
print('FINALIZE_DONE', flush=True)
