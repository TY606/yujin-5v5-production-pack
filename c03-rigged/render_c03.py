import bpy, os, math, sys
from mathutils import Vector, Matrix
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C03-绑骨成品')
MODE = sys.argv[sys.argv.index('--') + 1]  # front|pose|back|wire
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'C-03-绑骨成品.blend'))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
sc.render.resolution_x = 2400; sc.render.resolution_y = 3000
sc.view_settings.exposure = 0.2
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
bg = (0.55, 0.56, 0.58, 1) if MODE == 'wire' else (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes['Background'].inputs[0].default_value = bg
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9 if MODE == 'wire' else 0.8
for loc, e in [((2.5, -3, 3), 1100), ((-2.5, -2, 2), 550), ((0, 3, 2.5), 700), ((0, -3, 0.6), 350)]:
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = e; ld.size = 2
    lo = bpy.data.objects.new('L', ld); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(lo)
cam = bpy.data.cameras.new('Cam'); cam.type = 'ORTHO'; cam.ortho_scale = 2.1
co = bpy.data.objects.new('Cam', cam); bpy.context.collection.objects.link(co); sc.camera = co
co.location = (0, -4, 0.9); co.rotation_euler = (math.pi / 2, 0, 0)

if MODE == 'back':
    co.location = (0, 4, 0.9); co.rotation_euler = (math.pi / 2, 0, math.pi)
    sc.render.filepath = os.path.join(OUT, 'C-03-绑骨-背面2400.png')
elif MODE == 'pose':
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    def rot(name, axis, ang):
        pb = arm.pose.bones[name]
        bpy.context.view_layer.update()
        pb.matrix = Matrix.Rotation(ang, 4, axis) @ pb.matrix
        bpy.context.view_layer.update()
    # treatment pose: both arms forward, left hand in to assist, head down
    rot('upperarm_r', 'X', -0.85); rot('lowerarm_r', 'X', -0.30)
    rot('upperarm_l', 'X', -0.85); rot('upperarm_l', 'Y', 0.30); rot('lowerarm_l', 'X', -0.45)
    rot('head', 'X', 0.12)
    print('POSE treatment applied')
    sc.render.filepath = os.path.join(OUT, 'C-03-绑骨-摆姿势2400.png')
elif MODE == 'wire':
    mesh = bpy.data.objects['C-03_Medic']
    # decimated proxy for readable topology (original 1.93M faces would render solid)
    dec = mesh.modifiers.new('Decimate', 'DECIMATE'); dec.ratio = 0.06
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.modifier_apply(modifier='Decimate')
    print('WIRE proxy verts', len(mesh.data.vertices), 'polys', len(mesh.data.polygons))
    white = bpy.data.materials.new('White'); white.use_nodes = True
    white.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.92, 0.92, 0.92, 1)
    white.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.85
    mesh.data.materials.clear(); mesh.data.materials.append(white)
    wire = mesh.modifiers.new('Wireframe', 'WIREFRAME')
    wire.thickness = 0.0008; wire.use_replace = False; wire.material_offset = 1
    dark = bpy.data.materials.new('WireDark'); dark.use_nodes = True
    dark.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.08, 0.08, 0.10, 1)
    mesh.data.materials.append(dark)
    sc.cycles.samples = 8
    sc.render.filepath = os.path.join(OUT, 'C-03-白膜拓扑线框2400.png')
else:
    sc.render.filepath = os.path.join(OUT, 'C-03-绑骨-正面2400.png')
bpy.ops.render.render(write_still=True)
print('RENDERED', MODE, sc.render.filepath)
