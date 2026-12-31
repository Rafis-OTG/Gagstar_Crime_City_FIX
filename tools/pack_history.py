from pathlib import Path
import hashlib,zipfile,io,json,lzma
p=Path("gitstage/checkpoints")
h=lambda b:hashlib.sha256(b).hexdigest()
originals=sorted(Path('recovered').glob("Gangstar_v14*.zip"),key=lambda x:-x.stat().st_size)
assert originals[0].stem.endswith('_G4') and len(originals)==16
memo={};stream=bytearray();index={}
for f in originals:
 b=f.read_bytes();mode=f==originals[0]
 if mode:stream.extend(b)
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()==None
 offsets=[i.header_offset for i in z.infolist()]+[z.start_dir,len(b)]
 assert offsets[0]==0 and sorted(offsets)==offsets
 blocks=[]
 for start,end in zip(offsets,offsets[1:]):
  buf=b[start:end];k=h(buf)
  if k not in memo:
   memo[k]=(start if mode else len(stream),len(buf))
   if not mode:stream.extend(buf)
  off,n=memo[k]
  if blocks and blocks[-1][0]+blocks[-1][1]==off:blocks[-1][1]+=n
  else:blocks.append([off,n])
 assert h(b''.join(stream[x:x+l] for x,l in blocks))==h(b)
 index[f.name]=dict(sha256=h(b),size=len(b),members=len(z.infolist()),segments=blocks)
 print(f.name,len(b),len(stream))
lb=originals[0].stat().st_size
(p/'archive-index.json').write_text(json.dumps(index,separators=(',',':')))
(p/'SHA256SUMS').write_text(''.join(f"{e['sha256']}  {f}\n" for f,e in index.items()))
(p/'history.delta.xz').write_bytes(lzma.compress(stream[lb:],preset=3))
