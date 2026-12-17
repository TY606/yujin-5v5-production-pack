"""Build tangent-space OpenGL assets for GLB from the verified 512 px source maps. Requires ImageMagick."""
import subprocess,zipfile,shutil
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
Path('SmallGL').mkdir(exist_ok=True)
for part in range(1,4):
 with zipfile.ZipFile('Maps-%s.zip'%part) as z:
  for n in z.namelist():
   p=Path('SmallGL')/Path(n).name
   data=z.read(n)
   if n.endswith('_N.png'):
    cmd=[shutil.which('magick')or'convert','png:-','-channel','G','-negate','+channel','-strip','png:-']
    data=subprocess.run(cmd,input=data,stdout=subprocess.PIPE,check=True).stdout
   p.write_bytes(data)
