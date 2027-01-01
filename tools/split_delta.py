from pathlib import Path
import sys
d=Path("gitstage/snapshots")/sys.argv[1]
src=d/'changes.zip'
with src.open('rb') as f:
 n=0
 while buf:=f.read(5000000):
  (d/('changes.zip.%03d'%n)).write_bytes(buf);n+=1
assert src.read_bytes()==b''.join(p.read_bytes() for p in sorted(d.glob("changes.zip.*")))
src.rename('history.'+sys.argv[1]+'.zip')
