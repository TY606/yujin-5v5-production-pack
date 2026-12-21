# C-02 狙击手绑骨：复用 H-02 方法（rig_h02.py），按 C-02 比例适配
# 身高口径：头盔顶≈1.80m（生产卡），含天线总高 1.84m；53 骨区域平滑权重
import bpy, os
import numpy as np
from mathutils import Matrix

SRC = '/tmp/c02/C-02_white_front_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb'
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C02-绑骨成品')
TOTAL_H = 1.84  # 含天线；头盔顶约 0.98*1.84≈1.80

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'C-02_Sniper'
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32)
mesh.data.vertices.foreach_get('co', co)
co = co.reshape(-1, 3).astype(np.float64)
M = np.array(mesh.matrix_world)
w = co @ M[:3, :3].T + M[:3, 3]
mn, mx = w.min(0), w.max(0)
s = TOTAL_H / (mx[2] - mn[2])
w = (w - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])) * s
mesh.matrix_world = Matrix.Identity(4)
mesh.data.vertices.foreach_set('co', w.astype(np.float32).ravel())
mesh.data.update()
print('MESH scaled bbox', w.min(0), w.max(0), 'verts', n, 'polys', len(mesh.data.polygons))

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=RIG)
arm = None
for o in list(bpy.data.objects):
    if o not in before:
        if o.type == 'ARMATURE':
            arm = o
        else:
            bpy.data.objects.remove(o, do_unlink=True)
arm.name = 'C-02_Armature_53'
print('BONES', len(arm.data.bones), [b.name for b in arm.data.bones])

# 骨位按 C-02 实测层切：肩 z1.47 肘1.16 腕0.90 髋0.97 膝0.52 踝0.11，前=-Y
POS = {
 'Root': ((0, 0, 0), (0, 0.01, 0.97)),
 'pelvis': ((0, 0, 0.97), (0, 0.01, 1.06)),
 'spine_01': ((0, 0.01, 1.06), (0, 0.01, 1.14)),
 'spine_02': ((0, 0.01, 1.14), (0, 0.0, 1.22)),
 'spine_03': ((0, 0.0, 1.22), (0, -0.01, 1.46)),
 'neck_01': ((0, -0.01, 1.50), (0, -0.02, 1.59)),
 'head': ((0, -0.02, 1.59), (0, -0.02, 1.78)),
 'clavicle_l': ((0.02, -0.01, 1.46), (0.20, -0.01, 1.48)),
 'upperarm_l': ((0.20, -0.01, 1.48), (0.27, 0.0, 1.16)),
 'lowerarm_l': ((0.27, 0.0, 1.16), (0.30, -0.03, 0.90)),
 'hand_l': ((0.30, -0.03, 0.90), (0.31, -0.04, 0.76)),
 'clavicle_r': ((-0.02, -0.01, 1.46), (-0.20, -0.01, 1.48)),
 'upperarm_r': ((-0.20, -0.01, 1.48), (-0.27, 0.0, 1.16)),
 'lowerarm_r': ((-0.27, 0.0, 1.16), (-0.30, -0.05, 0.90)),
 'hand_r': ((-0.30, -0.05, 0.90), (-0.31, -0.06, 0.76)),
 'thigh_l': ((0.10, 0, 0.96), (0.135, -0.01, 0.52)),
 'calf_l': ((0.135, -0.01, 0.52), (0.165, 0.01, 0.11)),
 'foot_l': ((0.165, 0.01, 0.11), (0.17, -0.14, 0.03)),
 'ball_l': ((0.17, -0.14, 0.03), (0.17, -0.23, 0.02)),
 'thigh_r': ((-0.10, 0, 0.96), (-0.135, -0.01, 0.52)),
 'calf_r': ((-0.135, -0.01, 0.52), (-0.165, 0.01, 0.11)),
 'foot_r': ((-0.165, 0.01, 0.11), (-0.17, -0.14, 0.03)),
 'ball_r': ((-0.17, -0.14, 0.03), (-0.17, -0.23, 0.02)),
}
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.31
    fingers = {'index': -0.030, 'middle': -0.010, 'ring': 0.010, 'pinky': 0.028}
    for fname, off in fingers.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.045, 0.78), (x0, -0.055, 0.73))
        POS[f'{fname}_02_{side}'] = ((x0, -0.055, 0.73), (x0, -0.065, 0.695))
        POS[f'{fname}_03_{side}'] = ((x0, -0.065, 0.695), (x0, -0.075, 0.665))
    tx = hx - sx * 0.035
    POS[f'thumb_01_{side}'] = ((tx, -0.06, 0.84), (tx - sx * 0.01, -0.09, 0.79))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.01, -0.09, 0.79), (tx - sx * 0.015, -0.11, 0.75))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.015, -0.11, 0.75), (tx - sx * 0.02, -0.125, 0.72))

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

add('pelvis', band(z, 0.84, 1.08, 0.07))
add('spine_01', band(z, 1.02, 1.17, 0.05))
add('spine_02', band(z, 1.11, 1.26, 0.05))
add('spine_03', band(z, 1.20, 1.50, 0.06))
add('neck_01', band(z, 1.46, 1.62, 0.04))
add('head', ss(1.55, 1.64, z))
add('clavicle_l', band(z, 1.40, 1.54, 0.04) * ss(0.03, 0.11, x) * (1 - ss(0.21, 0.28, x)))
add('clavicle_r', band(z, 1.40, 1.54, 0.04) * ss(0.03, 0.11, -x) * (1 - ss(0.21, 0.28, -x)))

# 双臂；拟态披肩（双侧外+靠后）不跟臂，归躯干/锁骨
arm_f = ss(0.20, 0.27, ax) * ss(0.64, 0.74, z) * (1 - ss(1.50, 1.58, z))
cape_f = ss(0.20, 0.28, ax) * ss(-0.03, 0.07, y) * band(z, 0.82, 1.54, 0.08)
arm_f = arm_f * (1 - cape_f)
# 天线（左肩后 x≈+0.23,y>0.06,z>1.30）归锁骨/躯干，不跟头不跟臂
ant_f = ss(0.17, 0.21, x) * (1 - ss(0.28, 0.32, x)) * ss(0.04, 0.09, y) * ss(1.28, 1.38, z)
arm_f = arm_f * (1 - ant_f)

def chain(zones):
    ms = [band(z, lo, hi, 0.045) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6)
    return [m / tot for m in ms]

up, low, hand = chain([(1.13, 1.56), (0.87, 1.21), (0.58, 0.95)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2)
    add(f'lowerarm_{sfx}', f * low * 2)
    add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.76, 0.84, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))

leg_f = (1 - ss(0.94, 1.04, z)) * ss(0.015, 0.06, ax)
thigh, calf, foot = chain([(0.48, 1.06), (0.09, 0.56), (-0.05, 0.17)])
ball_f = (1 - ss(-0.17, -0.09, y)) * (1 - ss(0.06, 0.12, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2)
    add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7))
    add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)

add('spine_03', cape_f * band(z, 0.82, 1.36, 0.1) * 2)
add('clavicle_l', cape_f * side_l * ss(1.30, 1.46, z) * 2)
add('clavicle_r', cape_f * (~side_l) * ss(1.30, 1.46, z) * 2)
add('clavicle_l', ant_f * 3)
add('spine_03', ant_f * 1.0)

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
print('WEIGHTS bones used', {names[i]: int((A[:, i] > 0.01).sum()) for i in range(len(names)) if (A[:, i] > 0.01).any()})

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
    print('GROUP', name, len(sel))

mod = mesh.modifiers.new('Armature', 'ARMATURE')
mod.object = arm
mesh.parent = arm

os.makedirs(OUT, exist_ok=True)
blend_path = os.path.join(OUT, 'C-02-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path))
print('RIG_DONE bones', len(arm.data.bones))
