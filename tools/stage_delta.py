from pathlib import Path
import sys,hashlib,zipfile,shutil,json
tag=sys.argv[1]
src=Path('deliver/Gangstar_v14_'+tag+'.zip');root=Path('gitstage')
dst=root/'snapshots'/tag;dst.mkdir(parents=True,exist_ok=True)
base=Path('recovered/Gangstar_v14_G4.zip')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(src) as z,zipfile.ZipFile(dst/'changes.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7) as new:
 o={x.filename:x for x in old.infolist()}
 hashes={}
 for e in z.infolist():
  b=z.read(e);name=e.filename
  hashes[name]=hashlib.sha256(b).hexdigest()
  if name not in o or old.read(name)!=b:new.writestr(name,b)
 for suffix in ['','L']:
  f='checks/'+tag+suffix+'.jar'
  if f in hashes:
   (root/'builds/v14'/f.split('/')[-1]).write_bytes(z.read(f))
 for name in ['PROJECT_STATE.md','checks/'+tag+'.patch','checks/'+tag+'.md','TEST_REPORT.md','CHANGELOG.md','ENGINE_KNOWLEDGE_v14.md','README_build.md']:
  if name in hashes:
   dest=root/name if name in ['PROJECT_STATE.md','TEST_REPORT.md','CHANGELOG.md','ENGINE_KNOWLEDGE_v14.md','README_build.md'] else dst/Path(name).name
   dest.write_bytes(z.read(name))
 for name in hashes:
  if name.startswith('maps/'): (root/name).write_bytes(z.read(name))
(dst/'files.sha256').write_text(''.join(f'{v}  {k}\n' for k,v in hashes.items()))
print('files',len(hashes),'changed',len(new.namelist()),'delta', (dst/'changes.zip').stat().st_size)
