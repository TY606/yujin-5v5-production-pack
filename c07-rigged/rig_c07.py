# C-07 爆破兵绑骨：复用 H-02/C-06 方法（53骨区域平滑权重），按生产卡1.79m标准适配（骨位/权重阈值按1.79/1.74缩放）
# 融体卡宾枪（右手垂持）刚性归 hand_r；背部烬核舱/背包归躯干；左胸警示罐归 spine_03 不跟臂
# 左前臂拆除工具归 lowerarm_l；右大腿枪套归 thigh_r；腰包归 pelvis
import bpy, os
import numpy as np
from mathutils import Matrix

SRC = os.path.expanduser('~/workspace/proactivity/yujin-characters/.c07-work/C-07_white_front_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb')
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C07-绑骨成品')
HEIGHT = 1.79

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'C-07_Breacher'
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32)
mesh.data.vertices.foreach_get('co', co)
co = co.reshape(-1, 3).astype(np.float64)
M = np.array(mesh.matrix_world)
w = co @ M[:3, :3].T + M[:3, 3]
mn, mx = w.min(0), w.max(0)
s = HEIGHT / (mx[2] - mn[2])
w = (w - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])) * s
mesh.matrix_world = Matrix.Identity(4)
mesh.data.vertices.foreach_set('co', w.astype(np.float32).ravel())
mesh.data.update()
print('MESH scaled bbox', w.min(0), w.max(0), 'verts', n, 'polys', len(mesh.data.polygons), flush=True)

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=RIG)
arm = None
for o in list(bpy.data.objects):
    if o not in before:
        if o.type == 'ARMATURE':
            arm = o
        else:
            bpy.data.objects.remove(o, do_unlink=True)
arm.name = 'C-07_Armature_53'
print('BONES', len(arm.data.bones), flush=True)

# front = -Y, character left = +X (carbine on -X right hand, canister/tool on +X left)
POS = {
 'Root': ((0, 0, 0), (0, 0.01, 0.92)),
 'pelvis': ((0, 0, 0.92), (0, 0.01, 1.01)),
 'spine_01': ((0, 0.01, 1.01), (0, 0.01, 1.09)),
 'spine_02': ((0, 0.01, 1.09), (0, 0.0, 1.18)),
 'spine_03': ((0, 0.0, 1.18), (0, -0.01, 1.42)),
 'neck_01': ((0, -0.01, 1.44), (0, -0.02, 1.53)),
 'head': ((0, -0.02, 1.53), (0, -0.02, 1.71)),
 'clavicle_l': ((0.03, -0.01, 1.42), (0.20, -0.01, 1.41)),
 'upperarm_l': ((0.20, -0.01, 1.41), (0.255, 0.0, 1.13)),
 'lowerarm_l': ((0.255, 0.0, 1.13), (0.295, -0.02, 0.87)),
 'hand_l': ((0.295, -0.02, 0.87), (0.31, -0.03, 0.70)),
 'clavicle_r': ((-0.03, -0.01, 1.42), (-0.20, -0.01, 1.41)),
 'upperarm_r': ((-0.20, -0.01, 1.41), (-0.255, 0.0, 1.13)),
 'lowerarm_r': ((-0.255, 0.0, 1.13), (-0.295, -0.02, 0.87)),
 'hand_r': ((-0.295, -0.02, 0.87), (-0.31, -0.03, 0.70)),
 'thigh_l': ((0.10, 0, 0.92), (0.145, -0.01, 0.50)),
 'calf_l': ((0.145, -0.01, 0.50), (0.165, 0.01, 0.13)),
 'foot_l': ((0.165, 0.01, 0.13), (0.165, -0.14, 0.04)),
 'ball_l': ((0.165, -0.14, 0.04), (0.165, -0.23, 0.03)),
 'thigh_r': ((-0.10, 0, 0.92), (-0.145, -0.01, 0.50)),
 'calf_r': ((-0.145, -0.01, 0.50), (-0.165, 0.01, 0.13)),
 'foot_r': ((-0.165, 0.01, 0.13), (-0.165, -0.14, 0.04)),
 'ball_r': ((-0.165, -0.14, 0.04), (-0.165, -0.23, 0.03)),
}
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.31
    fingers = {'index': -0.030, 'middle': -0.010, 'ring': 0.010, 'pinky': 0.028}
    for fname, off in fingers.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.035, 0.73), (x0, -0.045, 0.68))
        POS[f'{fname}_02_{side}'] = ((x0, -0.045, 0.68), (x0, -0.055, 0.645))
        POS[f'{fname}_03_{side}'] = ((x0, -0.055, 0.645), (x0, -0.065, 0.615))
    tx = hx - sx * 0.035
    POS[f'thumb_01_{side}'] = ((tx, -0.05, 0.80), (tx - sx * 0.01, -0.08, 0.75))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.01, -0.08, 0.75), (tx - sx * 0.015, -0.10, 0.71))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.015, -0.10, 0.71), (tx - sx * 0.02, -0.11, 0.68))

ZS = HEIGHT / 1.74
POS = {k: (tuple(c * ZS for c in h), tuple(c * ZS for c in t)) for k, (h, t) in POS.items()}
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name, (h, t) in POS.items():
    b = arm.data.edit_bones[name]
    b.head = h; b.tail = t
    b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

x, y, z = w[:, 0] / ZS, w[:, 1] / ZS, w[:, 2] / ZS
ax = np.abs(x)
side_l = x >= 0

def ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def band(v, lo, hi, feather=0.06):
    return ss(lo - feather, lo + feather, v) * (1 - ss(hi - feather, hi + feather, v))

W = {}
def add(name, weight):
    W[name] = W.get(name, 0) + weight

add('pelvis', band(z, 0.78, 1.03, 0.07))
add('spine_01', band(z, 0.96, 1.14, 0.05))
add('spine_02', band(z, 1.06, 1.25, 0.05))
add('spine_03', band(z, 1.17, 1.48, 0.06))
add('neck_01', band(z, 1.40, 1.56, 0.04))
add('head', ss(1.48, 1.58, z))
add('clavicle_l', band(z, 1.34, 1.50, 0.04) * ss(0.04, 0.12, x) * (1 - ss(0.20, 0.28, x)))
add('clavicle_r', band(z, 1.34, 1.50, 0.04) * ss(0.04, 0.12, -x) * (1 - ss(0.20, 0.28, -x)))

# special rigid-ish regions (C-07: carbine right, core-pack back, hazard canister left chest, defuse tool left forearm)
pack_f = ss(0.14, 0.22, y) * band(z, 0.82, 1.62, 0.08)                      # 烬核舱/背包 behind
canister_f = ss(0.16, 0.22, x) * (1 - ss(0.30, 0.36, x)) * band(z, 1.02, 1.38, 0.04) * (1 - ss(-0.14, -0.04, y))
tool_f = ss(0.26, 0.31, x) * band(z, 0.92, 1.18, 0.04)                      # left forearm defuse tools
gun_f = ss(0.26, 0.305, -x) * (1 - ss(1.02, 1.10, z))                       # carbine, right outer low
holster_f = ss(0.20, 0.25, -x) * (1 - ss(0.29, 0.33, -x)) * band(z, 0.52, 0.88, 0.04) * (1 - ss(-0.10, -0.02, y)) * (1 - gun_f)
pouch_f = ss(0.19, 0.25, x) * band(z, 0.80, 1.02, 0.04) * (1 - tool_f) * (1 - canister_f)
vest_f = (1 - ss(-0.20, -0.12, y)) * band(z, 1.00, 1.42, 0.05) * (1 - ss(0.22, 0.29, ax))

arm_f = ss(0.185, 0.25, ax) * ss(0.58, 0.68, z) * (1 - ss(1.46, 1.54, z))
arm_f = arm_f * (1 - pack_f) * (1 - vest_f) * (1 - canister_f) * (1 - pouch_f)
arm_f = np.where(side_l, arm_f * (1 - tool_f), arm_f * (1 - gun_f) * (1 - holster_f))

def chain(zones):
    ms = [band(z, lo, hi, 0.05) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6)
    return [m / tot for m in ms]

up, low, hand = chain([(1.08, 1.52), (0.82, 1.20), (0.58, 0.94)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2)
    add(f'lowerarm_{sfx}', f * low * 2)
    add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.72, 0.80, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))

leg_f = (1 - ss(0.88, 0.98, z)) * ss(0.03, 0.08, ax)
leg_f = leg_f * (1 - gun_f) * (1 - pack_f) * (1 - holster_f)
thigh, calf, foot = chain([(0.44, 1.00), (0.09, 0.56), (-0.05, 0.18)])
ball_f = (1 - ss(-0.16, -0.09, y)) * (1 - ss(0.06, 0.12, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2)
    add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7))
    add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)

add('spine_03', pack_f * band(z, 1.15, 1.65, 0.08) * 2.5)
add('spine_02', pack_f * band(z, 0.95, 1.30, 0.08) * 2.5)
add('pelvis', pack_f * (1 - ss(0.95, 1.10, z)) * 2.5)
add('spine_03', canister_f * 3.5)
add('spine_02', canister_f * (1 - ss(1.10, 1.20, z)) * 1.0)
add('lowerarm_l', tool_f * 3.5)
add('spine_02', vest_f * band(z, 1.00, 1.24, 0.08) * 2)
add('spine_03', vest_f * ss(1.18, 1.30, z) * 2)
add('pelvis', pouch_f * 3)
add('hand_r', gun_f * 3.5)
add('lowerarm_r', gun_f * ss(0.88, 1.02, z) * 0.4)
add('thigh_r', holster_f * 3)
add('pelvis', holster_f * ss(0.80, 0.90, z) * 0.8)

names = list(W.keys())
A = np.stack([np.broadcast_to(W[k], (n,)).astype(np.float32) if np.ndim(W[k]) == 0 else W[k].astype(np.float32) for k in names], axis=1)
A = np.maximum(A, 0)
damp = (1 - 0.85 * np.maximum(arm_f, leg_f)).astype(np.float32)
for i, k in enumerate(names):
    if k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01'):
        A[:, i] *= damp
tot = A.sum(1, keepdims=True)
zero = (tot[:, 0] <= 1e-6)
A[zero, names.index('pelvis')] = 1.0
tot = A.sum(1, keepdims=True)
A /= tot
idx = np.argpartition(-A, 4, axis=1)[:, :4]
mask = np.zeros_like(A, dtype=bool)
np.put_along_axis(mask, idx, True, axis=1)
A = np.where(mask, A, 0)
A /= np.maximum(A.sum(1, keepdims=True), 1e-6)
print('WEIGHTS bones used', {names[i]: int((A[:, i] > 0.01).sum()) for i in range(len(names)) if (A[:, i] > 0.01).any()}, flush=True)
print('SPECIAL gun', int((gun_f > 0.5).sum()), 'pack', int((pack_f > 0.5).sum()),
      'canister', int((canister_f > 0.5).sum()), 'tool', int((tool_f > 0.5).sum()),
      'holster', int((holster_f > 0.5).sum()), flush=True)

for i, name in enumerate(names):
    col = A[:, i]
    sel = np.where(col > 0.008)[0]
    if len(sel) == 0:
        continue
    grp = mesh.vertex_groups.new(name=name)
    q = np.round(col[sel] * 64).astype(int)
    for qv in np.unique(q):
        inds = sel[q == qv]
        grp.add(inds.tolist(), float(qv) / 64.0, 'REPLACE')
    print('GROUP', name, len(sel), flush=True)

mod = mesh.modifiers.new('Armature', 'ARMATURE')
mod.object = arm
mesh.parent = arm

os.makedirs(OUT, exist_ok=True)
blend_path = os.path.join(OUT, 'C-07-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('RIG_DONE bones', len(arm.data.bones), flush=True)
