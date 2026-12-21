import bpy, os, math
from mathutils import Vector, Matrix
OUT=os.path.expanduser('~/workspace/proactivity/yujin-characters/C04-绑骨成品')
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'C-04-绑骨成品.blend'))
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.device='CPU'; sc.cycles.use_denoising=False
sc.render.resolution_x=2400; sc.render.resolution_y=3000; sc.view_settings.exposure=-0.9
sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.04,0.04,0.05,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=0.8
for loc,e in [((2.5,-3,3),420),((-2.5,-2,2),200),((0,3,2.5),280),((0,-3,0.6),130)]:
    ld=bpy.data.lights.new('L','AREA'); ld.energy=e; ld.size=2
    lo=bpy.data.objects.new('L',ld); lo.location=loc
    lo.rotation_euler=(Vector((0,0,0.9))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.collection.objects.link(lo)
cam=bpy.data.cameras.new('Cam'); cam.type='ORTHO'; cam.ortho_scale=2.1
co=bpy.data.objects.new('Cam',cam); bpy.context.collection.objects.link(co); sc.camera=co
co.location=(0,-4,0.92); co.rotation_euler=(math.pi/2,0,0)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE')
def rot(name,axis,ang):
    pb=arm.pose.bones[name]; bpy.context.view_layer.update()
    pb.matrix=Matrix.Rotation(ang,4,axis)@pb.matrix; bpy.context.view_layer.update()
rot('upperarm_r','X',-0.45); rot('lowerarm_r','X',-0.35)
rot('upperarm_l','X',-0.45); rot('lowerarm_l','X',-0.35)
rot('head','X',0.10)
sc.render.filepath=os.path.join(OUT,'C-04-绑骨-摆姿势2400.png')
bpy.ops.render.render(write_still=True); print('RENDERED pose',flush=True)
# reset pose, topology wireframe on real mesh
for pb in arm.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
mesh=[o for o in bpy.data.objects if o.type=='MESH'][0]
mat=bpy.data.materials.new('TopoWire'); mat.use_nodes=True
nt=mat.node_tree; bsdf=nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value=0.9
wf=nt.nodes.new('ShaderNodeWireframe'); wf.inputs['Size'].default_value=0.6
mix=nt.nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(0.55,0.56,0.58,1); mix.inputs[2].default_value=(0.02,0.02,0.03,1)
nt.links.new(wf.outputs['Fac'],mix.inputs[0]); nt.links.new(mix.outputs['Color'],bsdf.inputs['Base Color'])
mesh.data.materials.clear(); mesh.data.materials.append(mat)
sc.cycles.samples=8
sc.render.filepath=os.path.join(OUT,'C-04-拓扑线框2400.png')
bpy.ops.render.render(write_still=True); print('RENDERED topo',flush=True)
print('RENDER_ALL_DONE',flush=True)
