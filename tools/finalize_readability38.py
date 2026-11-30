"""Apply the final three-section frame-width fix to both verified candidate images."""
import argparse,json
from pathlib import Path
from build import update_disc
from build_ui33 import get,digest
from disc import file_table
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 src=ROOT/'work/source/readability38-candidate-v2';out=ROOT/'work/source/readability38-candidate-v3';exe=(ROOT/'work/source/readability38-menus-v5/engine.exe').read_bytes()
 print(json.dumps({'output':str(out),'scope':'Only executable frame-section widths changed. All other sector bytes retained from candidate2; same payload/ISO/disc bounds.'},indent=2),flush=True)
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True);report=json.loads((src/'readability-build.json').read_text());report['final_engine']='readability38-menus-v5';report['frame_sections']='Top, middle and bottom all follow measured width.'
 for row in report['discs']:
  disc=row['disc'];before=src/row['image'];after=out/row['image'];name=f'SLPS_008.4{disc+3}';oldexe=get(before,name);assert len(exe)==len(oldexe)
  update_disc(before,after,{name:exe});assert get(after,name)==exe
  with before.open('rb') as b,after.open('rb') as n:
   bt=file_table(b);assert bt==file_table(n);r=next(r for r in bt if r['path']==name);lo=r['lba']*2352;hi=lo+((r['size']+2047)//2048)*2352
   b.seek(0);n.seek(0);offset=0
   while True:
    bb=b.read(2352);nb=n.read(2352)
    if not bb:assert not nb;break
    if not lo<=offset<hi:assert bb==nb,offset
    offset+=2352
  assert before.stat().st_size==after.stat().st_size;row['sha256']=digest(after);after.with_suffix('.cue').write_bytes(before.with_suffix('.cue').read_bytes());print('Disc',disc,'EXE-only delta verified',flush=True)
 (out/'readability-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
