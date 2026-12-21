# C-06 材质：按效果图/生产卡 深灰黑#1E2226+辅#2C3438+冷蓝光#35C4FF（强度0.6弱光）
# 区域顶点色 x PBR贴图(2048源)；映射:轻甲背心59/消音织物52/兜帽面罩44/枪09/面罩网19/无人机扫描仪16碳纤维/屏37/蓝光57/靴45
import bpy, os, shutil
import numpy as np

OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C06-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-06-绑骨成品.blend'))
mesh = bpy.data.objects['C-06_Scout']

n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x)

# regions: 0 vest59 1 fabric52 2 hood44 3 gun09 4 goggle 5 maskgrille19 6 carbon16 7 boots45
#          8 kneepad28 9 blueglow57 10 glove 11 screen37 12 ghillie52
reg = np.ones(n, dtype=np.int32)
reg[(z > 1.00) & (z < 1.42) & (ax < 0.25) & (np.abs(y) > 0.05)] = 0          # light vest front/back
reg[(z > 0.86) & (z < 1.02) & (ax < 0.26)] = 0                               # belt zone darker plate
reg[z > 1.38] = 2                                                            # hood + mask shell
reg[(z > 1.28) & (z < 1.46) & ((y > 0.04) | (ax > 0.14))] = 2                # hood drape
reg[(y > 0.15) & (z > 0.68) & (z < 1.48)] = 12                               # mimic cape behind
reg[(ax > 0.265) & (z > 0.92) & (z < 1.46)] = 12                             # ghillie fringe shoulders/arms outer
reg[(ax > 0.24) & (z > 0.55) & (z < 0.92) & (y > 0.02)] = 12                 # fringe thighs/shins outer-back
reg[(z > 0.42) & (z < 0.62) & (y < -0.055) & (ax > 0.05) & (ax < 0.26)] = 8  # knee pads
reg[z < 0.17] = 7                                                            # boots
reg[(x < -0.265) & (z < 0.98)] = 3                                           # suppressed SMG fused
reg[(x < -0.225) & (z > 0.84) & (z < 1.10)] = 3                              # holster pistol
reg[(x > 0.17) & (z > 1.40)] = 6                                             # drone on left shoulder
reg[(x > 0.27) & (z > 0.86) & (z < 1.14)] = 6                                # scanner housing left forearm
reg[(x > 0.325) & (z > 0.90) & (z < 1.10)] = 11                              # scanner screen outer face
reg[(z > 0.60) & (z < 0.90) & (ax > 0.235) & (ax < 0.36)] = 10               # gloves
reg[(x < -0.265) & (z < 0.98)] = 3                                           # gun re-assert over glove
reg[(x > 0.27) & (z > 0.86) & (z < 1.14)] = 6                                # scanner re-assert
reg[(x > 0.325) & (z > 0.90) & (z < 1.10)] = 11
reg[(z > 1.40) & (z < 1.54) & (y < -0.085) & (ax < 0.11)] = 5                # half-mask grille
reg[(z > 1.52) & (z < 1.62) & (y < -0.09) & (ax < 0.12)] = 4                 # goggles
# cold-blue weak-light accents: goggle corners / chest dot / drone light / scanner edge / belt dot
acc = (((ax > 0.085) & (ax < 0.115) & (z > 1.52) & (z < 1.56) & (y < -0.09)) |
       ((x > 0.02) & (x < 0.06) & (z > 1.28) & (z < 1.32) & (y < -0.13)) |
       ((x > 0.24) & (x < 0.29) & (z > 1.44) & (z < 1.48) & (y < -0.02)) |
       ((x > 0.32) & (z > 0.94) & (z < 1.06) & (y < -0.10)) |
       ((x > 0.08) & (x < 0.12) & (z > 0.92) & (z < 0.96) & (y < -0.12)))
reg[acc] = 9
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(13)}, flush=True)

rng = np.random.default_rng(6)
cell = np.floor(w / 0.05).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
patch = 0.80 + 0.34 * (h > 0.5) + 0.16 * (h > 0.85)     # worn/dusty patch variation
fine = 0.92 + 0.16 * rng.random(n)
wear = 0.86 + 0.30 * np.clip((0.45 - z), 0, 0.45)       # dustier low (boots/shins)
# tint multipliers over texture D (means: 59=.34 52=(.40,.41,.36) 44=.28 09=.14 19=.245 16=.165 45=(.26,.14,.08) 57=(.12,.14,.19) 37=(.04,.11,.23) 28=.136)
# target albedo approx: main #1E2226=(.12,.13,.15) aux #2C3438=(.17,.20,.22) glow #35C4FF=(.21,.77,1)
tints = {
 0: (0.42, 0.46, 0.52),   # vest deep grey-black, cool
 1: (0.34, 0.35, 0.40),   # silent fabric clothing
 2: (0.42, 0.45, 0.50),   # hood/mask fabric
 3: (0.80, 0.82, 0.88),   # gun metal
 4: (0.04, 0.05, 0.07),   # goggle glass (no tex)
 5: (0.36, 0.38, 0.42),   # mask grille
 6: (0.55, 0.58, 0.64),   # carbon drone/scanner housing
 7: (0.60, 0.72, 0.85),   # boots dark brown-black
 8: (0.85, 0.88, 0.95),   # knee pads black plastic
 9: (0.30, 1.0, 1.0),     # cold blue glow (clipped, emission carries)
 10: (0.06, 0.065, 0.07), # gloves (no tex)
 11: (1.2, 1.2, 1.2),     # screen (tex already blue-dark, slight lift)
 12: (0.30, 0.31, 0.34),  # ghillie fringe / cape, slightly browner-dark
}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (patch[m] if k in (0, 1, 2, 12) else 1.0) * (wear[m] if k in (1, 7, 12) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
col = np.clip(col, 0, 1)
if mesh.data.color_attributes:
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
 pbr_mat('C06_Vest_59', '59-装甲迷彩涂装', 0.25, 0.80),
 pbr_mat('C06_Fabric_52', '52-迷彩织物', 0.0, 0.92),
 pbr_mat('C06_Hood_44', '44-织物座椅面', 0.0, 0.92),
 pbr_mat('C06_Gun_09', '09-深黑枪械金属', 0.85, 0.38),
 pbr_mat('C06_Goggle_Glass', None, 0.9, 0.12),
 pbr_mat('C06_MaskGrille_19', '19-金属网面', 0.40, 0.70),
 pbr_mat('C06_Carbon_16', '16-碳纤维', 0.55, 0.42),
 pbr_mat('C06_Boots_45', '45-皮革面', 0.0, 0.80),
 pbr_mat('C06_KneePad_28', '28-黑色塑料', 0.10, 0.65),
 pbr_mat('C06_BlueGlow_57', '57-蓝发光条面', 0.0, 0.35, emission=(0.08, 0.55, 1.0), emission_strength=1.4),
 pbr_mat('C06_Glove_Rubber', None, 0.0, 0.85),
 pbr_mat('C06_Screen_37', '37-屏幕显示面', 0.0, 0.22, emission=(0.05, 0.35, 0.80), emission_strength=0.9),
 pbr_mat('C06_Ghillie_52', '52-迷彩织物', 0.0, 0.95),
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
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(13)}, flush=True)

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('59-装甲迷彩涂装', '52-迷彩织物', '44-织物座椅面', '09-深黑枪械金属', '19-金属网面',
               '16-碳纤维', '45-皮革面', '28-黑色塑料', '57-蓝发光条面', '37-屏幕显示面'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied', flush=True)

blend_path = os.path.join(OUT, 'C-06-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
glb_path = os.path.join(OUT, 'C-06-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=False,
                          export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('EXPORTED', glb_path, os.path.getsize(glb_path), flush=True)
print('FINALIZE_DONE', flush=True)
