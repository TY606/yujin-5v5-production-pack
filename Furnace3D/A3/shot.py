import bpy as b,sys,os
from mathutils import Vector
from pathlib import Path
s=b.context.scene;cam=s.camera
missing=[i.filepath for i in b.data.images if i.users and i.source=='FILE' and not i.packed_file and not Path(b.path.abspath(i.filepath)).is_file()]
print('MISSING',missing,flush=True);assert not missing
views={'hall':((.4,-18,1.38),(0,0,5.53),20,1728,972),'core':((8,-13,10.83),(0,0,4.57),30,1280,1280),'detail':((3.5,-7.1,3.1),(.4,0,4.88),31,1536,864),'map':((31.3,47.5,1.82),(30,60,4.4),21,1280,720),'train':((76.25,80.75,2.18),(81,70,2.68),26,1440,810),'hub':((118,52,2.7),(130,60,6.3),20,1440,810)}
s.cycles.samples=int(os.getenv('SAMPLES','16'));s.render.resolution_percentage=int(os.getenv('SCALE','100'))
for k in sys.argv[sys.argv.index('--')+1:]:
 loc,t,l,w,h=views[k];cam.location=loc;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='PERSP';cam.data.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=os.path.abspath(k+'.png')
 b.ops.render.render(write_still=True)
