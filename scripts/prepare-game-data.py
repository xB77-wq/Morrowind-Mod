"""Inventory a legally obtained local Morrowind Data Files folder."""
import argparse, hashlib, json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('data',type=Path)
p.add_argument('--output',type=Path,default=Path('reports/game-data.json'))
a=p.parse_args()
if not a.data.is_dir(): p.error('Data Files directory not found')
files={f.name.casefold():f for f in a.data.iterdir() if f.is_file()}
needed=[f'{game}.{ext}' for game in ('Morrowind','Tribunal','Bloodmoon') for ext in ('esm','bsa')]
missing=[n for n in needed if n.casefold() not in files]
if missing: p.error('Missing: '+', '.join(missing))
records=[]
for n in needed:
    f=files[n.casefold()]; h=hashlib.sha256()
    with f.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024),b''): h.update(chunk)
    if f.stat().st_size == 0: p.error(f'Empty file: {n}')
    records.append({'name':f.name,'size':f.stat().st_size,'sha256':h.hexdigest()})
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(records,indent=2)+'\n')
print(f'Inventoried {len(records)} files; hashes identify files, not proof of vanilla integrity.')
