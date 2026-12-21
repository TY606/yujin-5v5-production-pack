import bpy, os, shutil
import numpy as np
from mathutils import Matrix

SRC = '/tmp/c04/C-04_white_front_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb'
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C04-绑骨成品')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
HEIGHT = 1.78

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'C-04_Engineer'
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
M = np.array(mesh.matrix_world); w = w @ M[:3, :3].T + M[:3, 3]
mn, mx = w.min(0), w.max(0)
s = HEIGHT / (mx[2] - mn[2])
w = (w - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])) * s
mesh.matrix_world = Matrix.Identity(4)
mesh.data.vertices.foreach_set('co', w.astype(np.float32).ravel()); mesh.data.update()
print('MESH bbox', w.min(0), w.max(0), 'verts', n, 'polys', len(mesh.data.polygons))

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=RIG)
arm = None
for o in list(bpy.data.objects):
    if o not in before:
        if o.type == 'ARMATURE': arm = o
        else: bpy.data.objects.remove(o, do_unlink=True)
arm.name = 'C-04_Armature_53'
print('BONES', len(arm.data.bones), [b.name for b in arm.data.bones])

# C-04 proportions: 1.78m stocky, arms angled out, front=-Y
POS = {
 'Root': ((0, 0, 0), (0, 0.01, 0.96)),
 'pelvis': ((0, 0, 0.96), (0, 0.01, 1.05)),
 'spine_01': ((0, 0.01, 1.05), (0, 0.01, 1.12)),
 'spine_02': ((0, 0.01, 1.12), (0, 0.0, 1.20)),
 'spine_03': ((0, 0.0, 1.20), (0, -0.01, 1.44)),
 'neck_01': ((0, -0.01, 1.48), (0, -0.02, 1.56)),
 'head': ((0, -0.02, 1.56), (0, -0.02, 1.74)),
 'clavicle_l': ((0.02, -0.01, 1.44), (0.20, -0.01, 1.46)),
 'upperarm_l': ((0.20, -0.01, 1.46), (0.315, -0.02, 1.16)),
 'lowerarm_l': ((0.315, -0.02, 1.16), (0.375, -0.04, 0.94)),
 'hand_l': ((0.375, -0.04, 0.94), (0.39, -0.05, 0.79)),
 'clavicle_r': ((-0.02, -0.01, 1.44), (-0.20, -0.01, 1.46)),
 'upperarm_r': ((-0.20, -0.01, 1.46), (-0.315, -0.02, 1.16)),
 'lowerarm_r': ((-0.315, -0.02, 1.16), (-0.375, -0.04, 0.94)),
 'hand_r': ((-0.375, -0.04, 0.94), (-0.39, -0.05, 0.79)),
 'thigh_l': ((0.10, 0, 0.95), (0.16, -0.01, 0.52)),
 'calf_l': ((0.16, -0.01, 0.52), (0.19, 0.01, 0.12)),
 'foot_l': ((0.19, 0.01, 0.12), (0.19, -0.13, 0.04)),
 'ball_l': ((0.19, -0.13, 0.04), (0.19, -0.21, 0.03)),
 'thigh_r': ((-0.10, 0, 0.95), (-0.16, -0.01, 0.52)),
 'calf_r': ((-0.16, -0.01, 0.52), (-0.19, 0.01, 0.12)),
 'foot_r': ((-0.19, 0.01, 0.12), (-0.19, -0.13, 0.04)),
 'ball_r': ((-0.19, -0.13, 0.04), (-0.19, -0.21, 0.03)),
}
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.39
    for fname, off in {'index': -0.030, 'middle': -0.010, 'ring': 0.010, 'pinky': 0.028}.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.055, 0.81), (x0, -0.065, 0.76))
        POS[f'{fname}_02_{side}'] = ((x0, -0.065, 0.76), (x0, -0.075, 0.725))
        POS[f'{fname}_03_{side}'] = ((x0, -0.075, 0.725), (x0, -0.085, 0.70))
    tx = hx - sx * 0.035
    POS[f'thumb_01_{side}'] = ((tx, -0.07, 0.87), (tx - sx * 0.01, -0.10, 0.82))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.01, -0.10, 0.82), (tx - sx * 0.015, -0.12, 0.78))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.015, -0.12, 0.78), (tx - sx * 0.02, -0.135, 0.75))

bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name, (h, t) in POS.items():
    b = arm.data.edit_bones[name]; b.head = h; b.tail = t; b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

# ---- analytic smooth weights ----
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x); side_l = x >= 0
def ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def band(v, lo, hi, f=0.06):
    return ss(lo - f, lo + f, v) * (1 - ss(hi - f, hi + f, v))
W = {}
def add(name, weight): W[name] = W.get(name, 0) + weight

add('pelvis', band(z, 0.82, 1.07, 0.07))
add('spine_01', band(z, 1.00, 1.15, 0.05))
add('spine_02', band(z, 1.09, 1.24, 0.05))
add('spine_03', band(z, 1.18, 1.48, 0.06))
add('neck_01', band(z, 1.44, 1.58, 0.04))
add('head', ss(1.52, 1.60, z))
add('clavicle_l', band(z, 1.38, 1.52, 0.04) * ss(0.03, 0.10, x) * (1 - ss(0.21, 0.27, x)))
add('clavicle_r', band(z, 1.38, 1.52, 0.04) * ss(0.03, 0.10, -x) * (1 - ss(0.21, 0.27, -x)))

# backpack / rear gear -> torso, never arms
pack_f = ss(0.10, 0.16, y) * band(z, 0.92, 1.52, 0.08)
# hanging side gear (rifle right -x, tool roll left +x) below hip, outer: -> thigh/pelvis
hang_f = ss(0.26, 0.31, ax) * (1 - ss(0.92, 1.00, z)) * (1 - ss(0.70, 0.80, z) * ss(0.32, 0.36, ax))
# hands are outer z0.70-0.95 ax>0.33: keep them arm
hand_zone = ss(0.68, 0.74, z) * (1 - ss(0.94, 1.0, z)) * ss(0.32, 0.36, ax)
hang_f = hang_f * (1 - hand_zone)

arm_f = ss(0.20, 0.26, ax) * ss(0.66, 0.76, z) * (1 - ss(1.48, 1.56, z))
arm_f = arm_f * (1 - pack_f) * (1 - hang_f)
arm_f = np.maximum(arm_f, hand_zone)

def chain(zones):
    ms = [band(z, lo, hi, 0.045) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6)
    return [m / tot for m in ms]
up, low, hand = chain([(1.12, 1.54), (0.90, 1.22), (0.60, 0.98)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2); add(f'lowerarm_{sfx}', f * low * 2); add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.79, 0.87, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))

leg_f = (1 - ss(0.93, 1.03, z)) * ss(0.015, 0.06, ax) * (1 - hand_zone)
thigh, calf, foot = chain([(0.48, 1.05), (0.10, 0.56), (-0.05, 0.18)])
ball_f = (1 - ss(-0.16, -0.08, y)) * (1 - ss(0.07, 0.13, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2); add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7)); add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)
    # hanging gear rigid-ish to thigh/pelvis
    hf = hang_f * smask
    add(f'thigh_{sfx}', hf * band(z, 0.35, 1.0, 0.15) * 3)
    add('pelvis', hf * ss(0.85, 0.95, z) * 2)
    add(f'calf_{sfx}', hf * (1 - ss(0.30, 0.45, z)) * 2)

add('spine_03', pack_f * band(z, 0.95, 1.34, 0.1) * 2.5)
add('spine_02', pack_f * band(z, 0.90, 1.10, 0.08) * 1.5)
add('clavicle_l', pack_f * ss(1.30, 1.44, z) * ss(0.05, 0.15, x) * 1.5)
add('clavicle_r', pack_f * ss(1.30, 1.44, z) * ss(0.05, 0.15, -x) * 1.5)

names = list(W.keys())
A = np.stack([np.broadcast_to(W[k], (n,)).astype(np.float32) if np.ndim(W[k]) == 0 else W[k].astype(np.float32) for k in names], axis=1)
A = np.maximum(A, 0)
damp = (1 - 0.85 * np.maximum(arm_f, leg_f)).astype(np.float32)
for i, k in enumerate(names):
    if k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01'): A[:, i] *= damp
tot = A.sum(1, keepdims=True); zero = (tot[:, 0] <= 1e-6)
A[zero, names.index('pelvis')] = 1.0; tot = A.sum(1, keepdims=True); A /= tot
idx = np.argpartition(-A, 4, axis=1)[:, :4]
mask = np.zeros_like(A, dtype=bool); np.put_along_axis(mask, idx, True, axis=1)
A = np.where(mask, A, 0); A /= np.maximum(A.sum(1, keepdims=True), 1e-6)
print('WEIGHTS', {names[i]: int((A[:, i] > 0.01).sum()) for i in range(len(names)) if (A[:, i] > 0.01).any()})
for i, name in enumerate(names):
    col = A[:, i]; sel = np.where(col > 0.008)[0]
    if len(sel) == 0: continue
    grp = mesh.vertex_groups.new(name=name)
    q = np.round(col[sel] * 64).astype(int)
    for qv in np.unique(q):
        grp.add(sel[q == qv].tolist(), float(qv) / 64.0, 'REPLACE')
    print('GROUP', name, len(sel))
mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; mesh.parent = arm

# ---- regions per effect design ----
# 0 helmet dark metal 1 suit yellow 2 grey panel 3 vest/pack dark 4 skin
# 5 gloves 6 boots 7 gear/gun metal 8 orange accent 9 welding glass 10 beard/hair
reg = np.ones(n, dtype=np.int32)
reg[(z > 1.30) & (z < 1.52) & (ax > 0.15) & (ax < 0.31)] = 2          # grey shoulders
reg[(z > 0.40) & (z < 0.64) & (y < -0.04) & (ax > 0.04) & (ax < 0.25)] = 2  # knee panels
reg[(z > 0.80) & (z < 1.00) & (y > 0.05) & (ax < 0.21)] = 2           # butt panels
reg[(z > 1.02) & (z < 1.44) & (ax < 0.235) & (y < -0.07)] = 3          # vest front
reg[(y > 0.11) & (z > 0.94) & (z < 1.52) & (ax < 0.30)] = 3            # backpack
reg[(z > 0.94) & (z < 1.05) & (ax < 0.26)] = 3                         # belt
reg[(z > 0.94) & (z < 1.10) & (ax >= 0.24) & (ax < 0.34)] = 3          # hip pouches
reg[(ax > 0.265) & (z < 1.02) & (z > 0.18)] = 7                        # hanging rifle/tools
reg[(z > 1.08) & (z < 1.34) & (ax > 0.27)] = 7                         # exo forearm guards
reg[z < 0.21] = 6                                                      # boots
reg[(z > 0.68) & (z < 0.96) & (ax > 0.325)] = 5                        # gloves
reg[(z > 0.96) & (z < 1.10) & (ax > 0.30) & (y < 0.02)] = 4            # bare forearm
reg[(z > 1.49) & (z < 1.66) & (y < -0.06) & (ax < 0.095)] = 4          # face
reg[(z > 1.49) & (z < 1.565) & (y < -0.07) & (ax < 0.085)] = 10        # beard
reg[(z > 1.60) & (ax < 0.15)] = 0                                      # helmet shell
reg[(z > 1.52) & (z < 1.66) & (ax > 0.095) & (ax < 0.16)] = 0         # helmet sides/ear
reg[(z > 1.545) & (z < 1.64) & (y < -0.06) & (ax < 0.09)] = 4          # face front re-assert
reg[(z > 1.66) & (z < 1.77) & (y < -0.15) & (ax < 0.085)] = 9          # welding window
# orange: chest tool handles (vertical stripes on vest front)
stripe = ((x * 55) % 1.0) < 0.45
reg[(z > 1.10) & (z < 1.33) & (ax < 0.17) & (y < -0.15) & stripe] = 8
# orange hazard diagonal bands: lower shin + upper arm
diag = (((x + z) * 14) % 1.0) < 0.5
reg[(z > 0.215) & (z < 0.305) & (ax > 0.05) & (ax < 0.27) & diag] = 8
reg[(z > 1.20) & (z < 1.30) & (ax > 0.26) & diag] = 8
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(11)})

rng = np.random.default_rng(11)
fine = 0.90 + 0.18 * rng.random(n)
cell = np.floor(w / 0.05).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
grime = 0.78 + 0.30 * (h > 0.4) + 0.12 * (h > 0.8)
wear = 0.82 + 0.35 * np.clip(0.4 - z, 0, 0.4)
tints = {0: (0.85, 0.83, 0.80), 1: (0.88, 0.86, 0.92), 2: (0.62, 0.64, 0.66),
         3: (0.55, 0.54, 0.52), 4: (1.0, 0.78, 0.64), 5: (0.45, 0.42, 0.40),
         6: (0.85, 0.78, 0.72), 7: (0.80, 0.80, 0.82), 8: (1.0, 0.95, 0.90),
         9: (0.9, 0.9, 0.95), 10: (0.16, 0.13, 0.11)}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (grime[m] if k in (1, 2, 3) else 1.0) * (wear[m] if k in (1, 6) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
if mesh.data.color_attributes: mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', np.clip(col, 0, 1).ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done')

def pbr_mat(name, folder, metallic, roughness, emission=None, tex_scale=2.0):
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
        bsdf.inputs['Emission Strength'].default_value = 0.6
    return mat

mats = [
 pbr_mat('C04_Helmet_34', '34-铸铁', 0.55, 0.55),
 pbr_mat('C04_Suit_29', '29-黄色警示漆面', 0.05, 0.85),
 pbr_mat('C04_GreyPanel_53', '53-污渍锈痕叠加面', 0.05, 0.85),
 pbr_mat('C04_Vest_28', '28-黑色塑料', 0.05, 0.88),
 pbr_mat('C04_Skin', None, 0.0, 0.55),
 pbr_mat('C04_Gloves_45', '45-皮革面', 0.0, 0.8),
 pbr_mat('C04_Boots_45', '45-皮革面', 0.0, 0.8),
 pbr_mat('C04_Gear_09', '09-深黑枪械金属', 0.75, 0.45),
 pbr_mat('C04_Orange_25', '25-橙色涂装金属', 0.2, 0.55, emission=(1.0, 0.42, 0.08)),
 pbr_mat('C04_WeldGlass_27', '27-深色染色玻璃', 0.4, 0.12),
 pbr_mat('C04_Beard', None, 0.0, 0.7),
]
# hazard-stripe material slot also gets 07 set in package (used via orange region texture mix is 25; keep 07 copied)
mesh.data.materials.clear()
for m in mats: mesh.data.materials.append(m)
np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32); mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
face_reg = reg[lv[ls]]
mesh.data.polygons.foreach_set('material_index', face_reg.astype(np.int32))
print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(11)})

tex_out = os.path.join(OUT, '材质贴图_PBR')
for folder in ('29-黄色警示漆面', '07-警示斜纹', '27-深色染色玻璃', '34-铸铁',
               '53-污渍锈痕叠加面', '45-皮革面', '09-深黑枪械金属', '25-橙色涂装金属', '28-黑色塑料'):
    dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(TEX, folder)):
        shutil.copy2(os.path.join(TEX, folder, f), os.path.join(dst, f))
print('TEXTURES copied')

os.makedirs(OUT, exist_ok=True)
blend_path = os.path.join(OUT, 'C-04-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path))
glb_path = os.path.join(OUT, 'C-04-绑骨成品.glb')
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=False,
                          export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('EXPORTED', glb_path, os.path.getsize(glb_path))
print('BUILD_DONE bones', len(arm.data.bones), 'verts', n, 'polys', len(mesh.data.polygons))
