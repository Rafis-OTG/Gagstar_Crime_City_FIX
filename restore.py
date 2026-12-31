"""Rebuild one or all project snapshots byte for byte with Python 3."""
import hashlib,io,json,lzma,sys,zipfile
from pathlib import Path
root=Path(__file__).resolve().parent
store=root/'checkpoints'
index=json.loads((store/'archive-index.json').read_text('utf-8'))
digest=lambda data:hashlib.sha256(data).hexdigest()
def chunks(key):
 out=bytearray()
 for line in (store/'parts.sha256').read_text().splitlines():
  sha,path=line.split()
  if not Path(path).name.startswith(key+'.'):continue
  block=(store/path).read_bytes()
  if digest(block)!=sha:raise ValueError('Damaged part '+path)
  out.extend(block)
 return out
name='Gangstar_v14_G4.zip'
base=chunks(name)
requested=sys.argv[1:] or ['G4']
if requested!=['G4']:base.extend(lzma.decompress(chunks('history.delta.xz')))
dest=root/'restored';dest.mkdir(exist_ok=True)
for path,meta in index.items():
 if 'ALL' not in requested and Path(path).stem.split('_')[-1] not in requested:continue
 if Path(path).name!=path:raise ValueError(path)
 data=b''.join(base[start:start+n] for start,n in meta['segments'])
 if digest(data)!=meta['sha256'] or len(data)!=meta['size']:raise ValueError('SHA-256 '+path)
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  if len(z.infolist())!=meta['members'] or z.testzip() is not None:raise ValueError('CRC '+path)
 dst=dest/path
 if dst.exists():
  if digest(dst.read_bytes())!=meta['sha256']:raise ValueError('Existing file differs '+str(dst))
 else:dst.write_bytes(data)
 print('OK',meta['sha256'],path)
