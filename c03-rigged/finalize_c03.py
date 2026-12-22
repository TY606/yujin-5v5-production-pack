import bpy, os, shutil
import numpy as np
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C03-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-03-绑骨成品.blend'))
mesh = bpy.data.objects['C-03_Medic']
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x)

# 0 ceramic 1 fabric 2 backpack/pouches 3 skin 4 gloves 5 boots 6 device/radio/pistol 7 screen 8 redcross 9 straps
reg = np.ones(n, dtype=np.int32)
reg[(y > 0.12) & (z > 0.92) & (z < 1.52) & (ax < 0.27)] = 2            # backpack
reg[(y < -0.16) & (z > 1.02) & (z < 1.30) & (ax < 0.23)] = 2           # chest pouches
reg[(z > 1.04) & (z < 1.48) & (ax < 0.21) & (y < -0.05) & (y > -0.17)] = 0  # vest plate front
reg[(z > 0.42) & (z < 0.62) & (y < -0.08) & (ax > 0.05) & (ax < 0.23)] = 0  # knee pads
reg[z > 1.50] = 0                                                      # helmet
reg[(z > 0.96) & (z < 1.04) & (ax < 0.24) & (y < -0.06)] = 9           # belt
reg[(x > 0.24) & (z > 0.70) & (z < 0.95) & (y < -0.03)] = 2            # left thigh pouch
reg[z < 0.17] = 5                                                      # boots
reg[(z > 0.60) & (z < 0.90) & (ax > 0.20) & (y > -0.12)] = 4           # gloves
reg[(x < -0.24) & (z > 0.68) & (z < 0.99) & (y < -0.02)] = 6           # pistol+holster (char right)
reg[(x > 0.10) & (x < 0.21) & (z > 1.28) & (z < 1.47) & (y < -0.13)] = 6   # radio (char left chest)
reg[(x > 0.295) & (z > 0.90) & (z < 1.12)] = 6                         # forearm device (char left)
reg[(x > 0.315) & (z > 0.97) & (z < 1.05) & (y < 0.02)] = 7            # device screen
reg[(z > 1.44) & (z < 1.55) & (ax < 0.065) & (y < 0.02)] = 3           # neck
reg[(z > 1.52) & (z < 1.68) & (y < -0.055) & (ax < 0.078)] = 3         # face/visor front
# red crosses (vertex-painted, design: chest/backpack/upper arms/helmet)
def cross(cx, cz, length, width, u, v):
    return ((np.abs(u - cx) < width) & (np.abs(v - cz) < length)) | ((np.abs(v - cz) < width) & (np.abs(u - cx) < length))
reg[(y < -0.125) & cross(0.0, 1.345, 0.050, 0.018, x, z)] = 8          # chest
reg[(y > 0.285) & cross(0.0, 1.24, 0.062, 0.022, x, z)] = 8            # backpack
reg[(ax > 0.255) & (y > -0.13) & (y < 0.09) & cross(-0.02, 1.31, 0.046, 0.016, y, z)] = 8  # upper arms
reg[(z > 1.66) & (y < -0.09) & cross(0.0, 1.725, 0.030, 0.011, x, z)] = 8  # helmet front-top
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(10)})

rng = np.random.default_rng(11)
cell = np.floor(w / 0.06).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
dirt = 0.86 + 0.20 * h                                    # dirty white-grey mottling
fine = 0.95 + 0.10 * rng.random(n)
dust = 1.0 - 0.18 * np.clip(0.45 - z, 0, 0.45)            # dustier low
tints = {0: (0.94, 0.95, 0.96), 1: (0.90, 0.91, 0.92), 2: (0.84, 0.85, 0.86),
         3: (1.0, 0.78, 0.64), 4: (0.42, 0.42, 0.44), 5: (1.0, 0.94, 0.85),
         6: (0.30, 0.31, 0.33), 7: (0.9, 0.95, 1.0), 8: (0.98, 0.14, 0.11),
         9: (0.52, 0.53, 0.53)}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (dirt[m] if k in (0, 1, 2, 9) else 1.0) * (dust[m] if k in (1, 2, 5) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
col = np.clip(col, 0, 1)
if mesh.data.color_attributes:
    mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done')

def pbr_mat(name, folder, metallic, roughness, emission=None, emission_strength=1.2, tex_scale=2.0, tex_mix=1.0):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'
    if folder:
        base = os.path.join(TEX, folder)
        def tex(suffix, srgb=True):
            img = bpy.data.images.load(os.path.join(base, f'{folder}_{suffix}.png'))
            img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
            node = nt.nodes.new('ShaderNodeTexImage'); node.image = img
            tc = nt.nodes.new('ShaderNodeTexCoord')
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (tex_scale,) * 3
            nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
            nt.links.new(mp.outputs['Vector'], node.inputs['Vector'])
            return node
        d = tex('D', True)
        # lighten dark source textures: mix white->tex by tex_mix, then multiply vertex tint
        lighten = nt.nodes.new('ShaderNodeMixRGB'); lighten.blend_type = 'MIX'
        lighten.inputs[0].default_value = tex_mix
        lighten.inputs[1].default_value = (1, 1, 1, 1)
        nt.links.new(d.outputs['Color'], lighten.inputs[2])
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
        nt.links.new(vc.outputs['Color'], mix.inputs[1])
        nt.links.new(lighten.outputs['Color'], mix.inputs[2])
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
 pbr_mat('C03_Ceramic_26', '26-白色陶瓷装甲', 0.05, 0.32),
 pbr_mat('C03_Fabric_44', '44-织物座椅面', 0.0, 0.92, tex_mix=0.35),
 pbr_mat('C03_Backpack_44', '44-织物座椅面', 0.0, 0.92, tex_mix=0.40),
 pbr_mat('C03_Skin', None, 0.0, 0.50),
 pbr_mat('C03_Gloves_45', '45-皮革面', 0.0, 0.75, tex_mix=0.55),
 pbr_mat('C03_Boots_45', '45-皮革面', 0.0, 0.80, tex_mix=0.60),
 pbr_mat('C03_Device_32', '32-拉丝铝合金', 0.85, 0.38),
 pbr_mat('C03_Screen_37', '37-屏幕显示面', 0.1, 0.25, emission=(0.1, 0.5, 1.0), emission_strength=1.6, tex_mix=0.8),
 pbr_mat('C03_RedCross_30', '30-红色应急灯面', 0.0, 0.30, emission=(0.85, 0.08, 0.06), emission_strength=0.55, tex_mix=0.35),
 pbr_mat('C03_Straps_44', '44-织物座椅面', 0.0, 0.90, tex_mix=0.45),
]
mesh.data.materials.clear()
for m in mats: mesh.data.materials.append(m)
np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32); mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
face_reg = reg[lv[ls]]
mesh.data.polygons.foreach_set('material_index', face_reg.astype(np.int32))
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(10)})

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('26-白色陶瓷装甲', '44-织物座椅面', '45-皮革面', '32-拉丝铝合金', '37-屏幕显示面', '30-红色应急灯面'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'C-03-绑骨成品.blend'))
print('SAVED blend', os.path.getsize(os.path.join(OUT, 'C-03-绑骨成品.blend')))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'C-03-绑骨成品.glb'), export_format='GLB',
                          export_apply=False, export_def_bones=False, export_skins=True,
                          export_vertex_color='ACTIVE')
print('FINALIZE_DONE glb', os.path.getsize(os.path.join(OUT, 'C-03-绑骨成品.glb')))
