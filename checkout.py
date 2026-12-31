"""Recover a project snapshot in a new directory without changing existing files."""
from pathlib import Path
import io,hashlib,sys,zipfile,subprocess
root=Path(__file__).resolve().parent
tag=sys.argv[1]
assert tag.isalnum()
subprocess.run([sys.executable,str(root/'restore.py'),'G4'],check=True)
src=root/'snapshots'/tag
out=root/'restored'/tag/'roads'
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(root/'restored/Gangstar_v14_G4.zip') as base, zipfile.ZipFile(src/'changes.zip' if (src/'changes.zip').exists() else io.BytesIO(b''.join(p.read_bytes() for p in sorted(src.glob('changes.zip.*'))))) as changes:
 names=set(changes.namelist())
 for line in (src/'files.sha256').read_text(encoding='utf-8').splitlines():
  sha,name=line.split('  ',1)
  f=out/name
  if not f.resolve().is_relative_to(out):raise ValueError(name)
  data=(changes if name in names else base).read(name)
  if hashlib.sha256(data).hexdigest()!=sha:raise ValueError(name)
  f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
print('OK',tag,out)
