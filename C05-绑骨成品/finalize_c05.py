# C-05 材质：按效果图/生产卡 深黑厚甲#16181C+辅#2A2E34+橙光#FF7A1A
# 区域顶点色 x PBR贴图(2048源)；材质映射:厚甲04/橙光缝10/格栅19/液压14/弹药箱25(降饱和tint)
import bpy, os, shutil
import numpy as np

OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C05-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-05-绑骨成品.blend'))
mesh = bpy.data.objects['C-05_Heavy']

n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x)

# regions: 0 armor04 1 fabric52 2 gear52 3 gun09 4 visor 5 grille19 6 ammobox25 7 boots45 8 exo14 9 glow10 10 glove
reg = np.ones(n, dtype=np.int32)
reg[(z > 1.12) & (z < 1.68) & (ax < 0.35)] = 0                       # chest/back armor
reg[(ax > 0.32) & (z > 1.30) & (z < 1.70)] = 0                       # shoulder plates
reg[z > 1.64] = 0                                                    # helmet shell
reg[(z > 0.46) & (z < 0.74) & (y < -0.05) & (ax > 0.10) & (ax < 0.42)] = 0   # knee pads
reg[(z > 0.16) & (z < 0.50) & (y < -0.07) & (ax > 0.12) & (ax < 0.40)] = 0   # shin guards
reg[(y < -0.15) & (z > 1.06) & (z < 1.44) & (ax < 0.33)] = 2         # chest pouches
reg[(z > 0.97) & (z < 1.15) & (ax < 0.42)] = 2                       # belt + side pouches
reg[(y > 0.13) & (z > 1.38) & (z < 1.82) & (ax > 0.06) & (ax < 0.40)] = 6   # back ammo boxes
reg[(x < -0.365) & (z < 1.10)] = 3                                   # LMG fused
reg[(x > 0.365) & (z > 0.68) & (z < 1.04)] = 3                       # left holster pistol
reg[(x < -0.44) & (z > 0.40) & (z < 0.80)] = 6                       # LMG ammo box
reg[(ax > 0.335) & (z > 0.12) & (z < 0.64) & (x > 0)] = 8            # left exo leg strut
reg[(y > 0.09) & (ax > 0.30) & (z > 0.98) & (z < 1.56)] = 8          # exo arm rear
reg[z < 0.20] = 7                                                    # boots (over exo bottom)
reg[(x < -0.44) & (z < 0.40)] = 3                                    # gun muzzle below boot line
reg[(z > 0.70) & (z < 1.03) & (ax > 0.355) & (ax < 0.50)] = 10       # gloves
reg[(x < -0.365) & (z < 1.10)] = 3                                   # gun re-assert over glove
reg[(x > 0.385) & (z > 0.70) & (z < 1.02)] = 3                       # holster re-assert
reg[(z > 1.62) & (z < 1.77) & (y < -0.10) & (ax < 0.14)] = 5         # grille mask
reg[(z > 1.75) & (z < 1.86) & (y < -0.09) & (ax < 0.16)] = 4         # visor
# orange glow accents: shoulder stripe / chest tag / thigh tag / exo dots / helmet side mark
acc = (((ax > 0.36) & (ax < 0.46) & (z > 1.44) & (z < 1.48) & (y < -0.04)) |
       ((x > 0.10) & (x < 0.16) & (z > 1.34) & (z < 1.38) & (y < -0.16)) |
       ((x < -0.20) & (x > -0.27) & (z > 0.78) & (z < 0.82) & (y < -0.10)) |
       ((x > 0.34) & (z > 0.30) & (z < 0.34) & (y < -0.02)) |
       ((ax > 0.13) & (ax < 0.19) & (z > 1.68) & (z < 1.72) & (y < -0.06)))
reg[acc] = 9
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(11)}, flush=True)

rng = np.random.default_rng(5)
cell = np.floor(w / 0.05).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
patch = 0.82 + 0.30 * (h > 0.5) + 0.14 * (h > 0.85)     # worn patch variation
fine = 0.93 + 0.14 * rng.random(n)
wear = 0.88 + 0.28 * np.clip((0.45 - z), 0, 0.45)       # dustier low
# tint multipliers over texture D (means: 04=.28 52=.40 09=.14 19=.245 25=(.82,.38,.10) 45=(.26,.14,.08) 14=.74)
tints = {
 0: (0.30, 0.32, 0.36),   # deep black armor, cool
 1: (0.30, 0.29, 0.26),   # dark warm fabric
 2: (0.25, 0.24, 0.22),   # gear pouches
 3: (0.85, 0.85, 0.90),   # gun metal
 4: (0.05, 0.06, 0.08),   # visor glass (no tex)
 5: (0.34, 0.34, 0.36),   # grille
 6: (0.16, 0.26, 0.36),   # ammo box desaturated dark bronze-grey over orange tex
 7: (0.55, 0.66, 0.78),   # boots dark brown
 8: (0.24, 0.25, 0.27),   # exo hydraulic steel
 9: (1.0, 0.42, 0.07),    # orange glow
 10: (0.07, 0.07, 0.075),  # gloves (no tex)
}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (patch[m] if k in (0, 1, 2, 6) else 1.0) * (wear[m] if k in (1, 7) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
col = np.clip(col, 0, 1)
if mesh.data.color_attributes:
    mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done', flush=True)

def pbr_mat(name, folder, metallic, roughness, emission=None, tex_scale=2.0):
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
        bsdf.inputs['Emission Strength'].default_value = 2.2
    return mat

mats = [
 pbr_mat('C05_Armor_04', '04-墙面装甲板', 0.65, 0.48),
 pbr_mat('C05_Fabric_52', '52-迷彩织物', 0.0, 0.92),
 pbr_mat('C05_Gear_52', '52-迷彩织物', 0.1, 0.88),
 pbr_mat('C05_Gun_09', '09-深黑枪械金属', 0.85, 0.38),
 pbr_mat('C05_Visor_Glass', None, 0.9, 0.12),
 pbr_mat('C05_Grille_19', '19-金属网面', 0.70, 0.55),
 pbr_mat('C05_AmmoBox_25', '25-橙色涂装金属', 0.40, 0.50),
 pbr_mat('C05_Boots_45', '45-皮革面', 0.0, 0.80),
 pbr_mat('C05_Exo_14', '14-不锈钢管道', 0.90, 0.30),
 pbr_mat('C05_Glow_10', '10-余烬橙发光条面', 0.0, 0.35, emission=(1.0, 0.38, 0.05)),
 pbr_mat('C05_Glove_Rubber', None, 0.0, 0.85),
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
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(11)}, flush=True)

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('04-墙面装甲板', '52-迷彩织物', '09-深黑枪械金属', '19-金属网面',
               '25-橙色涂装金属', '45-皮革面', '14-不锈钢管道', '10-余烬橙发光条面'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied', flush=True)

blend_path = os.path.join(OUT, 'C-05-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
glb_path = os.path.join(OUT, 'C-05-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=False,
                          export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('EXPORTED', glb_path, os.path.getsize(glb_path), flush=True)
print('FINALIZE_DONE', flush=True)
