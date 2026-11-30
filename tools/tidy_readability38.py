"""Preserve legacy output-only metadata under source; keep the testing folder current."""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=(ROOT/'work/output').resolve();archive=(ROOT/'work/source/legacy-output-metadata').resolve();archive.relative_to(ROOT.resolve());rows=[]
 names=['combined-candidate-v0.1.31','layout-candidate-v0.1.28','layout-candidate-v0.1.29','movie-candidate-v0.1.32','name-candidate-v0.1.25','name-candidate-v0.1.26']
 for name in names:
  src=(out/name).resolve();dest=(archive/name).resolve();src.relative_to(out);dest.relative_to(archive);assert src.is_dir() and not dest.exists()
  files={}
  for path in src.rglob('*'):
   path.resolve().relative_to(src)
   if path.is_file():assert path.suffix in ('.json','.txt');files[path.relative_to(src).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
  rows.append({'from':str(src),'to':str(dest),'files':files})
 print(json.dumps({'moves':rows,'scope':'Move only six explicitly listed metadata folders inside the workspace. Preserve every file; no image/patch deletion.'},indent=2))
 if not a.write:return
 archive.mkdir(parents=True,exist_ok=True);manifest=archive/'moves-v0138.json';assert not manifest.exists()
 for row in rows:
  src=Path(row['from']);dest=Path(row['to']);src.replace(dest)
  for name,h in row['files'].items():assert hashlib.sha256((dest/name).read_bytes()).hexdigest()==h
 manifest.write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()
