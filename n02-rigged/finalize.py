# Materials: regional vertex color x PBR texture (2048 source, labelled as-is). Usage: blender -b --python finalize.py -- CODE
import bpy, os, sys, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CHARS, TEX, outdir

CODE = sys.argv[sys.argv.index('--') + 1]
CFG = CHARS[CODE]; OUT = outdir(CODE)
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f'{CODE}-绑骨成品.blend'))
mesh = bpy.data.objects[f"{CODE}_{CFG['en']}"]
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
ZS = CFG['height'] / 1.74
x, y, z = w[:, 0] / ZS, w[:, 1] / ZS, w[:, 2] / ZS; ax = np.abs(x)

# materials list: (suffix, folder|None, metallic, roughness, tint, emission, emission_strength)
# tint = vertex-color multiplier over texture D (tex means noted in README); no-tex tint = albedo
if CODE == 'F1-01':
    # deep grey-blue #2B3440 uniform/vest/helmet, orange glow #FF7A1A, orange-blue visor
    MATS = [
      ('Vest_59', '59-装甲迷彩涂装', 0.35, 0.62, (0.17, 0.22, 0.33), None, 0),
      ('Uniform_52', '52-迷彩织物', 0.0, 0.92, (0.21, 0.28, 0.45), None, 0),
      ('Helmet_59', '59-装甲迷彩涂装', 0.45, 0.50, (0.20, 0.26, 0.38), None, 0),
      ('Gun_09', '09-深黑枪械金属', 0.65, 0.48, (0.55, 0.55, 0.58), None, 0),
      ('Visor_27', '27-深色染色玻璃', 0.85, 0.10, (1.15, 0.52, 0.20), (1.0, 0.42, 0.08), 0.45),
      ('Boots_45', '45-皮革面', 0.0, 0.80, (0.42, 0.45, 0.48), None, 0),
      ('KneePad_28', '28-黑色塑料', 0.15, 0.60, (0.55, 0.58, 0.66), None, 0),
      ('OrangeGlow_10', '10-余烬橙发光条面', 0.0, 0.35, (0.85, 0.32, 0.05), (1.0, 0.42, 0.08), 1.6),
      ('Glove_Rubber', None, 0.0, 0.85, (0.035, 0.035, 0.04), None, 0),
      ('Skin', None, 0.0, 0.65, (0.62, 0.42, 0.32), None, 0),
      ('Pack_44', '44-织物座椅面', 0.10, 0.85, (0.20, 0.26, 0.38), None, 0),
      ('Belt_52', '52-迷彩织物', 0.0, 0.90, (0.13, 0.15, 0.20), None, 0),
    ]
    reg = np.ones(n, dtype=np.int32)  # uniform
    reg[(z > 0.98) & (z < 1.45) & (ax < 0.27) & (np.abs(y) > 0.04)] = 0      # vest front/back
    reg[(z > 0.84) & (z < 1.00) & (ax < 0.28)] = 11                          # belt+pouches
    reg[(y > 0.15) & (z > 0.85) & (z < 1.55)] = 10                           # backpack
    reg[z > 1.45] = 2                                                         # helmet
    reg[(z > 0.42) & (z < 0.64) & (y < -0.055) & (ax > 0.05) & (ax < 0.27)] = 6   # knee pads
    reg[(ax > 0.20) & (z > 1.28) & (z < 1.48)] = 0                            # shoulder pads
    reg[z < 0.17] = 5                                                         # boots
    reg[(z > 0.46) & (z < 1.00) & (ax > 0.235) & (ax < 0.46)] = 8             # gloves
    reg[(x > 0.265) & (z < 1.08)] = 3                                         # rifle left
    reg[(x < -0.19) & (x > -0.31) & (z > 0.50) & (z < 0.95) & (y < -0.02)] = 3  # pistol holster right thigh
    reg[(x > 0.13) & (x < 0.27) & (z > 1.18) & (z < 1.52) & (y < -0.08)] = 3  # radio left chest+antenna
    reg[(z > 1.40) & (z < 1.52) & (ax < 0.08) & (y < 0.02)] = 9               # neck skin
    reg[(z > 1.50) & (z < 1.66) & (y < -0.06) & (ax < 0.14)] = 4              # visor
    acc = (((x > -0.35) & (x < -0.24) & (z > 1.22) & (z < 1.36) & (y < -0.02)) |   # right arm patch orange marks
           ((x > 0.08) & (x < 0.16) & (z > 0.90) & (z < 0.98) & (y < -0.10)) |     # belt orange tag
           ((x > 0.16) & (x < 0.26) & (z > 1.04) & (z < 1.16) & (y < -0.10)) |     # chest orange tag
           ((x > 0.13) & (x < 0.23) & (z > 0.26) & (z < 0.44) & (y < -0.07)))      # left shin device orange dots
    reg[acc] = 7
elif CODE == 'F3-01':
    # black tattered coat, dark-red infected flesh, pale skin, bone horns, fluorescent veins #A6FF3E
    MATS = [
      ('Coat_44', '44-织物座椅面', 0.0, 0.95, (0.085, 0.08, 0.09), None, 0),
      ('Pants_52', '52-迷彩织物', 0.0, 0.95, (0.065, 0.065, 0.075), None, 0),
      ('Flesh_53', '53-污渍锈痕叠加面', 0.05, 0.32, (0.62, 0.12, 0.10), None, 0),
      ('SkinPale', None, 0.0, 0.55, (0.78, 0.58, 0.48), None, 0),
      ('Bone', None, 0.0, 0.60, (0.80, 0.72, 0.56), None, 0),
      ('Hair', None, 0.05, 0.55, (0.07, 0.045, 0.035), None, 0),
      ('Boots_45', '45-皮革面', 0.0, 0.85, (0.30, 0.30, 0.30), None, 0),
      ('VeinGlow_31', '31-绿色指示灯面', 0.0, 0.35, (0.45, 0.95, 0.18), (0.40, 1.0, 0.14), 1.8),
      ('Shirt_44', '44-织物座椅面', 0.0, 0.95, (0.11, 0.105, 0.11), None, 0),
    ]
    reg = np.zeros(n, dtype=np.int32)  # coat
    reg[z < 1.00] = 1                                                        # pants / coat tails lower
    reg[(z >= 1.00) & (ax < 0.16) & (y < -0.03)] = 8                         # open shirt chest
    reg[z < 0.16] = 6                                                        # boots
    # infected flesh: left(+X) face strip, chest/abdomen strip, left forearm claw, left leg
    reg[(x > 0.05) & (x < 0.14) & (z > 1.02) & (z < 1.62) & (y < -0.04)] = 2
    reg[(x > 0.185) & (z < 1.08)] = 2                                        # giant claw
    reg[(x > 0.03) & (x < 0.20) & (z > 0.14) & (z < 0.72) & (y < -0.02)] = 2  # left leg flesh
    reg[(ax > 0.14) & (z > 1.30) & (z < 1.52)] = 2                           # shoulder flesh mass
    # pale skin: face front (non-infected side), neck, chest V, right forearm+hand
    reg[(z > 1.44) & (z < 1.64) & (y < -0.05) & (x < 0.045)] = 3
    reg[(z > 1.30) & (z < 1.50) & (ax < 0.07) & (y < 0.02)] = 3
    reg[(ax < 0.07) & (z > 1.12) & (z < 1.42) & (y < -0.08)] = 3
    reg[(x < -0.175) & (z > 0.52) & (z < 1.06)] = 3                          # right forearm+hand pale
    reg[(x > 0.05) & (x < 0.14) & (z > 1.02) & (z < 1.62) & (y < -0.04)] = 2  # re-assert flesh strip
    # hair top/back of head (front face stays pale skin, left strip stays flesh)
    reg[(z > 1.64) & (ax < 0.13)] = 5
    reg[(z > 1.48) & (y > 0.02) & (ax < 0.13)] = 5
    reg[(z > 1.42) & (z < 1.66) & (y < -0.055) & (x < 0.05) & (ax < 0.12)] = 3   # pale face front
    reg[(x > 0.05) & (x < 0.13) & (z > 1.44) & (z < 1.64) & (y < -0.04)] = 2      # infected half-face
    # bone horns/spikes: shoulder tips + forearm spike tips (outermost)
    reg[(ax > 0.205) & (z > 1.34) & (z < 1.60)] = 4
    reg[(x < -0.245) & (z > 0.88) & (z < 1.14)] = 4                          # right forearm bone spikes
    reg[(x > 0.27) & (z > 0.92) & (z < 1.12)] = 4                            # claw-side elbow spikes
    # fluorescent vein patches: sparse hash cells on flesh + pale forearm
    cell = np.floor(w / 0.02).astype(np.int64)
    h = (((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff) / 65535.0
    vein = ((reg == 2) & (h > 0.945)) | ((reg == 3) & (x < -0.17) & (h > 0.965))
    reg[vein] = 7
elif CODE == 'N-01':
    # deep grey-blue #2B3440 shirt/pants, darker vest, orange tool accents, skin face/hands, beard/hair
    MATS = [
      ('Vest_59', '59-装甲迷彩涂装', 0.30, 0.65, (0.15, 0.19, 0.29), None, 0),
      ('Uniform_52', '52-迷彩织物', 0.0, 0.92, (0.21, 0.28, 0.45), None, 0),
      ('ToolMetal_09', '09-深黑枪械金属', 0.75, 0.42, (0.85, 0.85, 0.88), None, 0),
      ('OrangeAccent_25', '25-橙色涂装金属', 0.20, 0.50, (0.55, 0.55, 0.55), (1.0, 0.42, 0.08), 0.35),
      ('Boots_45', '45-皮革面', 0.0, 0.80, (0.42, 0.45, 0.48), None, 0),
      ('KneePad_28', '28-黑色塑料', 0.15, 0.60, (0.50, 0.52, 0.58), None, 0),
      ('Skin', None, 0.0, 0.60, (0.80, 0.56, 0.42), None, 0),
      ('HairBeard', None, 0.0, 0.80, (0.10, 0.09, 0.085), None, 0),
      ('Belt_52', '52-迷彩织物', 0.0, 0.90, (0.09, 0.10, 0.14), None, 0),
      ('Glove_45', '45-皮革面', 0.0, 0.85, (0.35, 0.38, 0.40), None, 0),
    ]
    reg = np.ones(n, dtype=np.int32)
    reg[(z > 0.98) & (z < 1.47) & (ax < 0.29) & (np.abs(y) > 0.04)] = 0      # vest
    reg[(z > 0.82) & (z < 1.00) & (ax < 0.30)] = 8                           # belt+pouches
    reg[(z > 0.42) & (z < 0.65) & (y < -0.055) & (ax > 0.05) & (ax < 0.29)] = 5  # knee pads
    reg[(ax > 0.23) & (z > 1.16) & (z < 1.34)] = 8                           # right arm band / sleeve patch zone
    reg[z < 0.115] = 4                                                       # boots (ankle only)
    reg[(z > 0.44) & (z < 0.92) & (ax > 0.27) & (ax < 0.48)] = 6             # bare hands
    reg[(x > 0.04) & (x < 0.22) & (z > 0.74) & (z < 1.00) & (y < -0.11)] = 9  # tucked glove
    reg[(x < -0.08) & (x > -0.24) & (z > 0.56) & (z < 0.96) & (y < -0.10)] = 2  # hanging wrench
    reg[(x > 0.25) & (z > 0.48) & (z < 1.00)] = 2                            # pliers/screwdriver left side
    reg[(z > 1.42) & (ax < 0.14)] = 6                                        # head/neck skin
    reg[(z > 1.63) & (ax < 0.13)] = 7                                        # hair top
    reg[(z > 1.52) & (y > 0.04) & (ax < 0.13)] = 7                           # hair back
    reg[(z > 1.42) & (z < 1.55) & (y < -0.055) & (ax > 0.035) & (ax < 0.13)] = 7  # beard jaw sides
    reg[(z > 1.42) & (z < 1.50) & (y < -0.075) & (ax < 0.07)] = 7            # beard chin
    acc = (((ax > 0.24) & (z > 0.62) & (z < 0.80) & (y < -0.06)) |           # tool handles orange
           ((x > -0.20) & (x < -0.15) & (z > 0.84) & (z < 0.96) & (y < -0.12)) |
           ((ax < 0.03) & (z > 0.88) & (z < 0.95) & (y < -0.15)))            # belt buckle orange tag
    reg[acc] = 3
elif CODE == 'N-02':
    # warm grey #8A8078 long coat+pants, dark gold trim, charcoal shirt, skin, dark hair, tablet
    MATS = [
      ('Coat_44', '44-织物座椅面', 0.05, 0.78, (0.58, 0.51, 0.44), None, 0),
      ('Pants_52', '52-迷彩织物', 0.0, 0.90, (0.35, 0.32, 0.28), None, 0),
      ('Shirt_52', '52-迷彩织物', 0.0, 0.90, (0.14, 0.14, 0.16), None, 0),
      ('DarkGold_60', '60-金色金属件', 0.85, 0.38, (0.38, 0.30, 0.11), None, 0),
      ('Boots_45', '45-皮革面', 0.0, 0.80, (0.45, 0.47, 0.48), None, 0),
      ('Skin', None, 0.0, 0.58, (0.88, 0.64, 0.50), None, 0),
      ('Hair', None, 0.05, 0.55, (0.09, 0.055, 0.04), None, 0),
      ('Tablet_27', '27-深色染色玻璃', 0.70, 0.18, (0.55, 0.60, 0.70), None, 0),
      ('Belt_45', '45-皮革面', 0.10, 0.70, (0.22, 0.22, 0.24), None, 0),
    ]
    reg = np.zeros(n, dtype=np.int32)  # coat (incl. sleeves + skirt)
    reg[(z < 1.02) & (ax < 0.17)] = 1                                        # pants inner
    reg[(z >= 1.02) & (z < 1.48) & (ax < 0.155) & (y < -0.03)] = 2           # charcoal shirt front
    reg[(z > 0.90) & (z < 1.04) & (ax < 0.20) & (np.abs(y) > 0.03)] = 8      # belt
    reg[z < 0.115] = 4                                                       # boots (ankle only)
    reg[(z > 0.44) & (z < 0.92) & (ax > 0.21) & (ax < 0.42)] = 5             # hands
    reg[(x < -0.235) & (z > 0.48) & (z < 0.94)] = 7                          # tablet right hand
    reg[(z > 1.42) & (ax < 0.125)] = 5                                       # face/neck skin
    reg[(z > 1.60) & (ax < 0.12)] = 6                                        # hair top
    reg[(z > 1.46) & (y > 0.025) & (ax < 0.12)] = 6                          # hair back+ponytail upper
    reg[(y > 0.08) & (z > 1.18) & (z < 1.52) & (ax < 0.09)] = 6              # ponytail
    reg[(ax > 0.085) & (ax < 0.14) & (z > 1.50) & (z < 1.66)] = 6            # hair sides/headset zone dark
    # dark-gold trim: coat front edges, cuffs, collar, emblem, buckle
    trim = (((ax > 0.145) & (ax < 0.175) & (z > 0.42) & (z < 1.02) & (y < -0.10)) |
            ((ax > 0.20) & (ax < 0.27) & (z > 0.90) & (z < 0.96)) |
            ((x > 0.07) & (x < 0.14) & (z > 1.30) & (z < 1.40) & (y < -0.10)) |
            ((ax > 0.05) & (ax < 0.14) & (z > 1.40) & (z < 1.48) & (y < -0.06)) |
            ((ax < 0.045) & (z > 0.94) & (z < 1.02) & (y < -0.12)))
    reg[trim] = 3
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(len(MATS))}, flush=True)

rng = np.random.default_rng(7)
cell = np.floor(w / 0.05).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
patch = 0.82 + 0.30 * (h > 0.5) + 0.14 * (h > 0.85)
fine = 0.93 + 0.14 * rng.random(n)
wear = 0.86 + 0.28 * np.clip((0.45 - z), 0, 0.45)
col = np.ones((n, 4), dtype=np.float32)
for k, m in enumerate(MATS):
    mask = reg == k; t = m[4]
    f = fine[mask] * (patch[mask] if m[1] else 1.0) * (wear[mask] if k in (1, 5, 6) else 1.0)
    col[mask, 0] = t[0] * f; col[mask, 1] = t[1] * f; col[mask, 2] = t[2] * f
col = np.clip(col, 0, 1)
while mesh.data.color_attributes:
    mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done', flush=True)

def pbr_mat(suffix, folder, metallic, roughness, emission=None, emission_strength=0, tex_scale=2.0):
    mat = bpy.data.materials.new(f'{CODE}_{suffix}'); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = ca.name
    if folder:
        base = os.path.join(TEX, folder)
        def tex(sfx, srgb=True):
            p = os.path.join(base, f'{folder}_{sfx}.png')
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
        nt.links.new(vc.outputs['Color'], mix.inputs[1]); nt.links.new(d.outputs['Color'], mix.inputs[2])
        nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
        r = tex('R', False); nt.links.new(r.outputs['Color'], bsdf.inputs['Roughness'])
        nm = tex('N', False)
        nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 0.7
        nt.links.new(nm.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color'])
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

for _m in list(bpy.data.materials):
    if _m.name.startswith(CODE + '_'): bpy.data.materials.remove(_m)
mats = [pbr_mat(m[0], m[1], m[2], m[3], m[5], m[6]) for m in MATS]
mesh.data.materials.clear()
for m in mats: mesh.data.materials.append(m)
np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32)
mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
face_reg = reg[lv[ls]]
mesh.data.polygons.foreach_set('material_index', face_reg.astype(np.int32))
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(len(MATS))}, flush=True)

tex_out = os.path.join(OUT, '材质贴图_PBR')
folders = sorted({m[1] for m in MATS if m[1]})
for folder in folders:
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied', folders, flush=True)
blend_path = os.path.join(OUT, f'{CODE}-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('FINALIZE_DONE', flush=True)
