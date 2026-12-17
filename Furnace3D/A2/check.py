import bpy as b,os
from mathutils import Vector
s=b.context.scene
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
r=b.data.collections['Reactor'];print('Raw triangles',sum(tris(o) for o in r.objects))
for o in r.objects:print(o.name,tris(o))
cam=s.camera
cam.location=(31.3,47.5,1.82)
cam.rotation_euler=(Vector((30,60,4.4))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='PERSP';cam.data.lens=21
s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720
s.cycles.samples=16;s.render.filepath=os.path.abspath('ingame_layout.png')
b.ops.render.render(write_still=True)
