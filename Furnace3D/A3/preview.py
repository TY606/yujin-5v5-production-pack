"""Install the local preview maps without overwriting edits or 2K originals."""
from pathlib import Path
from zipfile import ZipFile
import hashlib, json
root = Path(__file__).resolve().parent
expected = json.loads((root/'preview-hashes.json').read_text(encoding='utf-8'))
original = json.loads((root/'manifest.json').read_text(encoding='utf-8'))
assert expected.keys() == original.keys()
data = {}
for i in range(1,4):
    with ZipFile(root/f'Maps-{i}.zip') as archive:
        for entry in archive.namelist():
            name = Path(entry).name
            if name not in expected or name in data:
                raise ValueError(entry)
            payload = archive.read(entry)
            if hashlib.sha256(payload).hexdigest() != expected[name]:
                raise ValueError(entry)
            data[name] = payload
if expected.keys() != data.keys():
    raise ValueError('Missing preview maps')
(root/'Maps').mkdir(exist_ok=True)
for name, payload in data.items():
    dst = root/'Maps'/name
    if dst.exists():
        if hashlib.sha256(dst.read_bytes()).hexdigest() not in (expected[name],original[name][-1]):
            raise ValueError('Preserving unknown local file '+str(dst))
        continue
    with dst.open('xb') as f:
        f.write(payload)
print('Checked', len(data), 'maps.')
