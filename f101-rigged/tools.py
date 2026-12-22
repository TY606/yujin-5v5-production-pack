#!/usr/bin/env python3
# stitch / export-verify / package helpers. Usage: tools.py stitch CODE MODE | verify CODE | package CODE
import os, sys, json, struct, hashlib, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CHARS, BASE, outdir, stagedir

def stitch(code, mode):
    from PIL import Image
    out = outdir(code); cfg = CHARS[code]
    names = {'front': f'{code}-绑骨-正面2400.png', 'pose': f"{code}-绑骨-{cfg['pose_name']}2400.png",
             'topo': f'{code}-白膜拓扑线框2400.png'}
    strips = [Image.open(os.path.join(out, f'.strip-{mode}-{i}.png')) for i in range(4)]
    print(mode, [s.size for s in strips])
    W = strips[0].width; H = sum(s.height for s in strips)
    img = Image.new('RGB', (W, H)); y = 0
    for s in reversed(strips):
        img.paste(s.convert('RGB'), (0, y)); y += s.height
    img.save(os.path.join(out, names[mode]))
    print('STITCHED', names[mode], img.size)
    for i in range(4): os.remove(os.path.join(out, f'.strip-{mode}-{i}.png'))

def verify(code):
    p = os.path.join(outdir(code), f'{code}-绑骨成品.glb')
    with open(p, 'rb') as f:
        magic, ver, length = struct.unpack('<III', f.read(12))
        clen, ctype = struct.unpack('<II', f.read(8))
        gltf = json.loads(f.read(clen))
    skins = gltf.get('skins', [])
    joints = skins[0]['joints'] if skins else []
    nodes = gltf.get('nodes', [])
    print('GLB', p, os.path.getsize(p), 'magic ok', magic == 0x46546C67)
    print('skins', len(skins), 'joints', len(joints), [nodes[j].get('name') for j in joints])
    print('meshes', len(gltf.get('meshes', [])), 'materials', [m.get('name') for m in gltf.get('materials', [])])
    attrs = gltf['meshes'][0]['primitives'][0]['attributes']
    print('attrs', sorted(attrs.keys()))
    for prim in gltf['meshes'][0]['primitives']:
        acc = gltf['accessors'][prim['attributes']['POSITION']]
        print('prim mat', prim.get('material'), 'verts', acc['count'], 'min', acc.get('min'), 'max', acc.get('max'))

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()

def package(code):
    cfg = CHARS[code]; out = outdir(code); stage = stagedir(code)
    os.makedirs(stage, exist_ok=True)
    # split volumes 45MB in stage/分卷
    vol = os.path.join(stage, '分卷')
    if os.path.isdir(vol): shutil.rmtree(vol)
    os.makedirs(vol)
    lines = []
    for ext in ('glb', 'blend'):
        src = os.path.join(out, f'{code}-绑骨成品.{ext}')
        lines.append(f'{sha(src)}  {code}-绑骨成品.{ext}')
        with open(src, 'rb') as f:
            i = 0
            while True:
                data = f.read(45 * 1024 * 1024)
                if not data: break
                with open(os.path.join(vol, f'{code}-绑骨成品.{ext}.part{i:02d}'), 'wb') as g: g.write(data)
                i += 1
        print(ext, 'parts', i, 'size', os.path.getsize(src))
    with open(os.path.join(stage, 'SHA256.txt'), 'w') as f: f.write('\n'.join(lines) + '\n')
    with open(os.path.join(out, 'SHA256.txt'), 'w') as f: f.write('\n'.join(lines) + '\n')
    # copy renders / previews / result / textures / design / kit / scripts
    for fn in os.listdir(out):
        if fn.endswith(('.png', '.json', '.md', '.py', '.sh', '.log')) or fn == 'SHA256.txt':
            shutil.copy2(os.path.join(out, fn), os.path.join(stage, fn))
    for d in ('材质贴图_PBR', '原始设计图', '组件视角与文档', '白膜拓扑图'):
        src = os.path.join(out, d)
        if os.path.isdir(src):
            dst = os.path.join(stage, d)
            if os.path.isdir(dst): shutil.rmtree(dst)
            shutil.copytree(src, dst)
    # verify reassembly hash
    for ext in ('glb', 'blend'):
        h = hashlib.sha256()
        for fn in sorted(os.listdir(vol)):
            if fn.startswith(f'{code}-绑骨成品.{ext}.part'):
                with open(os.path.join(vol, fn), 'rb') as f:
                    for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
        print(ext, 'reassembly sha match', h.hexdigest() == lines[0 if ext == 'glb' else 1].split()[0])
    total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(stage) for f in fs)
    print('STAGE', stage, 'bytes', total)

if __name__ == '__main__':
    cmd = sys.argv[1]; code = sys.argv[2]
    if cmd == 'stitch': stitch(code, sys.argv[3])
    elif cmd == 'verify': verify(code)
    elif cmd == 'package': package(code)
