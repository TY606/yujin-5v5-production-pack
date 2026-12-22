# 四人绑骨流水线: 复用 C-07/H-02 方法(53骨区域平滑权重/顶点色xPBR 2048源/2400x3000分4条渲染)
# 用法: blender -b --python pipeline.py -- <CODE> <rig|finalize|export|render> [front|pose|topo]
import bpy, os, sys, json, shutil, math
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
CODE, STAGE = argv[0], argv[1]
MODE = argv[2] if len(argv) > 2 else ''
ROOT = os.path.expanduser('~/workspace/proactivity/yujin-characters')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
RIGSRC = os.path.expanduser('~/workspace/tools-3d/mpfb-male/MaleBase-rigged.glb')
SHORT = CODE.replace('-', '')
WORK = os.path.join(ROOT, f'.work-{SHORT.lower()}')
BLEND_OUT = os.path.join(ROOT, f'{SHORT}-绑骨成品', f'{CODE}-绑骨成品.blend')
PKG = os.path.join(ROOT, f'{SHORT}-绑骨成品')
os.makedirs(WORK, exist_ok=True); os.makedirs(PKG, exist_ok=True)
BLEND = os.path.join(WORK, f'{CODE}-绑骨成品.blend')
GLB = os.path.join(WORK, f'{CODE}-绑骨成品.glb')
SRC = os.path.join(WORK, 'src.glb')

CFG = {
 'P-04': dict(name='女捏脸头模基底', mesh='P-04_HeadBase', height=1.72, bust=True, bust_h=0.52,
   bones=dict(sh=0.155, el=0.185, wr=0.21, ha=0.225, hip=0.085, knee=0.11, ank=0.125),
   arm=(0.13, 0.18), ortho=0.68, camz=1.46),
}[CODE]
ZS = CFG['height'] / 1.74

def ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
def band(v, lo, hi, feather=0.06):
    return ss(lo - feather, lo + feather, v) * (1 - ss(hi - feather, hi + feather, v))

# ---------------- rig ----------------
def do_rig():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
    mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    mesh.name = CFG['mesh']
    n = len(mesh.data.vertices)
    co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3).astype(np.float64)
    M = np.array(mesh.matrix_world)
    w = co @ M[:3, :3].T + M[:3, 3]
    mn, mx = w.min(0), w.max(0)
    target_h = CFG.get('bust_h', CFG['height'])
    s = target_h / (mx[2] - mn[2])
    zoff = (CFG['height'] - target_h) if CFG['bust'] else 0.0
    w = (w - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])) * s
    w[:, 2] += zoff
    mesh.matrix_world = Matrix.Identity(4)
    mesh.data.vertices.foreach_set('co', w.astype(np.float32).ravel())
    mesh.data.update()
    print('MESH bbox', w.min(0), w.max(0), 'verts', n, 'polys', len(mesh.data.polygons), flush=True)
    json.dump(dict(verts=int(n), polys=int(len(mesh.data.polygons)),
                   bbox_min=w.min(0).tolist(), bbox_max=w.max(0).tolist()),
              open(os.path.join(WORK, 'stats.json'), 'w'))

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=RIGSRC)
    arm = None
    for o in list(bpy.data.objects):
        if o not in before:
            if o.type == 'ARMATURE': arm = o
            else: bpy.data.objects.remove(o, do_unlink=True)
    arm.name = f'{CODE}_Armature_53'
    print('BONES', len(arm.data.bones), flush=True)
    B = CFG['bones']
    POS = {
     'Root': ((0, 0, 0), (0, 0.01, 0.92)), 'pelvis': ((0, 0, 0.92), (0, 0.01, 1.01)),
     'spine_01': ((0, 0.01, 1.01), (0, 0.01, 1.09)), 'spine_02': ((0, 0.01, 1.09), (0, 0.0, 1.18)),
     'spine_03': ((0, 0.0, 1.18), (0, -0.01, 1.42)), 'neck_01': ((0, -0.01, 1.44), (0, -0.02, 1.53)),
     'head': ((0, -0.02, 1.53), (0, -0.02, 1.71)),
    }
    for sfx, sx in (('l', 1), ('r', -1)):
        POS[f'clavicle_{sfx}'] = ((sx * 0.03, -0.01, 1.42), (sx * B['sh'], -0.01, 1.41))
        POS[f'upperarm_{sfx}'] = ((sx * B['sh'], -0.01, 1.41), (sx * B['el'], 0.0, 1.13))
        POS[f'lowerarm_{sfx}'] = ((sx * B['el'], 0.0, 1.13), (sx * B['wr'], -0.02, 0.87))
        POS[f'hand_{sfx}'] = ((sx * B['wr'], -0.02, 0.87), (sx * B['ha'], -0.03, 0.70))
        POS[f'thigh_{sfx}'] = ((sx * B['hip'], 0, 0.92), (sx * B['knee'], -0.01, 0.50))
        POS[f'calf_{sfx}'] = ((sx * B['knee'], -0.01, 0.50), (sx * B['ank'], 0.01, 0.13))
        POS[f'foot_{sfx}'] = ((sx * B['ank'], 0.01, 0.13), (sx * B['ank'], -0.14, 0.04))
        POS[f'ball_{sfx}'] = ((sx * B['ank'], -0.14, 0.04), (sx * B['ank'], -0.23, 0.03))
        hx = sx * B['ha']
        for fname, off in {'index': -0.030, 'middle': -0.010, 'ring': 0.010, 'pinky': 0.028}.items():
            x0 = hx + sx * off
            POS[f'{fname}_01_{sfx}'] = ((x0, -0.035, 0.73), (x0, -0.045, 0.68))
            POS[f'{fname}_02_{sfx}'] = ((x0, -0.045, 0.68), (x0, -0.055, 0.645))
            POS[f'{fname}_03_{sfx}'] = ((x0, -0.055, 0.645), (x0, -0.065, 0.615))
        tx = hx - sx * 0.035
        POS[f'thumb_01_{sfx}'] = ((tx, -0.05, 0.80), (tx - sx * 0.01, -0.08, 0.75))
        POS[f'thumb_02_{sfx}'] = ((tx - sx * 0.01, -0.08, 0.75), (tx - sx * 0.015, -0.10, 0.71))
        POS[f'thumb_03_{sfx}'] = ((tx - sx * 0.015, -0.10, 0.71), (tx - sx * 0.02, -0.11, 0.68))
    POS = {k: (tuple(c * ZS for c in h), tuple(c * ZS for c in t)) for k, (h, t) in POS.items()}
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for name, (h, t) in POS.items():
        b = arm.data.edit_bones[name]; b.head = h; b.tail = t; b.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')

    # weights in 1.74 reference space
    x, y, z = w[:, 0] / ZS, w[:, 1] / ZS, w[:, 2] / ZS
    ax = np.abs(x); side_l = x >= 0
    W = {}
    def add(name, weight): W[name] = W.get(name, 0) + weight

    if CFG['bust']:
        # 头模: head/neck 为主, 肩胸归 spine_03/clavicle, 其余骨保留接口无权重
        add('head', ss(1.44, 1.54, z) * 3)
        add('neck_01', band(z, 1.34, 1.52, 0.05) * 2.5)
        add('spine_03', (1 - ss(1.38, 1.48, z)) * 2.5)
        add('clavicle_l', band(z, 1.22, 1.44, 0.05) * ss(0.04, 0.11, x) * 2)
        add('clavicle_r', band(z, 1.22, 1.44, 0.05) * ss(0.04, 0.11, -x) * 2)
        add('spine_02', (1 - ss(1.28, 1.38, z)) * 0.8)
        arm_f = np.zeros(n); leg_f = np.zeros(n)
    else:
        add('pelvis', band(z, 0.78, 1.03, 0.07))
        add('spine_01', band(z, 0.96, 1.14, 0.05))
        add('spine_02', band(z, 1.06, 1.25, 0.05))
        add('spine_03', band(z, 1.17, 1.48, 0.06))
        add('neck_01', band(z, 1.40, 1.56, 0.04))
        add('head', ss(1.48, 1.58, z))
        add('clavicle_l', band(z, 1.34, 1.50, 0.04) * ss(0.04, 0.12, x) * (1 - ss(B['sh'], B['sh'] + 0.08, x)))
        add('clavicle_r', band(z, 1.34, 1.50, 0.04) * ss(0.04, 0.12, -x) * (1 - ss(B['sh'], B['sh'] + 0.08, -x)))

        pack_f = vest_f = rig_f = pouch_f = pony_f = np.zeros(n)
        if CODE == 'C-01':
            pack_f = ss(0.14, 0.22, y) * band(z, 0.82, 1.62, 0.08)
            vest_f = (1 - ss(-0.20, -0.12, y)) * band(z, 1.00, 1.44, 0.05) * (1 - ss(0.22, 0.29, ax))
            rig_f = ss(0.235, 0.275, ax) * (1 - ss(0.30, 0.335, ax)) * band(z, 0.14, 0.90, 0.05) * ss(-0.06, -0.01, y)
            pouch_f = band(z, 0.82, 1.02, 0.04) * ss(0.17, 0.24, ax) * (1 - rig_f)
        if CODE == 'P-02':
            pony_f = ss(0.09, 0.14, y) * (1 - ss(-0.03, 0.02, x)) * ss(-0.19, -0.15, x) * band(z, 0.88, 1.74, 0.06)

        a0, a1 = CFG['arm']
        arm_f = ss(a0, a1, ax) * ss(0.58, 0.68, z) * (1 - ss(1.46, 1.54, z))
        arm_f = arm_f * (1 - pack_f) * (1 - vest_f) * (1 - pouch_f) * (1 - pony_f)
        arm_f = arm_f * (1 - rig_f * (1 - ss(0.86, 0.94, z)))  # 手部区保留臂权重

        def chain(zones):
            ms = [band(z, lo, hi, 0.05) for lo, hi in zones]
            tot = np.maximum(sum(ms), 1e-6)
            return [m / tot for m in ms]
        up, low, hand = chain([(1.08, 1.52), (0.82, 1.20), (0.58, 0.94)])
        for sfx, smask in (('l', side_l), ('r', ~side_l)):
            f = arm_f * smask
            add(f'upperarm_{sfx}', f * up * 2); add(f'lowerarm_{sfx}', f * low * 2); add(f'hand_{sfx}', f * hand * 2)
            distal = f * (1 - ss(0.72, 0.80, z))
            add(f'middle_01_{sfx}', distal * 0.5)
            add(f'index_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, -x if sfx == 'l' else x))
            add(f'ring_01_{sfx}', distal * 0.25 * ss(0.0, 0.03, x if sfx == 'l' else -x))

        leg_f = (1 - ss(0.88, 0.98, z)) * ss(0.03, 0.08, ax) * (1 - pack_f)
        thigh, calf, foot = chain([(0.44, 1.00), (0.09, 0.56), (-0.05, 0.18)])
        ball_f = (1 - ss(-0.16, -0.09, y)) * (1 - ss(0.06, 0.12, z))
        for sfx, smask in (('l', side_l), ('r', ~side_l)):
            f = leg_f * smask
            add(f'thigh_{sfx}', f * thigh * 2); add(f'calf_{sfx}', f * calf * 2)
            add(f'foot_{sfx}', f * foot * 2 * (1 - ball_f * 0.7)); add(f'ball_{sfx}', f * foot * 2 * ball_f * 0.7)

        if CODE == 'C-01':
            add('spine_03', pack_f * band(z, 1.15, 1.65, 0.08) * 2.5)
            add('spine_02', pack_f * band(z, 0.95, 1.30, 0.08) * 2.5)
            add('pelvis', pack_f * (1 - ss(0.95, 1.10, z)) * 2.5)
            add('spine_02', vest_f * band(z, 1.00, 1.24, 0.08) * 2)
            add('spine_03', vest_f * ss(1.18, 1.30, z) * 2)
            add('pelvis', pouch_f * 3)
            for sfx, smask in (('l', side_l), ('r', ~side_l)):
                f = rig_f * smask
                add(f'thigh_{sfx}', f * band(z, 0.44, 0.95, 0.06) * 3.5)
                add(f'calf_{sfx}', f * band(z, 0.10, 0.52, 0.06) * 3.5)
            print('SPECIAL pack', int((pack_f > 0.5).sum()), 'vest', int((vest_f > 0.5).sum()),
                  'thighrig', int((rig_f > 0.5).sum()), flush=True)
        if CODE == 'P-02':
            add('head', pony_f * ss(1.30, 1.50, z) * 3)
            add('neck_01', pony_f * band(z, 1.15, 1.45, 0.08) * 2)
            add('spine_03', pony_f * (1 - ss(1.15, 1.35, z)) * 2)
            print('SPECIAL ponytail', int((pony_f > 0.5).sum()), flush=True)

    names = list(W.keys())
    A = np.stack([np.broadcast_to(W[k], (n,)).astype(np.float32) if np.ndim(W[k]) == 0
                  else W[k].astype(np.float32) for k in names], axis=1)
    A = np.maximum(A, 0)
    if not CFG['bust']:
        damp = (1 - 0.85 * np.maximum(arm_f, leg_f)).astype(np.float32)
        for i, k in enumerate(names):
            if k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01'):
                A[:, i] *= damp
    tot = A.sum(1, keepdims=True)
    zero = (tot[:, 0] <= 1e-6)
    A[zero, names.index('spine_03' if CFG['bust'] else 'pelvis')] = 1.0
    A /= A.sum(1, keepdims=True)
    idx = np.argpartition(-A, 4, axis=1)[:, :4]
    mask = np.zeros_like(A, dtype=bool); np.put_along_axis(mask, idx, True, axis=1)
    A = np.where(mask, A, 0); A /= np.maximum(A.sum(1, keepdims=True), 1e-6)
    print('WEIGHTS', {names[i]: int((A[:, i] > 0.01).sum()) for i in range(len(names)) if (A[:, i] > 0.01).any()}, flush=True)
    for i, name in enumerate(names):
        col = A[:, i]; sel = np.where(col > 0.008)[0]
        if len(sel) == 0: continue
        grp = mesh.vertex_groups.new(name=name)
        q = np.round(col[sel] * 64).astype(int)
        for qv in np.unique(q):
            grp.add(sel[q == qv].tolist(), float(qv) / 64.0, 'REPLACE')
    mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    mesh.parent = arm
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print('SAVED', BLEND, os.path.getsize(BLEND), 'RIG_DONE bones', len(arm.data.bones), flush=True)

# ---------------- finalize materials ----------------
# mat: (name, texfolder|None, metallic, rough, tint, emission_strength|0, patchy)
def regions_mats(x, y, z, ax, n):
    if CODE == 'C-01':
        reg = np.ones(n, dtype=np.int32)
        reg[(z > 0.98) & (z < 1.44) & (ax < 0.26) & (np.abs(y) > 0.04)] = 0
        reg[(z > 0.84) & (z < 1.00) & (ax < 0.27)] = 11
        reg[(y > 0.15) & (z > 0.82) & (z < 1.64)] = 10
        reg[z > 1.46] = 2
        reg[(z > 0.42) & (z < 0.62) & (y < -0.055) & (ax > 0.05) & (ax < 0.27)] = 6
        reg[(ax > 0.20) & (z > 1.28) & (z < 1.48)] = 0
        reg[z < 0.17] = 5
        reg[(ax > 0.235) & (ax < 0.305) & (z > 0.14) & (z < 0.90) & (y > -0.02)] = 3   # 双腿外侧装备架
        reg[(x > 0.13) & (x < 0.22) & (z > 1.30) & (z < 1.52) & (y < -0.10)] = 3        # 胸前电台
        reg[(z > 0.60) & (z < 0.95) & (ax > 0.26)] = 8                                  # 手套
        reg[(ax > 0.235) & (ax < 0.30) & (z > 0.14) & (z < 0.86) & (y > 0.0)] = 3
        reg[(z > 1.46) & (z < 1.54) & (y < -0.05) & (ax < 0.12)] = 2  # 面罩下口罩
        reg[(z > 1.40) & (z < 1.475) & (ax < 0.08) & (y < 0.02)] = 9                     # 颈部皮肤
        reg[(z > 1.50) & (z < 1.65) & (y < -0.07) & (ax < 0.13)] = 4                    # 青蓝面罩
        acc = (((x > 0.04) & (x < 0.07) & (z > 1.24) & (z < 1.28) & (y < -0.15)) |
               ((ax < 0.028) & (z > 1.22) & (z < 1.32) & (y > 0.22)) |
               ((ax > 0.26) & (ax < 0.30) & (z > 0.30) & (z < 0.34) & (y < -0.03)))
        reg[acc] = 7
        mats = [
         ('C01_Armor_59', '59-装甲迷彩涂装', 0.25, 0.55, (0.055, 0.054, 0.052), 0, True),
         ('C01_Fabric_52', '52-迷彩织物', 0.0, 0.92, (0.040, 0.042, 0.045), 0, True),
         ('C01_Helmet_59', '59-装甲迷彩涂装', 0.20, 0.60, (0.050, 0.049, 0.047), 0, True),
         ('C01_Gear_09', '09-深黑枪械金属', 0.35, 0.50, (0.10, 0.10, 0.105), 0, False),
         ('C01_Visor_27', '27-深色染色玻璃', 0.90, 0.08, (0.30, 0.85, 1.25), 0, False),
         ('C01_Boots_45', '45-皮革面', 0.0, 0.80, (0.085, 0.095, 0.10), 0, False),
         ('C01_KneePad_28', '28-黑色塑料', 0.10, 0.65, (0.18, 0.17, 0.16), 0, False),
         ('C01_OrangeGlow_10', '10-余烬橙发光条面', 0.0, 0.35, (0.70, 0.25, 0.04), 0.3, False),
         ('C01_Glove', None, 0.0, 0.95, (0.004, 0.004, 0.0045), 0, False),
         ('C01_Skin', None, 0.0, 0.95, (0.028, 0.017, 0.012), 0, False),
         ('C01_Pack_44', '44-织物座椅面', 0.25, 0.80, (0.045, 0.044, 0.042), 0, True),
         ('C01_Pouch_52', '52-迷彩织物', 0.0, 0.92, (0.038, 0.037, 0.035), 0, True),
        ]
        return reg, mats
    if CODE in ('P-01', 'P-02'):
        f = CODE == 'P-02'
        reg = np.zeros(n, dtype=np.int32)
        reg[(z > 0.42) & (z < 0.60) & (y < -0.05) & (ax > 0.04) & (ax < 0.20)] = 1       # 膝部面板
        reg[(z > 1.02) & (z < 1.16) & (ax > (0.145 if f else 0.16))] = 1                # 肘部面板
        reg[(z > 1.46) & (z < 1.55) & (ax < 0.11)] = 1                                  # 高领
        reg[z < 0.11] = 4                                                               # 鞋
        reg[z > 1.50] = 2                                                               # 头颈皮肤
        if f:
            reg[(x < -0.02) & (x > -0.17) & (y > 0.10) & (z > 0.92)] = 3                               # 马尾(人物右后)
            reg[(z > 1.64) | ((z > 1.56) & (y > 0.02)) | ((z > 1.60) & (ax > 0.07) & (y > -0.02))] = 3
        else:
            reg[(z > 1.665) | ((z > 1.60) & (y > 0.03)) | ((z > 1.62) & (ax > 0.075) & (y > -0.02))] = 3
        reg[(ax > 0.075) & (ax < 0.105) & (z > 1.55) & (z < 1.67) & (y > -0.05) & (y < 0.05)] = 2  # 耳
        reg[(z > 0.60) & (z < 0.86) & (ax > (0.205 if f else 0.21))] = 2                # 手
        # 橙色光纹: 臂侧/腿侧细线(贴外侧轮廓)/胸斜线/腕踝环
        armx = (0.178, 0.192) if f else (0.195, 0.215)
        thx = (0.132, 0.144) if f else (0.145, 0.158)
        cax = (0.112, 0.124) if f else (0.125, 0.138)
        pipe = (((ax > armx[0]) & (ax < armx[1]) & (y > -0.075) & (y < -0.035) & (z > 0.88) & (z < 1.46)) |
                ((ax > thx[0]) & (ax < thx[1]) & (y > -0.075) & (y < -0.035) & (z > 0.60) & (z < 0.98)) |
                ((ax > cax[0]) & (ax < cax[1]) & (y > -0.075) & (y < -0.035) & (z > 0.14) & (z < 0.60)) |
                ((np.abs(z - (1.40 - 0.55 * x)) < (0.009 if f else 0.020)) & (y < -0.09) & (ax < 0.16) & (z > 1.26)) |
                ((z > 0.118) & (z < 0.130) & (ax > 0.07)) |
                ((z > 0.848) & (z < 0.860) & (ax > (0.15 if f else 0.17))))
        reg[pipe] = 5
        reg[(z > 0.60) & (z < 0.84) & (ax > (0.215 if f else 0.22))] = 2                # 手再断言
        if not f:
            reg[(z > 1.52) & (z < 1.60) & (y < -0.06) & (ax < 0.07)] = 7                 # 胡茬下颌
        else:
            reg[(z > 1.545) & (z < 1.565) & (ax < 0.030) & (y < -0.08)] = 7             # 唇
        reg[(z > 1.608) & (z < 1.622) & (ax > 0.028) & (ax < 0.045) & (y < -0.070)] = 6   # 眼
        reg[(z > 1.642) & (z < 1.650) & (ax > 0.028) & (ax < 0.050) & (y < -0.070)] = 3   # 眉
        skin = (0.036, 0.021, 0.014) if f else (0.033, 0.020, 0.013)
        mats = [
         (f'{SHORT}_Suit_44', '44-织物座椅面', 0.05, 0.72, (0.028, 0.028, 0.031), 0, False),
         (f'{SHORT}_Panel_16', '16-碳纤维', 0.20, 0.55, (0.045, 0.045, 0.048), 0, False),
         (f'{SHORT}_Skin', None, 0.0, 0.95, skin, 0, False),
         (f'{SHORT}_Hair', None, 0.0, 0.90, (0.007, 0.005, 0.004) if f else (0.006, 0.0045, 0.0035), 0, False),
         (f'{SHORT}_Shoe_12', '12-黑色橡胶', 0.0, 0.85, (0.045, 0.045, 0.048), 0, False),
         (f'{SHORT}_OrangePipe_10', '10-余烬橙发光条面', 0.0, 0.35, (0.70, 0.25, 0.04), 0.25, False),
         (f'{SHORT}_Eye', None, 0.0, 0.30, (0.004, 0.008, 0.014), 0, False),
         (f'{SHORT}_FaceDetail', None, 0.0, 0.95, (0.040, 0.019, 0.015) if f else (0.028, 0.019, 0.015), 0, False),
        ]
        return reg, mats
    # P-04 女头模, 实际坐标 z 1.20-1.72 (胸像0.52m置于1.72m全身头部位置)
    # 设计: 肤色#D8A888 / 棕发束发丸子(人物左后, 观者右) / 榛色眼 / 粉唇 / 深黑金属颈环 / 裸肩胸台座
    reg = np.zeros(n, dtype=np.int32)  # 0 skin
    # hair: top + back + sides swept back
    reg[(z > 1.655 - 0.55 * ax) | ((z > 1.56) & (y > 0.025)) | ((z > 1.585) & (ax > 0.088) & (y > -0.015))] = 1
    reg[(z < 1.655 - 0.55 * ax) & (y < -0.055) & (ax < 0.088) & (z > 1.52)] = 0   # forehead/face skin
    # bun on character-left back side (+X, viewer right)
    reg[(x > 0.088) & (z > 1.53) & (z < 1.685) & (y > -0.01)] = 1
    # loose strands beside cheeks
    reg[(ax > 0.102) & (ax < 0.122) & (z > 1.40) & (z < 1.58) & (y < -0.03)] = 1
    # ears skin (re-assert, bun side back stays hair)
    reg[(ax > 0.092) & (ax < 0.122) & (z > 1.515) & (z < 1.605) & (y > -0.045) & (y < 0.035)] = 0
    reg[(x > 0.10) & (z > 1.55) & (z < 1.68) & (y > 0.03)] = 1
    # lips
    reg[(z > 1.488) & (z < 1.506) & (ax < 0.026) & (y < -0.105)] = 5
    # eyes: sclera then hazel iris
    reg[(z > 1.566) & (z < 1.584) & (ax > 0.030) & (ax < 0.048) & (y < -0.095)] = 6
    reg[(z > 1.568) & (z < 1.582) & (ax > 0.035) & (ax < 0.044) & (y < -0.105)] = 4
    # brows
    reg[(z > 1.602) & (z < 1.610) & (ax > 0.028) & (ax < 0.052) & (y < -0.095)] = 1
    # neck ring: tilted torus band, front lower (z~1.36) back higher (z~1.40)
    th = np.arctan2((y - 0.030) / 0.075, x / 0.090)
    dc = np.sqrt((x - 0.090 * np.cos(th)) ** 2 + (y - 0.030 - 0.075 * np.sin(th)) ** 2
                 + (z - 1.372 - 0.020 * np.sin(th)) ** 2)
    reg[dc < 0.0155] = 2
    mats = [
     ('P04_Skin_D8A888', None, 0.0, 0.55, (0.095, 0.052, 0.034), 0, False),
     ('P04_HairBrown', None, 0.05, 0.62, (0.028, 0.016, 0.009), 0, False),
     ('P04_Collar_09', '09-深黑枪械金属', 0.40, 0.42, (0.30, 0.30, 0.34), 0, False),
     ('P04_SkinShadow', None, 0.0, 0.60, (0.085, 0.048, 0.032), 0, False),
     ('P04_IrisHazel_27', '27-深色染色玻璃', 0.0, 0.12, (0.95, 0.85, 0.40), 0, False),
     ('P04_Lips', None, 0.0, 0.50, (0.075, 0.032, 0.026), 0, False),
     ('P04_Sclera', None, 0.0, 0.25, (0.18, 0.17, 0.16), 0, False),
    ]
    return reg, mats

def do_finalize():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    mesh = bpy.data.objects[CFG['mesh']]
    n = len(mesh.data.vertices)
    co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
    w = co.reshape(-1, 3).astype(np.float64)
    if CFG['bust']:
        x, y, z = w[:, 0], w[:, 1], w[:, 2]
    else:
        x, y, z = w[:, 0] / ZS, w[:, 1] / ZS, w[:, 2] / ZS
    ax = np.abs(x)
    reg, mats_def = regions_mats(x, y, z, ax, n)
    print('REGIONS', {int(k): int((reg == k).sum()) for k in range(len(mats_def))}, flush=True)
    rng = np.random.default_rng(7)
    cell = np.floor(w / 0.05).astype(np.int64)
    h = (((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff) / 65535.0
    patch = 0.80 + 0.34 * (h > 0.5) + 0.16 * (h > 0.85)
    fine = 0.94 + 0.12 * rng.random(n)
    wear = 0.86 + 0.28 * np.clip((0.45 - z), 0, 0.45)
    col = np.ones((n, 4), dtype=np.float32)
    for k, m in enumerate(mats_def):
        sel = reg == k; t = m[4]
        f = fine[sel] * (patch[sel] if m[6] else 1.0) * (wear[sel] if CODE == 'C-01' and k in (1, 5, 10) else 1.0)
        col[sel, 0] = t[0] * f; col[sel, 1] = t[1] * f; col[sel, 2] = t[2] * f
    col = np.clip(col, 0, 1)
    while mesh.data.color_attributes:
        mesh.data.color_attributes.remove(mesh.data.color_attributes[0])
    ca = mesh.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
    ca.data.foreach_set('color', col.ravel())
    mesh.data.color_attributes.active_color = ca

    def pbr_mat(name, folder, metallic, roughness, emission_strength):
        mat = bpy.data.materials.new(name); mat.use_nodes = True
        nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Specular IOR Level'].default_value = metallic * 0.5
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = ca.name
        if folder:
            base = os.path.join(TEX, folder)
            def tex(suffix, srgb=True):
                img = bpy.data.images.load(os.path.join(base, f'{folder}_{suffix}.png'))
                img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
                node = nt.nodes.new('ShaderNodeTexImage'); node.image = img
                tc = nt.nodes.new('ShaderNodeTexCoord')
                mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0,) * 3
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
            nt.links.new(nm.outputs['Color'], nmap.inputs['Color'])
            nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
        else:
            nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color'])
            bsdf.inputs['Specular IOR Level'].default_value = 0.0
        if emission_strength:
            bsdf.inputs['Emission Color'].default_value = (1.0, 0.42, 0.08, 1)
            bsdf.inputs['Emission Strength'].default_value = emission_strength
        return mat

    mats = [pbr_mat(m[0], m[1], m[2], m[3], m[5]) for m in mats_def]
    mesh.data.materials.clear()
    for m in mats: mesh.data.materials.append(m)
    npl = len(mesh.data.polygons)
    lv = np.empty(len(mesh.data.loops), dtype=np.int32); mesh.data.loops.foreach_get('vertex_index', lv)
    ls = np.empty(npl, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
    face_reg = reg[lv[ls]]
    mesh.data.polygons.foreach_set('material_index', face_reg.astype(np.int32))
    print('FACE MATS', {int(k): int((face_reg == k).sum()) for k in range(len(mats_def))}, flush=True)
    tex_out = os.path.join(PKG, '材质贴图_PBR')
    for folder in sorted({m[1] for m in mats_def if m[1]}):
        dst = os.path.join(tex_out, folder); os.makedirs(dst, exist_ok=True)
        for fn in os.listdir(os.path.join(TEX, folder)):
            shutil.copy2(os.path.join(TEX, folder, fn), os.path.join(dst, fn))
    print('TEXTURES copied', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print('SAVED', BLEND, os.path.getsize(BLEND), 'FINALIZE_DONE', flush=True)

def do_export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', export_apply=False,
                              export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
    print('EXPORTED', GLB, os.path.getsize(GLB), flush=True)

def do_render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 8 if MODE == 'topo' else 24
    sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    try:
        sc.cycles.use_auto_tile = True; sc.cycles.tile_size = 512
    except Exception as e:
        print('tile setup skip', e)
    sc.render.resolution_x = 2400; sc.render.resolution_y = 3000
    sc.view_settings.exposure = 0.0
    sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.04, 0.04, 0.05, 1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    cz = CFG['camz']
    for loc, e in [((2.5, -3, cz + 2.3), 1000), ((-2.5, -2, cz + 1.3), 500),
                   ((0, 3, cz + 1.9), 650), ((0, -3, cz - 0.3), 320)]:
        ld = bpy.data.lights.new('L', 'AREA'); ld.energy = e; ld.size = 2
        lo = bpy.data.objects.new('L', ld); lo.location = loc
        lo.rotation_euler = (Vector((0, 0, cz)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.collection.objects.link(lo)
    cam = bpy.data.cameras.new('Cam'); cam.type = 'ORTHO'; cam.ortho_scale = CFG['ortho']
    co = bpy.data.objects.new('Cam', cam); bpy.context.collection.objects.link(co); sc.camera = co
    co.location = (0, -4, cz); co.rotation_euler = (math.pi / 2, 0, 0)
    if MODE == 'topo':
        mat = bpy.data.materials.new('ClayWire'); mat.use_nodes = True
        nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
        bsdf.inputs['Roughness'].default_value = 0.9
        wf = nt.nodes.new('ShaderNodeWireframe'); wf.use_pixel_size = True; wf.inputs['Size'].default_value = 1.2
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value = (0.82, 0.82, 0.80, 1); mix.inputs[2].default_value = (0.08, 0.08, 0.09, 1)
        nt.links.new(wf.outputs['Fac'], mix.inputs[0]); nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
        mesh = bpy.data.objects[CFG['mesh']]
        mesh.data.materials.clear(); mesh.data.materials.append(mat)
    if MODE == 'pose':
        arm = bpy.data.objects[f'{CODE}_Armature_53']
        bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='POSE')
        def rot(name, axis, ang):
            pb = arm.pose.bones[name]; bpy.context.view_layer.update()
            hh = pb.head.copy()
            pb.matrix = Matrix.Translation(hh) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-hh) @ pb.matrix
            bpy.context.view_layer.update()
        if CFG['bust']:
            rot('neck_01', 'Z', 0.18); rot('head', 'Z', 0.38); rot('head', 'X', 0.10)
            rot('clavicle_l', 'X', -0.12); rot('clavicle_r', 'X', 0.06)
        else:
            rot('upperarm_r', 'X', -0.55); rot('lowerarm_r', 'X', -0.28); rot('hand_r', 'X', -0.20)
            rot('upperarm_l', 'X', -0.58); rot('upperarm_l', 'Y', 0.25); rot('lowerarm_l', 'X', -0.28); rot('hand_l', 'X', -0.20)
            rot('head', 'X', 0.08); rot('thigh_l', 'X', -0.18); rot('calf_l', 'X', 0.22)
        print('POSE applied', flush=True)
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    for i in range(4):
        sc.render.border_min_x = 0.0; sc.render.border_max_x = 1.0
        sc.render.border_min_y = i / 4; sc.render.border_max_y = (i + 1) / 4
        sc.render.filepath = os.path.join(PKG, f'.strip-{MODE}-{i}.png')
        bpy.ops.render.render(write_still=True)
        print(f'STRIP {MODE} {i} done', flush=True)
    print('RENDER_STRIPS_DONE', MODE, flush=True)

{'rig': do_rig, 'finalize': do_finalize, 'export': do_export, 'render': do_render}[STAGE]()
