# Rig: 53 bones, regional smooth weights (H-02/C-07 method). Usage: blender -b --python rig.py -- CODE
import bpy, os, sys
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CHARS, outdir, workdir

CODE = sys.argv[sys.argv.index('--') + 1]
CFG = CHARS[CODE]; HEIGHT = CFG['height']; XS = CFG['xscale']
SRC = os.path.join(workdir(CODE), f'{CODE}_white_front_TRELLIS2_1536cascade_steps30_tex4096_decim2M.glb')
RIG = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
OUT = outdir(CODE); os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = f"{CODE}_{CFG['en']}"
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
        if o.type == 'ARMATURE': arm = o
        else: bpy.data.objects.remove(o, do_unlink=True)
arm.name = f'{CODE}_Armature_53'
print('BONES', len(arm.data.bones), flush=True)

# front=-Y, character left=+X. POS in 1.74m reference, x scaled by body width factor
POS = {
 'Root': ((0, 0, 0), (0, 0.01, 0.92)), 'pelvis': ((0, 0, 0.92), (0, 0.01, 1.01)),
 'spine_01': ((0, 0.01, 1.01), (0, 0.01, 1.09)), 'spine_02': ((0, 0.01, 1.09), (0, 0.0, 1.18)),
 'spine_03': ((0, 0.0, 1.18), (0, -0.01, 1.42)), 'neck_01': ((0, -0.01, 1.44), (0, -0.02, 1.53)),
 'head': ((0, -0.02, 1.53), (0, -0.02, 1.71)),
 'clavicle_l': ((0.03, -0.01, 1.42), (0.20, -0.01, 1.41)),
 'upperarm_l': ((0.20, -0.01, 1.41), (0.255, 0.0, 1.13)),
 'lowerarm_l': ((0.255, 0.0, 1.13), (0.295, -0.02, 0.87)),
 'hand_l': ((0.295, -0.02, 0.87), (0.31, -0.03, 0.70)),
 'clavicle_r': ((-0.03, -0.01, 1.42), (-0.20, -0.01, 1.41)),
 'upperarm_r': ((-0.20, -0.01, 1.41), (-0.255, 0.0, 1.13)),
 'lowerarm_r': ((-0.255, 0.0, 1.13), (-0.295, -0.02, 0.87)),
 'hand_r': ((-0.295, -0.02, 0.87), (-0.31, -0.03, 0.70)),
 'thigh_l': ((0.10, 0, 0.92), (0.145, -0.01, 0.50)), 'calf_l': ((0.145, -0.01, 0.50), (0.165, 0.01, 0.13)),
 'foot_l': ((0.165, 0.01, 0.13), (0.165, -0.14, 0.04)), 'ball_l': ((0.165, -0.14, 0.04), (0.165, -0.23, 0.03)),
 'thigh_r': ((-0.10, 0, 0.92), (-0.145, -0.01, 0.50)), 'calf_r': ((-0.145, -0.01, 0.50), (-0.165, 0.01, 0.13)),
 'foot_r': ((-0.165, 0.01, 0.13), (-0.165, -0.14, 0.04)), 'ball_r': ((-0.165, -0.14, 0.04), (-0.165, -0.23, 0.03)),
}
if CODE == 'F3-01':  # hunched: head/neck lowered+forward, arms longer (claw side lower)
    POS['neck_01'] = ((0, -0.03, 1.40), (0, -0.05, 1.48))
    POS['head'] = ((0, -0.05, 1.48), (0, -0.07, 1.66))
    POS['spine_03'] = ((0, 0.0, 1.18), (0, -0.03, 1.40))
for side, sx in (('l', 1), ('r', -1)):
    hx = sx * 0.31
    for fname, off in {'index': -0.030, 'middle': -0.010, 'ring': 0.010, 'pinky': 0.028}.items():
        x0 = hx + sx * off
        POS[f'{fname}_01_{side}'] = ((x0, -0.035, 0.73), (x0, -0.045, 0.68))
        POS[f'{fname}_02_{side}'] = ((x0, -0.045, 0.68), (x0, -0.055, 0.645))
        POS[f'{fname}_03_{side}'] = ((x0, -0.055, 0.645), (x0, -0.065, 0.615))
    tx = hx - sx * 0.035
    POS[f'thumb_01_{side}'] = ((tx, -0.05, 0.80), (tx - sx * 0.01, -0.08, 0.75))
    POS[f'thumb_02_{side}'] = ((tx - sx * 0.01, -0.08, 0.75), (tx - sx * 0.015, -0.10, 0.71))
    POS[f'thumb_03_{side}'] = ((tx - sx * 0.015, -0.10, 0.71), (tx - sx * 0.02, -0.11, 0.68))
ZS = HEIGHT / 1.74
POS = {k: ((h[0]*XS*ZS, h[1]*ZS, h[2]*ZS), (t[0]*XS*ZS, t[1]*ZS, t[2]*ZS)) for k, (h, t) in POS.items()}
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name, (h, t) in POS.items():
    b = arm.data.edit_bones[name]; b.head = h; b.tail = t; b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

x, y, z = w[:, 0] / ZS, w[:, 1] / ZS, w[:, 2] / ZS
ax = np.abs(x); side_l = x >= 0
def ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def band(v, lo, hi, feather=0.06):
    return ss(lo - feather, lo + feather, v) * (1 - ss(hi - feather, hi + feather, v))

W = {}
def add(name, weight): W[name] = W.get(name, 0) + weight
add('pelvis', band(z, 0.78, 1.03, 0.07)); add('spine_01', band(z, 0.96, 1.14, 0.05))
add('spine_02', band(z, 1.06, 1.25, 0.05)); add('spine_03', band(z, 1.17, 1.48, 0.06))
add('neck_01', band(z, 1.40, 1.56, 0.04)); add('head', ss(1.48, 1.58, z))
add('clavicle_l', band(z, 1.34, 1.50, 0.04) * ss(0.04, 0.12, x) * (1 - ss(0.20, 0.28, x)))
add('clavicle_r', band(z, 1.34, 1.50, 0.04) * ss(0.04, 0.12, -x) * (1 - ss(0.20, 0.28, -x)))

# ---- per-character fused specials: name -> (factor, [(bone,mult)], exclude_from_limbs)
SPECIALS = {}
if CODE == 'F1-01':
    gun = ss(0.265, 0.31, x) * (1 - ss(1.00, 1.08, z))                       # rifle fused left hand (+X viewer right)
    holster = ss(0.20, 0.25, -x) * (1 - ss(0.29, 0.33, -x)) * band(z, 0.52, 0.92, 0.04) * (1 - ss(-0.10, -0.02, y))
    pack = ss(0.15, 0.22, y) * band(z, 0.85, 1.55, 0.08)
    vest = (1 - ss(-0.20, -0.12, y)) * band(z, 1.00, 1.44, 0.05) * (1 - ss(0.22, 0.29, ax))
    pouch = ss(0.19, 0.26, ax) * band(z, 0.80, 1.04, 0.04) * (1 - gun)
    SPECIALS = {'gun_l': (gun, [('hand_l', 3.5), ('lowerarm_l', 0.4)], True),
                'holster_r': (holster, [('thigh_r', 3.0), ('pelvis', 0.8)], True),
                'pack': (pack, [('spine_03', 2.5), ('spine_02', 1.5)], True),
                'vest': (vest, [('spine_03', 2.0), ('spine_02', 1.0)], False),
                'pouch': (pouch, [('pelvis', 3.0)], True)}
elif CODE == 'F3-01':
    claw = ss(0.185, 0.23, x) * (1 - ss(0.98, 1.08, z))                      # giant claw left forearm+hand
    coat = band(z, 0.48, 1.02, 0.06) * ss(0.13, 0.19, ax) * (1 - claw) * (1 - ss(0.24, 0.30, ax) * (1 - ss(0.85, 0.95, z)))
    horns = band(z, 1.32, 1.58, 0.04) * ss(0.15, 0.21, ax)                   # shoulder bone horns
    SPECIALS = {'claw_l': (claw, [('hand_l', 2.2), ('lowerarm_l', 1.6)], True),
                'coat': (coat, [('pelvis', 2.2), ('thigh_l', 0.5), ('thigh_r', 0.5)], True),
                'horns': (horns, [('spine_03', 2.5), ('clavicle_l', 0.6), ('clavicle_r', 0.6)], True)}
elif CODE == 'N-01':
    wrench = ss(0.09, 0.14, -x) * (1 - ss(0.20, 0.25, -x)) * band(z, 0.58, 0.94, 0.04) * (1 - ss(-0.13, -0.06, y))
    tools = ss(0.235, 0.28, x) * band(z, 0.50, 0.98, 0.04)                   # pliers/screwdriver hanging left side
    glove_tuck = ss(0.04, 0.09, x) * (1 - ss(0.18, 0.23, x)) * band(z, 0.74, 1.00, 0.04) * (1 - ss(-0.14, -0.07, y))
    pouch = ss(0.21, 0.27, ax) * band(z, 0.78, 1.06, 0.04) * (1 - tools)
    vest = (1 - ss(-0.21, -0.13, y)) * band(z, 1.00, 1.46, 0.05) * (1 - ss(0.24, 0.31, ax))
    SPECIALS = {'wrench': (wrench, [('pelvis', 3.2)], True),
                'tools_l': (tools, [('pelvis', 3.2)], True),
                'glove_tuck': (glove_tuck, [('pelvis', 3.0)], True),
                'pouch': (pouch, [('pelvis', 3.0)], True),
                'vest': (vest, [('spine_03', 2.0), ('spine_02', 1.0)], False)}
elif CODE == 'N-02':
    tablet = ss(0.235, 0.27, -x) * band(z, 0.50, 0.92, 0.04)                 # tablet fused right hand (-X viewer left)
    coat = band(z, 0.40, 1.06, 0.06) * ss(0.125, 0.18, ax) * (1 - tablet)
    ponytail = ss(0.07, 0.12, y) * band(z, 1.20, 1.62, 0.05) * (1 - ss(0.10, 0.16, ax))
    SPECIALS = {'tablet_r': (tablet, [('hand_r', 3.5), ('lowerarm_r', 0.4)], True),
                'coat': (coat, [('pelvis', 2.2), ('thigh_l', 0.5), ('thigh_r', 0.5)], True),
                'ponytail': (ponytail, [('head', 2.5), ('neck_01', 1.0)], True)}

arm_f = ss(0.185*XS, 0.25*XS, ax) * ss(0.58, 0.68, z) * (1 - ss(1.46, 1.54, z))
leg_f = (1 - ss(0.88, 0.98, z)) * ss(0.03, 0.08, ax)
for nm, (f, assigns, excl) in SPECIALS.items():
    print('SPECIAL', nm, int((f > 0.5).sum()), flush=True)
    if excl:
        arm_f = arm_f * (1 - f); leg_f = leg_f * (1 - f)
    for bone, mult in assigns:
        add(bone, f * mult)

def chain(zones):
    ms = [band(z, lo, hi, 0.05) for lo, hi in zones]
    tot = np.maximum(sum(ms), 1e-6); return [m / tot for m in ms]
up, low, hand = chain([(1.08, 1.52), (0.82, 1.20), (0.58, 0.94)])
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = arm_f * smask
    add(f'upperarm_{sfx}', f * up * 2); add(f'lowerarm_{sfx}', f * low * 2); add(f'hand_{sfx}', f * hand * 2)
    distal = f * (1 - ss(0.72, 0.80, z))
    add(f'middle_01_{sfx}', distal * 0.5)
    add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
    add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))
thigh, calf, foot = chain([(0.44, 1.00), (0.09, 0.56), (-0.05, 0.18)])
ball_f = (1 - ss(-0.16, -0.09, y)) * (1 - ss(0.06, 0.12, z))
for sfx, smask in (('l', side_l), ('r', ~side_l)):
    f = leg_f * smask
    add(f'thigh_{sfx}', f * thigh * 2); add(f'calf_{sfx}', f * calf * 2)
    add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7)); add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)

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
print('WEIGHTS bones used', {names[i]: int((A[:, i] > 0.01).sum()) for i in range(len(names)) if (A[:, i] > 0.01).any()}, flush=True)
for i, name in enumerate(names):
    col = A[:, i]; sel = np.where(col > 0.008)[0]
    if len(sel) == 0: continue
    grp = mesh.vertex_groups.new(name=name)
    q = np.round(col[sel] * 64).astype(int)
    for qv in np.unique(q):
        grp.add(sel[q == qv].tolist(), float(qv) / 64.0, 'REPLACE')
    print('GROUP', name, len(sel), flush=True)
mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
mesh.parent = arm
blend_path = os.path.join(OUT, f'{CODE}-绑骨成品.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('SAVED', blend_path, os.path.getsize(blend_path), flush=True)
print('RIG_DONE bones', len(arm.data.bones), flush=True)
