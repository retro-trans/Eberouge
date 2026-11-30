"""Promote only final candidate3 images bound to the verified local package."""
import argparse,json,shutil
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();source=(ROOT/'work/source/readability38-candidate-v5').resolve();out=(ROOT/'work/output').resolve();moves=[]
 with ZipFile(out/'Eberouge_v0.1.38.zip') as z:
  assert z.testzip() is None;review=json.loads(z.read('docs/reviews/v0.1.38.json'));assert review==json.loads((ROOT/'docs/reviews/v0.1.38.json').read_text());assert review['validation']['all_eight_requests_verified']
  for row in json.loads(z.read('patches/checksums.json')):
   image=source/f'Eberouge (En) v0.1.38 (Disc {row["disc"]}).bin';assert digest(image)==row['patched_sha256']
   for path in [image,image.with_suffix('.cue')]:
    path.resolve().relative_to(source);dest=(out/path.name).resolve();dest.relative_to(out);assert not dest.exists()
    if path.suffix=='.cue':assert path.read_bytes()==z.read('patches/'+path.name)
    moves.append((path,dest))
 print(json.dumps({'moves':[[str(x),str(y)] for x,y in moves],'scope':'Only final verified38 images/CUEs; retention is separate.'},indent=2),flush=True)
 if not a.write:return
 for src,dest in moves:src.replace(dest)
 shutil.copy2(source/'readability-build.json',out/'readability-build.json')
if __name__=='__main__':main()
