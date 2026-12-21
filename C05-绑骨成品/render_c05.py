# C-05 验证渲染：front/pose/topo 三模式，分4条 border 渲染防OOM，外部PIL拼合（复用C-02）
import bpy, os, math, sys
from mathutils import Vector, Matrix
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C05-绑骨成品')
MODE = sys.argv[sys.argv.index('--') + 1]
ONLY = int(sys.argv[sys.argv.index('--') + 2]) if len(sys.argv) > sys.argv.index('--') + 2 else None
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-05-绑骨成品.blend'))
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
sc.view_settings.exposure = 0.2
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
for loc, e in [((2.5, -3, 3.2), 1100), ((-2.5, -2, 2.2), 550), ((0, 3, 2.8), 700), ((0, -3, 0.6), 350)]:
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = e; ld.size = 2
    lo = bpy.data.objects.new('L', ld); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(lo)
cam = bpy.data.cameras.new('Cam'); cam.type = 'ORTHO'; cam.ortho_scale = 2.18
co = bpy.data.objects.new('Cam', cam); bpy.context.collection.objects.link(co); sc.camera = co
co.location = (0, -4, 0.99); co.rotation_euler = (math.pi / 2, 0, 0)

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
    mesh = bpy.data.objects['C-05_Heavy']
    mesh.data.materials.clear(); mesh.data.materials.append(mat)

if MODE == 'pose':
    arm = bpy.data.objects['C-05_Armature_53']
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    def rot(name, axis, ang):
        pb = arm.pose.bones[name]
        bpy.context.view_layer.update()
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()
    # 持轻机枪姿势：右臂前抬带枪，左臂内收扶护木
    rot('upperarm_r', 'X', -0.85)
    rot('lowerarm_r', 'X', -0.35)
    rot('upperarm_l', 'X', -0.90)
    rot('upperarm_l', 'Y', 0.45)
    rot('lowerarm_l', 'X', -0.45)
    rot('head', 'X', 0.08)
    print('POSE applied', flush=True)

sc.render.use_border = True
sc.render.use_crop_to_border = True
for i in ([ONLY] if ONLY is not None else range(4)):
    sc.render.border_min_x = 0.0; sc.render.border_max_x = 1.0
    sc.render.border_min_y = i / 4; sc.render.border_max_y = (i + 1) / 4
    sc.render.filepath = os.path.join(OUT, f'.strip-{MODE}-{i}.png')
    bpy.ops.render.render(write_still=True)
    print(f'STRIP {MODE} {i} done', flush=True)
print('RENDER_STRIPS_DONE', MODE, flush=True)
