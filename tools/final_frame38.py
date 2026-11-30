"""EXE-only final frame-art correction; retain every other candidate3 sector."""
import argparse,json
from pathlib import Path
from build import update_disc
from build_ui33 import get,digest
from disc import file_table
from cdsector import self_test
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();src=ROOT/'work/source/readability38-candidate-v3';out=ROOT/'work/source/readability38-candidate-v5';exe=(ROOT/'work/source/readability38-menus-v8/engine.exe').read_bytes()
 print(json.dumps({'output':str(out),'scope':'Only EXE frame scaling/inner fill correction. Unchanged12KiB reservation,0x2600 payload, disc/ISO boundaries. All other raw sectors exact candidate3; check new EXE sector parity.'},indent=2),flush=True)
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True);report=json.loads((src/'readability-build.json').read_text());report['final_engine']='readability38-menus-v8';report['frame_sections']='Full source sprites scaled to measured width; right caps and16-bit vertical scale retained, inner fill bounded.'
 for row in report['discs']:
  disc=row['disc'];before=src/row['image'];after=out/row['image'];name=f'SLPS_008.4{disc+3}';assert len(exe)==len(get(before,name));update_disc(before,after,{name:exe});assert get(after,name)==exe;changed=[]
  with before.open('rb') as b,after.open('rb') as n:
   table=file_table(b);assert table==file_table(n);r=next(r for r in table if r['path']==name);lo=r['lba'];hi=lo+(r['size']+2047)//2048;b.seek(0);n.seek(0);lba=0
   while True:
    bb=b.read(2352);nb=n.read(2352)
    if not bb:assert not nb;break
    if bb!=nb:assert lo<=lba<hi;changed.append(lba)
    lba+=1
  assert self_test(after,changed)==len(changed);assert before.stat().st_size==after.stat().st_size;row['sha256']=digest(after);row['final_EXE_changed_sector_parity']=len(changed);after.with_suffix('.cue').write_bytes(before.with_suffix('.cue').read_bytes());print('Disc',disc,'EXE-only/parity PASS',len(changed),flush=True)
 (out/'readability-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
