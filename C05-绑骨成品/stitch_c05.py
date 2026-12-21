import os, sys
from PIL import Image
OUT = os.path.expanduser('~/workspace/proactivity/yujin-characters/C05-绑骨成品')
mode = sys.argv[1]
names = {'front': 'C-05-绑骨-正面2400.png', 'pose': 'C-05-绑骨-持枪姿势2400.png',
         'topo': 'C-05-白膜拓扑线框2400.png'}
strips = [Image.open(os.path.join(OUT, f'.strip-{mode}-{i}.png')) for i in range(4)]
print(mode, [s.size for s in strips])
W = strips[0].width; H = sum(s.height for s in strips)
img = Image.new('RGB', (W, H))
# border_min_y=0 is bottom strip in Blender; image rows top-down => strip3 on top
y = 0
for s in reversed(strips):
    img.paste(s.convert('RGB'), (0, y)); y += s.height
img.save(os.path.join(OUT, names[mode]))
print('STITCHED', names[mode], img.size)
for i in range(4):
    os.remove(os.path.join(OUT, f'.strip-{mode}-{i}.png'))
