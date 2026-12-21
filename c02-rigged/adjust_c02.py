import bpy, os
import numpy as np
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C02-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-02-绑骨成品.blend'))
mesh = bpy.data.objects['C-02_Sniper']
n = len(mesh.data.vertices)
co = np.empty(n * 3, dtype=np.float32); mesh.data.vertices.foreach_get('co', co)
w = co.reshape(-1, 3).astype(np.float64)
x, y, z = w[:, 0], w[:, 1], w[:, 2]; ax = np.abs(x)

# 0轻甲/头盔/背心 1织物制服 2拟态披肩 3皮肤 4深色件(手套/天线/腰带) 5战靴 6单眼镜 7弹药包组
reg = np.ones(n, dtype=np.int32)
reg[(z > 1.04) & (z < 1.54) & (ax < 0.22) & (y < 0.06)] = 0          # 背心/胸甲
reg[z > 1.64] = 0                                                     # 头盔(天线后面覆盖)
reg[(z > 0.42) & (z < 0.64) & (y < -0.05) & (ax > 0.03) & (ax < 0.23)] = 0  # 护膝
reg[(z > 1.36) & (z < 1.54) & (ax >= 0.17) & (ax < 0.32) & (y < 0.0)] = 0   # 肩甲前
reg[(z > 1.08) & (z < 1.48) & (ax >= 0.22) & (y < -0.02)] = 0         # 前臂护甲
reg[(ax > 0.20) & (z > 0.82) & (z < 1.56) & (y > -0.04)] = 2          # 拟态披肩双侧
reg[(y > 0.14) & (z > 0.90) & (z < 1.56)] = 2                         # 背部披风
reg[z < 0.23] = 5                                                     # 战靴
reg[(z > 0.93) & (z < 1.05) & (ax >= 0.14)] = 7                       # 腰挂包
reg[(z > 1.06) & (z < 1.32) & (y < -0.15) & (ax < 0.21)] = 7          # 胸前弹药包组(突出前层)
reg[(z > 0.62) & (z < 0.98) & (ax > 0.21) & (y < 0.02)] = 7           # 腿挂枪套/包
reg[(z > 0.66) & (z < 0.94) & (ax > 0.24) & (y < 0.03)] = 4           # 战术手套(黑)
reg[(z > 0.95) & (z < 1.04) & (ax < 0.20) & (y < -0.08)] = 4          # 工具腰带
# 皮肤：面部前层（头盔下沿以下、单眼镜覆盖前）
reg[(z > 1.52) & (z < 1.70) & (y < -0.09) & (ax < 0.085)] = 3
reg[(z > 1.46) & (z < 1.56) & (y < -0.05) & (ax < 0.06)] = 3           # 脖颈前
# 单眼瞄准镜：角色右眼(x<0)前凸装置
reg[(z > 1.595) & (z < 1.715) & (x < -0.02) & (x > -0.145) & (y < -0.175)] = 6
# 天线/电台：左肩后细长件
reg[(x > 0.17) & (x < 0.30) & (y > 0.04) & (z > 1.28)] = 4
print('REGIONS', {int(k): int((reg == k).sum()) for k in range(8)})

rng = np.random.default_rng(7)
cell = np.floor(w / 0.055).astype(np.int64)
h = ((cell[:, 0] * 73856093) ^ (cell[:, 1] * 19349663) ^ (cell[:, 2] * 83492791)) & 0xffff
h = h / 65535.0
camo = 0.78 + 0.34 * (h > 0.45) + 0.18 * (h > 0.8)
fine = 0.94 + 0.12 * rng.random(n)
wear = 0.9 + 0.25 * np.clip(0.35 - z, 0, 0.35)
# 贴图相乘会压暗，顶点色按 adjust_h02 经验提亮，色相走深灰绿
tints = {
 0: (0.34, 0.40, 0.35),
 1: (0.28, 0.34, 0.29),
 2: (0.42, 0.41, 0.32),
 3: (0.82, 0.60, 0.46),
 4: (0.13, 0.14, 0.13),
 5: (0.48, 0.39, 0.30),
 6: (0.10, 0.12, 0.14),
 7: (0.46, 0.43, 0.35),
}
col = np.ones((n, 4), dtype=np.float32)
for k, t in tints.items():
    m = reg == k
    f = fine[m] * (camo[m] if k in (0, 1, 2, 7) else 1.0) * (wear[m] if k in (1, 5) else 1.0)
    col[m, 0] = t[0] * f; col[m, 1] = t[1] * f; col[m, 2] = t[2] * f
# 橙色点缀：腰带右侧小包标记带（效果图腰侧橙件）
acc = (z > 0.965) & (z < 1.005) & (x > 0.11) & (x < 0.17) & (y < -0.10)
col[acc, 0], col[acc, 1], col[acc, 2] = 1.0, 0.42, 0.07
col = np.clip(col, 0, 1)
ca = mesh.data.color_attributes['Color']
ca.data.foreach_set('color', col.ravel())
mesh.data.color_attributes.active_color = ca
print('VERTEX COLORS done, orange accent verts', int(acc.sum()))


np_ = len(mesh.data.polygons)
lv = np.empty(len(mesh.data.loops), dtype=np.int32)
mesh.data.loops.foreach_get('vertex_index', lv)
ls = np.empty(np_, dtype=np.int32); mesh.data.polygons.foreach_get('loop_start', ls)
mesh.data.polygons.foreach_set('material_index', reg[lv[ls]].astype(np.int32))
# scope emission down
mat = bpy.data.materials['C02_Scope_27']
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Emission Strength'].default_value = 0.25
# gun shift toward palm
gun = bpy.data.objects['M13_Rifle_placeholder']
gn = len(gun.data.vertices)
gco = np.empty(gn*3, dtype=np.float32); gun.data.vertices.foreach_get('co', gco)
g = gco.reshape(-1,3); g[:,0] += 0.025; g[:,1] -= 0.01
gun.data.vertices.foreach_set('co', g.ravel()); gun.data.update()
print('ADJUST gun shifted, scope emission 0.25', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'C-02-绑骨成品.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'C-02-绑骨成品.glb'), export_format='GLB',
    export_apply=False, export_def_bones=False, export_skins=True, export_vertex_color='ACTIVE')
print('ADJUST_DONE', os.path.getsize(os.path.join(OUT,'C-02-绑骨成品.glb')), flush=True)
