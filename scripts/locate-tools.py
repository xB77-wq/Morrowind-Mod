from pathlib import Path
import os, shlex
root = Path('.tools').resolve()
rows = []
for key, sub, names in [('BLENDER','blender',('blender',)),('OPENMW','openmw',('openmw',)),('OPENMW_CS','openmw',('openmw-cs',)),('BSATOOL','openmw',('bsatool','openmw-bsatool')),('ESMTOOL','openmw',('esmtool','openmw-esmtool')),('NIFSKOPE','nifskope',('NifSkope','nifskope'))]:
    found = [p for p in (root/sub).rglob('*') if p.name in names and p.is_file() and os.access(p,os.X_OK)]
    if not found: raise SystemExit(f'Missing executable: {key} in {root/sub}')
    found.sort(key=lambda p: (len(p.parts), str(p)))
    rows.append(f'export {key}={shlex.quote(str(found[0]))}')
(root/'env.sh').write_text('\n'.join(rows)+'\n')
print('\n'.join(rows))
