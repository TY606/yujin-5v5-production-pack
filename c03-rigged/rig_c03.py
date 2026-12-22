import bpy, os
import numpy as np
from mathutils import Matrix

SRC = '/tmp/c03/C-03_white_front_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb'
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C03-绑骨成品')
HEIGHT = 1.76  # production card C-03

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'C-03_Medic'
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
co = co.reshape(-1, 3).astype(np.float64)
M = np.array(mesh.matrix_world)
w = co @ M[:3, :3].T + M[:3, 3]
mn, mx = w.min(0), w.max(0)
s = HEIGHT / (mx[2] - mn[2])
# center x by bbox; y: body axis offset (backpack/pouches inflate bbox) -> shift so axis ~0
w = (w - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2 - 0.055 / s, mn[2]])) * s
mesh.matrix_world = Matrix.Identity(4)
mesh.data.vertices.foreach_set('co', w.astype(np.float32).ravel())
mesh.data.update()
print('MESH scaled bbox', w.min(0), w.max(0), 'verts', n, 'polys', len(mesh.data.polygons))

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=RIG)
arm = None
for o in list(bpy.data.objects):
    if o not in before:
        if o.type == 'ARMATURE': arm = o
        else: bpy.data.objects.remove(o, do_unlink=True)
arm.name = 'C-03_Armature_53'
print('BONES', len(arm.data.bones), [b.name for b in arm.data.bones])

# front = -Y, character left = +X; arms down along body, legs apart
POS = {
 'Root': ((0, 0, 0), (0, 0.01, 0.95)),
 'pelvis': ((0, 0, 0.95), (0, 0.01, 1.04)),
 'spine_01': ((0, 0.01, 1.04), (0, 0.01, 1.11)),
 'spine_02': ((0, 0.01, 1.11), (0, 0.0, 1.18)),
 'spine_03': ((0, 0.0, 1.18), (0, -0.01, 1.43)),
 'neck_01': ((0, -0.01, 1.47), (0, -0.02, 1.56)),
 'head': ((0, -0.02, 1.56), (0, -0.02, 1.73)),
 'clavicle_l': ((0.02, -0.01, 1.43), (0.19, -0.01, 1.45)),
 'upperarm_l': ((0.19, -0.01, 1.45), (0.265, 0.0, 1.16)),
 'lowerarm_l': ((0.265, 0.0, 1.16), (0.285, -0.02, 0.90)),
 'hand_l': ((0.285, -0.02, 0.90), (0.29, -0.03, 0.75)),
 'clavicle_r': ((-0.02, -0.01, 1.43), (-0.19, -0.01, 1.45)),
 'upperarm_r': ((-0.19, -0.01, 1.45), (-0.265, 0.0, 1.16)),
 'lowerarm_r': ((-0.265, 0.0, 1.16), (-0.285, -0.03, 0.90)),
 'hand_r': ((-0.285, -0.03, 0.90), (-0.29, -0.04, 0.75)),
 'thigh_l': ((0.10, 0, 0.94), (0.155, -0.01, 0.51)),
 'calf_l': ((0.155, -0.01, 0.51), (0.175, 0.01, 0.10)),
 'foot_l': ((0.175, 0.01, 0.10), (0.175, -0.13, 0.03)),
 'ball_l': ((0.175, -0.13, 0.03), (0.175, -0.22, 0.02)),
 'thigh_r': ((-0.10, 0, 0.94), (-0.155, -0.01, 0.51)),
 'calf_r': ((-0.155, -0.01, 0.51), (-0.175, 0.01, 0.10)),
 'foot_r': ((-0.175, 0.01, 0.10), (-0.175, -0.13, 0.03)),
 'ball_r': ((-0.175, -0.13, 0.03), (-0.175, -0.22, 0.02)),
}
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.29
    for fname, off in {'index': -0.030, 'middle': -0.010, 'ring': 0.010, 'pinky': 0.028}.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.035, 0.77), (x0, -0.045, 0.72))
        POS[f'{fname}_02_{side}'] = ((x0, -0.045, 0.72), (x0, -0.055, 0.685))
        POS[f'{fname}_03_{side}'] = ((x0, -0.055, 0.685), (x0, -0.065, 0.655))
    tx = hx - sx * 0.035
    POS[f'thumb_01_{side}'] = ((tx, -0.05, 0.84), (tx - sx * 0.01, -0.08, 0.79))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.01, -0.08, 0.79), (tx - sx * 0.015, -0.10, 0.75))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.015, -0.10, 0.75), (tx - sx * 0.02, -0.115, 0.72))

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name, (h, t) in POS.items():
    b = arm.data.edit_bones[name]; b.head = h; b.tail = t; b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

x, y, z = w[:, 0], w[:, 1], w[:, 2]
ax = np.abs(x); side_l = x >= 0
def ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def band(v, lo, hi, feather=0.06):
    return ss(lo - feather, lo + feather, v) * (1 - ss(hi - feather, hi + feather, v))
W = {}
def add(name, weight): W[name] = W.get(name, 0) + weight

add('pelvis', band(z, 0.82, 1.06, 0.07))
add('spine_01', band(z, 1.00, 1.14, 0.05))
add('spine_02', band(z, 1.08, 1.22, 0.05))
add('spine_03', band(z, 1.16, 1.47, 0.06))
add('neck_01', band(z, 1.43, 1.58, 0.04))
add('head', ss(1.51, 1.59, z))
add('clavicle_l', band(z, 1.37, 1.51, 0.04) * ss(0.03, 0.10, x) * (1 - ss(0.20, 0.26, x)))
add('clavicle_r', band(z, 1.37, 1.51, 0.04) * ss(0.03, 0.10, -x) * (1 - ss(0.20, 0.26, -x)))

# torso gear that must NOT follow arms: backpack (back), chest pouches/radio (front)
backpack_f = ss(0.10, 0.18, y) * band(z, 0.88, 1.54, 0.08) * (1 - ss(0.24, 0.30, ax))
chest_f = ss(0.14, 0.20, -y) * band(z, 0.98, 1.50, 0.08) * (1 - ss(0.20, 0.26, ax))
# thigh holster/pouch (front-outer, below hand) must follow thigh, not hand
holster_f = ss(0.22, 0.27, ax) * band(z, 0.66, 1.00, 0.06) * ss(0.04, 0.10, -y)

arm_f = ss(0.19, 0.25, ax) * ss(0.60, 0.70, z) * (1 - ss(1.47, 1.55, z))
arm_f = arm_f * (1 - backpack_f) * (1 - chest_f) * (1 - holster_f)

def chain(zones):
    ms = [band(z, lo, hi, 0.045) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6)
    return [m / tot for m in ms]

up, low, hand = chain([(1.12, 1.53), (0.86, 1.20), (0.56, 0.94)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2)
    add(f'lowerarm_{sfx}', f * low * 2)
    add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.76, 0.84, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))
# forearm device (character left, outer) rigid-ish to lowerarm_l
device_f = ss(0.29, 0.33, x) * band(z, 0.90, 1.12, 0.05)
add('lowerarm_l', device_f * 3)

leg_f = (1 - ss(0.92, 1.02, z)) * ss(0.015, 0.06, ax)
thigh, calf, foot = chain([(0.47, 1.04), (0.08, 0.55), (-0.05, 0.16)])
ball_f = (1 - ss(-0.16, -0.08, y)) * (1 - ss(0.06, 0.12, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2)
    add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7))
    add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)
    add(f'thigh_{sfx}', holster_f * smask * 3)

add('spine_03', backpack_f * band(z, 0.88, 1.34, 0.1) * 2)
add('spine_02', backpack_f * band(z, 0.88, 1.10, 0.08) * 1.5)
add('clavicle_l', backpack_f * ss(1.30, 1.45, z) * ss(0.0, 0.1, x) * 1.5)
add('clavicle_r', backpack_f * ss(1.30, 1.45, z) * ss(0.0, 0.1, -x) * 1.5)
add('spine_03', chest_f * 2)

names = list(W.keys())
A = np.stack([np.broadcast_to(W[k], (n,)).astype(np.float32) if np.ndim(W[k]) == 0 else W[k].astype(np.float32) for k in names], axis=1)
A = np.maximum(A, 0)
damp = (1 - 0.85 * np.maximum(arm_f, leg_f)).astype(np.float32)
for i, k in enumerate(names):
    if k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01'):
        A[:, i] *= damp
tot = A.sum(1, keepdims=True)
A[tot[:, 0] <= 1e-6, names.index('pelvis')] = 1.0
A /= A.sum(1, keepdims=True)
idx = np.argpartition(-A, 4, axis=1)[:, :4]
mask = np.zeros_like(A, dtype=bool); np.put_along_axis(mask, idx, True, axis=1)
A = np.where(mask, A, 0); A /= np.maximum(A.sum(1, keepdims=True), 1e-6)
print('WEIGHTS bones used', {names[i]: int((A[:, i] > 0.01).sum()) for i in range(len(names)) if (A[:, i] > 0.01).any()})
for i, name in enumerate(names):
    col = A[:, i]; sel = np.where(col > 0.008)[0]
    if len(sel) == 0: continue
    grp = mesh.vertex_groups.new(name=name)
    q = np.round(col[sel] * 64).astype(int)
    for qv in np.unique(q):
        grp.add(sel[q == qv].tolist(), float(qv) / 64.0, 'REPLACE')
    print('GROUP', name, len(sel))
mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
mesh.parent = arm
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'C-03-绑骨成品.blend'))
print('SAVED blend')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'C-03-绑骨成品.glb'), export_format='GLB',
                          export_apply=False, export_def_bones=False, export_skins=True)
print('RIG_DONE bones', len(arm.data.bones))
