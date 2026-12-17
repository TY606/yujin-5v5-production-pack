"""Fetch verified originals beside the blend files, or use local ZIPs with --source DIR. Python 3.9+."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
from zipfile import ZipFile
import hashlib,struct,io,os,json,sys,argparse
ROOT=Path(__file__).resolve().parent
PIN='3706afcee63b08e1c6f429ad5e0f1c682d5d1406'
BASE='https://raw.githubusercontent.com/TY606/yujin-texture-assets/'+PIN+'/'
def setup():
 parser=argparse.ArgumentParser()
 parser.add_argument('--source',type=Path,help='Folder with unmodified zip volumes from the texture repository')
 parser.add_argument('--verify',action='store_true',help='Read-only verification of local 2K maps')
 args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
 index=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'));pending={}
 for name,(archive,oid,full,digest) in index.items():
  if not Path(name).name==name or '/' in archive or '\\' in archive or not name.endswith('.png'):raise ValueError(name)
  dst=ROOT/'Maps'/name
  if dst.is_file():
   content=dst.read_bytes()
   if hashlib.sha256(content).hexdigest()==digest:continue
   if not content.startswith(b'\x89PNG\r\n\x1a\n') or struct.unpack('>II',content[16:24])!=(512,512) or hashlib.sha256(content).hexdigest()!=PREVIEWS.get(name):
    raise ValueError('Unknown local file, move aside to preserve edits: '+str(dst))
  pending.setdefault((archive,oid),[]).append((dst,full,digest))
 if args.verify and pending:raise RuntimeError('Missing 2K maps: '+str(sum(map(len,pending.values()))))
 if pending:(ROOT/'Maps').mkdir(exist_ok=True)
 for (archive,oid),entries in pending.items():
  print('Loading',archive,flush=True)
  if args.source:raw=(args.source/archive).read_bytes()
  else:
   with urlopen(BASE+quote(archive),timeout=180) as f:raw=f.read()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()!=oid:raise ValueError('Archive hash mismatch '+archive)
  with ZipFile(io.BytesIO(raw)) as z:
   for dst,full,digest in entries:
    data=z.read(full)
    if hashlib.sha256(data).hexdigest()!=digest:raise ValueError(full)
    tmp=dst.with_suffix('.png.tmp');tmp.write_bytes(data);os.replace(tmp,dst)
 print('Verified',len(index),'original maps.')
if __name__=='__main__':
 PREVIEWS=json.loads((ROOT/'preview-hashes.json').read_text(encoding='utf-8'))
 setup()
