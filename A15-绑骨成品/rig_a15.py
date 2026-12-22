# A-15 疾行体绑骨：复用 C-02/H-02 方法，按异变体形体适配（仍53骨口径）
# 身高1.76m（生产卡，精瘦佝偻/四肢拉长）；层切实测：肩z1.42 肘1.08 腕0.72 爪尖~0.38
# 髋0.90 膝0.48 踝0.12；臂中心x±0.33~0.38，腿中心x±0.10~0.15；前=-Y，背鳍/骨刺在+y
import bpy, os
import numpy as np
from mathutils import Matrix

SRC = '/tmp/a15/A-15_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb'
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/A15-绑骨成品')
TOTAL_H = 1.76

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'A-15_Runner'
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
arm.name = 'A-15_Armature_53'
print('BONES', len(arm.data.bones), [b.name for b in arm.data.bones], flush=True)

POS = {
 'Root': ((0, 0.02, 0), (0, 0.02, 0.92)),
 'pelvis': ((0, 0.02, 0.92), (0, 0.01, 1.00)),
 'spine_01': ((0, 0.01, 1.00), (0, 0.0, 1.09)),
 'spine_02': ((0, 0.0, 1.09), (0, -0.01, 1.18)),
 'spine_03': ((0, -0.01, 1.18), (0, -0.03, 1.40)),
 'neck_01': ((0, -0.03, 1.42), (0, -0.06, 1.52)),
 'head': ((0, -0.06, 1.52), (0, -0.08, 1.73)),
 'clavicle_l': ((0.02, -0.02, 1.40), (0.20, -0.02, 1.42)),
 'upperarm_l': ((0.20, -0.02, 1.42), (0.32, -0.03, 1.08)),
 'lowerarm_l': ((0.32, -0.03, 1.08), (0.38, -0.05, 0.72)),
 'hand_l': ((0.38, -0.05, 0.72), (0.40, -0.06, 0.52)),
 'clavicle_r': ((-0.02, -0.02, 1.40), (-0.20, -0.02, 1.42)),
 'upperarm_r': ((-0.20, -0.02, 1.42), (-0.32, -0.03, 1.08)),
 'lowerarm_r': ((-0.32, -0.03, 1.08), (-0.38, -0.05, 0.72)),
 'hand_r': ((-0.38, -0.05, 0.72), (-0.40, -0.06, 0.52)),
 'thigh_l': ((0.10, 0.01, 0.90), (0.13, -0.01, 0.48)),
 'calf_l': ((0.13, -0.01, 0.48), (0.15, 0.02, 0.12)),
 'foot_l': ((0.15, 0.02, 0.12), (0.16, -0.13, 0.03)),
 'ball_l': ((0.16, -0.13, 0.03), (0.16, -0.21, 0.02)),
 'thigh_r': ((-0.10, 0.01, 0.90), (-0.13, -0.01, 0.48)),
 'calf_r': ((-0.13, -0.01, 0.48), (-0.15, 0.02, 0.12)),
 'foot_r': ((-0.15, 0.02, 0.12), (-0.16, -0.13, 0.03)),
 'ball_r': ((-0.16, -0.13, 0.03), (-0.16, -0.21, 0.02)),
}
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.40
    fingers = {'index': -0.035, 'middle': -0.012, 'ring': 0.012, 'pinky': 0.034}
    for fname, off in fingers.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.06, 0.54), (x0, -0.07, 0.46))
        POS[f'{fname}_02_{side}'] = ((x0, -0.07, 0.46), (x0, -0.08, 0.40))
        POS[f'{fname}_03_{side}'] = ((x0, -0.08, 0.40), (x0, -0.09, 0.35))
    tx = hx - sx * 0.045
    POS[f'thumb_01_{side}'] = ((tx, -0.08, 0.62), (tx - sx * 0.015, -0.11, 0.54))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.015, -0.11, 0.54), (tx - sx * 0.02, -0.13, 0.48))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.02, -0.13, 0.48), (tx - sx * 0.025, -0.15, 0.43))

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

# 背鳍/肩背骨刺：靠后(+y)高处，归躯干/锁骨，不跟头不跟臂
fin_f = ss(0.10, 0.18, y) * ss(0.82, 0.95, z) * (1 - ss(0.30, 0.38, ax))
spike_f = ss(0.22, 0.30, ax) * ss(1.28, 1.40, z) * ss(-0.02, 0.06, y)

add('pelvis', band(z, 0.78, 1.02, 0.07))
add('spine_01', band(z, 0.94, 1.12, 0.05))
add('spine_02', band(z, 1.03, 1.21, 0.05))
add('spine_03', band(z, 1.13, 1.45, 0.06))
add('neck_01', band(z, 1.36, 1.56, 0.04) * (1 - fin_f))
add('head', ss(1.48, 1.58, z) * (1 - fin_f) * (1 - spike_f))
add('clavicle_l', band(z, 1.32, 1.50, 0.04) * ss(0.03, 0.11, x) * (1 - ss(0.22, 0.30, x)))
add('clavicle_r', band(z, 1.32, 1.50, 0.04) * ss(0.03, 0.11, -x) * (1 - ss(0.22, 0.30, -x)))

# 拉长双臂+巨爪：外侧带，排除背鳍/骨刺
# 分段阈值：低处(前臂/巨爪 ax>0.30)与高处(上臂 ax>0.20)分开，避免外侧大腿(ax~0.2,z<0.95)误入臂权重
arm_f = np.maximum(ss(0.24, 0.31, ax) * ss(0.30, 0.40, z) * (1 - ss(0.95, 1.05, z)),
                   ss(0.17, 0.24, ax) * ss(0.92, 1.02, z) * (1 - ss(1.46, 1.54, z)))
arm_f = arm_f * (1 - fin_f) * (1 - spike_f)

def chain(zones):
    ms = [band(z, lo, hi, 0.045) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6)
    return [m / tot for m in ms]

up, low, hand = chain([(1.02, 1.52), (0.66, 1.14), (0.30, 0.80)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2)
    add(f'lowerarm_{sfx}', f * low * 2)
    add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.52, 0.62, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))

leg_f = (1 - ss(0.88, 0.98, z)) * ss(0.015, 0.05, ax) * (1 - ss(0.20, 0.27, ax))
thigh, calf, foot = chain([(0.42, 0.98), (0.08, 0.54), (-0.05, 0.16)])
ball_f = (1 - ss(-0.15, -0.08, y)) * (1 - ss(0.05, 0.11, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2)
    add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7))
    add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)

add('spine_03', fin_f * band(z, 0.82, 1.38, 0.1) * 2)
add('clavicle_l', fin_f * side_l * ss(1.30, 1.45, z) * 2)
add('clavicle_r', fin_f * (~side_l) * ss(1.30, 1.45, z) * 2)
add('clavicle_l', spike_f * side_l * 3)
add('clavicle_r', spike_f * (~side_l) * 3)
add('spine_03', spike_f * 0.8)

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
blend_path = os.path.join(OUT, 'A-15-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('RIG_DONE bones', len(arm.data.bones), flush=True)
