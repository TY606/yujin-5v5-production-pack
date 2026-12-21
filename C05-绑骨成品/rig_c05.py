# C-05 重装兵绑骨：复用 H-02 方法（53骨区域平滑权重），按 C-05 魁梧体型/生产卡1.95m适配
# 融体轻机枪（右手垂持）刚性归 hand_r；双肩弹药箱归躯干；左腿挂手枪归 thigh_l
import bpy, os
import numpy as np
from mathutils import Matrix

SRC = os.path.expanduser('~/workspace/proactivity/yujin-characters/.c05-work/C-05_white_front_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb')
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C05-绑骨成品')
HEIGHT = 1.95

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'C-05_Heavy'
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32)
mesh.data.vertices.foreach_get('co', co)
co = co.reshape(-1, 3).astype(np.float64)
M = np.array(mesh.matrix_world)
w = co @ M[:3, :3].T + M[:3, 3]
mn, mx = w.min(0), w.max(0)
s = HEIGHT / (mx[2] - mn[2])
# x: bbox中心再右移0.045m对齐躯干/头中心（枪与左手外扩使bbox中心偏左，截面质心实测）
w = (w - np.array([(mn[0] + mx[0]) / 2 + 0.045 / s, (mn[1] + mx[1]) / 2, mn[2]])) * s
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
arm.name = 'C-05_Armature_53'
print('BONES', len(arm.data.bones), flush=True)

# front = -Y, character left = +X (gun on -X right hand)
POS = {
 'Root': ((0, 0, 0), (0, 0.01, 1.02)),
 'pelvis': ((0, 0, 1.02), (0, 0.01, 1.12)),
 'spine_01': ((0, 0.01, 1.12), (0, 0.01, 1.20)),
 'spine_02': ((0, 0.01, 1.20), (0, 0.0, 1.30)),
 'spine_03': ((0, 0.0, 1.30), (0, -0.01, 1.58)),
 'neck_01': ((0, -0.01, 1.60), (0, -0.02, 1.70)),
 'head': ((0, -0.02, 1.70), (0, -0.02, 1.92)),
 'clavicle_l': ((0.03, -0.01, 1.58), (0.28, -0.01, 1.59)),
 'upperarm_l': ((0.28, -0.01, 1.59), (0.39, 0.0, 1.26)),
 'lowerarm_l': ((0.39, 0.0, 1.26), (0.43, -0.02, 1.00)),
 'hand_l': ((0.43, -0.02, 1.00), (0.44, -0.03, 0.82)),
 'clavicle_r': ((-0.03, -0.01, 1.58), (-0.28, -0.01, 1.59)),
 'upperarm_r': ((-0.28, -0.01, 1.59), (-0.39, 0.0, 1.26)),
 'lowerarm_r': ((-0.39, 0.0, 1.26), (-0.43, -0.02, 1.00)),
 'hand_r': ((-0.43, -0.02, 1.00), (-0.44, -0.03, 0.82)),
 'thigh_l': ((0.15, 0, 1.03), (0.26, -0.01, 0.58)),
 'calf_l': ((0.26, -0.01, 0.58), (0.27, 0.01, 0.14)),
 'foot_l': ((0.27, 0.01, 0.14), (0.27, -0.16, 0.04)),
 'ball_l': ((0.27, -0.16, 0.04), (0.27, -0.26, 0.03)),
 'thigh_r': ((-0.15, 0, 1.03), (-0.27, -0.01, 0.58)),
 'calf_r': ((-0.27, -0.01, 0.58), (-0.29, 0.01, 0.14)),
 'foot_r': ((-0.29, 0.01, 0.14), (-0.29, -0.16, 0.04)),
 'ball_r': ((-0.29, -0.16, 0.04), (-0.29, -0.26, 0.03)),
}
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.44
    fingers = {'index': -0.035, 'middle': -0.012, 'ring': 0.012, 'pinky': 0.033}
    for fname, off in fingers.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.035, 0.85), (x0, -0.045, 0.795))
        POS[f'{fname}_02_{side}'] = ((x0, -0.045, 0.795), (x0, -0.055, 0.755))
        POS[f'{fname}_03_{side}'] = ((x0, -0.055, 0.755), (x0, -0.065, 0.72))
    tx = hx - sx * 0.04
    POS[f'thumb_01_{side}'] = ((tx, -0.05, 0.92), (tx - sx * 0.01, -0.085, 0.86))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.01, -0.085, 0.86), (tx - sx * 0.015, -0.105, 0.815))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.015, -0.105, 0.815), (tx - sx * 0.02, -0.12, 0.78))

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name, (h, t) in POS.items():
    b = arm.data.edit_bones[name]
    b.head = h; b.tail = t
    b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

x, y, z = w[:, 0], w[:, 1], w[:, 2]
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

add('pelvis', band(z, 0.88, 1.14, 0.07))
add('spine_01', band(z, 1.06, 1.24, 0.05))
add('spine_02', band(z, 1.16, 1.36, 0.05))
add('spine_03', band(z, 1.28, 1.64, 0.06))
add('neck_01', band(z, 1.56, 1.72, 0.04))
add('head', ss(1.64, 1.74, z))
add('clavicle_l', band(z, 1.50, 1.66, 0.04) * ss(0.04, 0.12, x) * (1 - ss(0.28, 0.36, x)))
add('clavicle_r', band(z, 1.50, 1.66, 0.04) * ss(0.04, 0.12, -x) * (1 - ss(0.28, 0.36, -x)))

# special rigid-ish regions
backbox_f = ss(0.10, 0.18, y) * band(z, 1.36, 1.82, 0.06) * ss(0.06, 0.14, ax) * (1 - ss(0.36, 0.44, ax))
pouch_f = (1 - ss(-0.22, -0.13, y)) * band(z, 1.06, 1.50, 0.05) * (1 - ss(0.30, 0.37, ax))
gun_f = ss(0.355, 0.40, -x) * (1 - ss(1.04, 1.12, z))          # LMG body+ammo box, right outer
gun_f = np.maximum(gun_f, ss(0.42, 0.47, -x) * (1 - ss(0.72, 0.80, z)))  # ammo box far outer low
holster_f = ss(0.335, 0.385, x) * band(z, 0.66, 1.04, 0.05)    # left thigh pistol/holster
belt_f = ss(0.27, 0.34, ax) * band(z, 0.97, 1.17, 0.04) * (1 - gun_f) * (1 - holster_f)

arm_f = ss(0.255, 0.325, ax) * ss(0.68, 0.78, z) * (1 - ss(1.62, 1.70, z))
arm_f = arm_f * (1 - backbox_f) * (1 - pouch_f) * (1 - belt_f)
arm_f = np.where(side_l, arm_f * (1 - holster_f), arm_f * (1 - gun_f))

def chain(zones):
    ms = [band(z, lo, hi, 0.05) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6)
    return [m / tot for m in ms]

up, low, hand = chain([(1.20, 1.68), (0.94, 1.32), (0.70, 1.04)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2)
    add(f'lowerarm_{sfx}', f * low * 2)
    add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.84, 0.92, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))

leg_f = (1 - ss(0.98, 1.08, z)) * ss(0.03, 0.08, ax)
leg_f = leg_f * (1 - gun_f)
thigh, calf, foot = chain([(0.52, 1.10), (0.10, 0.62), (-0.05, 0.20)])
ball_f = (1 - ss(-0.18, -0.10, y)) * (1 - ss(0.07, 0.13, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2)
    add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7))
    add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)

add('spine_03', backbox_f * 2.5)
add('clavicle_l', backbox_f * side_l * ss(1.58, 1.70, z))
add('clavicle_r', backbox_f * (~side_l) * ss(1.58, 1.70, z))
add('spine_02', pouch_f * band(z, 1.06, 1.34, 0.08) * 2)
add('spine_03', pouch_f * ss(1.28, 1.40, z) * 2)
add('pelvis', belt_f * 2.5)
add('hand_r', gun_f * 3.5)
add('lowerarm_r', gun_f * ss(0.88, 1.02, z) * 0.4)
add('thigh_l', holster_f * 3)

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
print('SPECIAL gun verts', int((gun_f > 0.5).sum()), 'backbox', int((backbox_f > 0.5).sum()),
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
blend_path = os.path.join(OUT, 'C-05-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('RIG_DONE bones', len(arm.data.bones), flush=True)
