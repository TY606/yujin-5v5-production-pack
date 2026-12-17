"""Blender -b Furnace-A2.blend -P compare.py. Uses the saved lighting and a shared camera."""
import bpy as b, os
from pathlib import Path
from mathutils import Vector
os.chdir(Path(__file__).resolve().parent)
s=b.context.scene
s.cycles.samples=9
s.render.resolution_x=680;s.render.resolution_y=680
cam=s.camera;cam.location=(9,-13,10.6);cam.data.lens=32
cam.rotation_euler=(Vector((0,0,4.4))-cam.location).to_track_quat('-Z','Y').to_euler()
b.data.collections['Hall'].hide_render=True
b.data.objects['Air'].hide_render=True
for i in range(-1,3):
 if i>=0:
  b.data.collections['Reactor'].hide_render=True
  b.ops.import_scene.gltf(filepath=os.path.abspath('Reactor_LOD%d.glb'%i))
  items=list(b.context.selected_objects)
 s.render.filepath=os.path.abspath('comparison%d.png'%(i+1))
 b.ops.render.render(write_still=True)
 if i>=0:
  for obj in items:b.data.objects.remove(obj,do_unlink=True)
