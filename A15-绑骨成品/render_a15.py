# A-15 验证渲染：front/pose/topo 三模式，分4条border渲染防OOM，外部PIL拼合
# 深灰背景，曝光克制不过曝
import bpy, os, math, sys
from mathutils import Vector, Matrix
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/A15-绑骨成品')
MODE = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'A-15-绑骨成品.blend'))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 8 if MODE == 'topo' else 24
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
try:
    sc.cycles.use_auto_tile = True
    sc.cycles.tile_size = 512
except Exception as e:
    print('tile setup skip', e)
sc.render.resolution_x = 2400; sc.render.resolution_y = 3000
sc.view_settings.exposure = 0.15
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.045, 0.045, 0.05, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
for loc, e in [((2.5, -3, 3), 1100), ((-2.5, -2, 2), 550), ((0, 3, 2.5), 700), ((0, -3, 0.6), 320)]:
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = e; ld.size = 2
    lo = bpy.data.objects.new('L', ld); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(lo)
cam = bpy.data.cameras.new('Cam'); cam.type = 'ORTHO'; cam.ortho_scale = 2.05
co = bpy.data.objects.new('Cam', cam); bpy.context.collection.objects.link(co); sc.camera = co
co.location = (0, -4, 0.88); co.rotation_euler = (math.pi / 2, 0, 0)

if MODE == 'topo':
    mat = bpy.data.materials.new('ClayWire'); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.9
    wf = nt.nodes.new('ShaderNodeWireframe')
    wf.use_pixel_size = True; wf.inputs['Size'].default_value = 1.2
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = (0.82, 0.82, 0.80, 1)
    mix.inputs[2].default_value = (0.08, 0.08, 0.09, 1)
    nt.links.new(wf.outputs['Fac'], mix.inputs[0])
    nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    mesh = bpy.data.objects['A-15_Runner']
    mesh.data.materials.clear(); mesh.data.materials.append(mat)

if MODE == 'pose':
    # 飞扑爪击姿势：双臂前抬张爪、佝偻前倾、左腿前跨右腿后蹬
    arm = bpy.data.objects['A-15_Armature_53']
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    def rot(name, axis, ang):
        pb = arm.pose.bones[name]
        bpy.context.view_layer.update()
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()
    rot('spine_02', 'X', 0.10)
    rot('spine_03', 'X', 0.16)
    rot('neck_01', 'X', -0.08)
    rot('head', 'X', 0.14)
    rot('upperarm_r', 'X', -1.20)
    rot('upperarm_r', 'Y', 0.32)
    rot('lowerarm_r', 'X', -0.30)
    rot('upperarm_l', 'X', -1.05)
    rot('upperarm_l', 'Y', -0.32)
    rot('lowerarm_l', 'X', -0.45)
    rot('thigh_l', 'X', -0.55)
    rot('calf_l', 'X', 0.65)
    rot('foot_l', 'X', -0.15)
    rot('thigh_r', 'X', 0.38)
    rot('calf_r', 'X', 0.30)
    print('POSE applied', flush=True)

names = {'front': 'A-15-绑骨-正面2400', 'pose': 'A-15-绑骨-摆姿势2400',
         'topo': 'A-15-白膜拓扑线框2400'}
sc.render.use_border = True
sc.render.use_crop_to_border = True
for i in range(4):
    sc.render.border_min_x = 0.0; sc.render.border_max_x = 1.0
    sc.render.border_min_y = i / 4; sc.render.border_max_y = (i + 1) / 4
    sc.render.filepath = os.path.join(OUT, f'.strip-{MODE}-{i}.png')
    bpy.ops.render.render(write_still=True)
    print(f'STRIP {MODE} {i} done', flush=True)
print('RENDER_STRIPS_DONE', MODE, names[MODE], flush=True)
