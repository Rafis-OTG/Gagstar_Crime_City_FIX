"""Reconstruct in a new directory. No edits to existing snapshots or working files."""
from pathlib import Path
from contextlib import ExitStack
import io,hashlib,sys,zipfile,subprocess
root=Path(__file__).resolve().parent
tag=sys.argv[1]
if not tag.isalnum():raise ValueError(tag)
subprocess.run([sys.executable,str(root/'restore.py'),'G4'],check=True)
src=root/'snapshots'/tag
out=root/'restored'/tag/'roads'
with ExitStack() as stack:
 sources={}
 current=tag
 visited=set()
 while current!='G4':
  if current in visited or not current.isalnum():raise ValueError(current)
  visited.add(current)
  stage=root/'snapshots'/current
  parts=sorted(stage.glob('changes.zip.*'))
  data=stage/'changes.zip' if not parts else io.BytesIO(b''.join(p.read_bytes() for p in parts))
  changes=stack.enter_context(zipfile.ZipFile(data))
  for entry in changes.namelist():sources.setdefault(entry,changes)
  spec=stage/'parent.txt'
  current=spec.read_text(encoding='ascii').strip() if spec.is_file() else 'G4'
 base=stack.enter_context(zipfile.ZipFile(root/'restored/Gangstar_v14_G4.zip'))
 out.mkdir(parents=True,exist_ok=False)
 count=0
 for line in (src/'files.sha256').read_text(encoding='utf-8').splitlines():
  sha,name=line.split('  ',1)
  f=out/name
  if not f.resolve().is_relative_to(out):raise ValueError(name)
  data=sources.get(name,base).read(name)
  if hashlib.sha256(data).hexdigest()!=sha:raise ValueError(name)
  f.parent.mkdir(parents=True,exist_ok=True)
  with f.open('xb') as stream:stream.write(data)
  count+=1
print('OK',tag,count,out)
