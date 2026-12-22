#!/usr/bin/env python3
# stitch strips / verify GLB joints / split 45MB volumes + SHA256
import os, sys, json, struct, hashlib, shutil
OUT = os.path.dirname(os.path.abspath(__file__))
CODE = 'P-04'

def stitch(mode):
    from PIL import Image
    names = {'front': 'P-04-绑骨-正面2400.png', 'pose': 'P-04-绑骨-摆姿势2400.png',
             'topo': 'P-04-白膜拓扑线框2400.png'}
    strips = [Image.open(os.path.join(OUT, f'.strip-{mode}-{i}.png')) for i in range(4)]
    print(mode, [s.size for s in strips])
    W = strips[0].width; H = sum(s.height for s in strips)
    img = Image.new('RGB', (W, H)); y = 0
    for s in reversed(strips):
        img.paste(s.convert('RGB'), (0, y)); y += s.height
    img.save(os.path.join(OUT, names[mode]))
    print('STITCHED', names[mode], img.size)
    for i in range(4):
        os.remove(os.path.join(OUT, f'.strip-{mode}-{i}.png'))

def verify():
    p = os.path.join(OUT, 'P-04-绑骨成品.glb')
    with open(p, 'rb') as f:
        magic, ver, length = struct.unpack('<III', f.read(12))
        clen, ctype = struct.unpack('<II', f.read(8))
        gltf = json.loads(f.read(clen))
    skins = gltf.get('skins', [])
    joints = skins[0]['joints'] if skins else []
    nodes = gltf.get('nodes', [])
    print('GLB', os.path.getsize(p), 'magic ok', magic == 0x46546C67)
    print('skins', len(skins), 'joints', len(joints), [nodes[j].get('name') for j in joints])
    print('materials', [m.get('name') for m in gltf.get('materials', [])])
    for prim in gltf['meshes'][0]['primitives']:
        acc = gltf['accessors'][prim['attributes']['POSITION']]
        print('prim mat', prim.get('material'), 'verts', acc['count'],
              'attrs', sorted(prim['attributes'].keys()),
              'min', [round(v, 3) for v in acc.get('min', [])],
              'max', [round(v, 3) for v in acc.get('max', [])])

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def package():
    vol = os.path.join(OUT, '分卷')
    if os.path.isdir(vol):
        shutil.rmtree(vol)
    os.makedirs(vol)
    lines = []
    for ext in ('glb', 'blend'):
        src = os.path.join(OUT, f'P-04-绑骨成品.{ext}')
        lines.append(f'{sha(src)}  P-04-绑骨成品.{ext}')
        with open(src, 'rb') as f:
            i = 0
            while True:
                data = f.read(45 * 1024 * 1024)
                if not data:
                    break
                with open(os.path.join(vol, f'P-04-绑骨成品.{ext}.part{i:02d}'), 'wb') as g:
                    g.write(data)
                i += 1
        print(ext, 'parts', i, 'size', os.path.getsize(src))
    with open(os.path.join(OUT, 'SHA256.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    for ext in ('glb', 'blend'):
        h = hashlib.sha256()
        for fn in sorted(os.listdir(vol)):
            if fn.startswith(f'P-04-绑骨成品.{ext}.part'):
                with open(os.path.join(vol, fn), 'rb') as f:
                    for chunk in iter(lambda: f.read(1 << 20), b''):
                        h.update(chunk)
        print(ext, 'reassembly sha match',
              h.hexdigest() == lines[0 if ext == 'glb' else 1].split()[0])

if __name__ == '__main__':
    if sys.argv[1] == 'stitch':
        stitch(sys.argv[2])
    elif sys.argv[1] == 'verify':
        verify()
    elif sys.argv[1] == 'package':
        package()
