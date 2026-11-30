"""Check new non-movie sectors; movie parity has separate complete encode audits."""
import argparse,json
from pathlib import Path
from disc import file_table
from cdsector import self_test
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();plans=[]
 for disc in (1,2):
  old=ROOT/f'work/output/Eberouge (En) v0.1.37 (Disc {disc}).bin';new=ROOT/f'work/source/readability38-candidate-v3/Eberouge (En) v0.1.38 (Disc {disc}).bin'
  changed=[]
  with old.open('rb') as b,new.open('rb') as n:
   rows=file_table(n)
   for r in rows:
    if r['path'].endswith('.STR'):continue
    b.seek(r['lba']*2352);n.seek(r['lba']*2352)
    for lba in range(r['lba'],r['lba']+(r['size']+2047)//2048):
     if b.read(2352)!=n.read(2352):changed.append(lba)
  plans.append((disc,new,changed))
 print(json.dumps({'changed_nonmovie_sectors':[{'disc':d,'count':len(c)} for d,n,c in plans],'scope':'Check EDC/ECC against independently rebuilt raw sectors; reuse hash-bound eleven movie encode parity audits.'},indent=2),flush=True)
 if not a.write:return
 report=[]
 for disc,new,changed in plans:
  assert self_test(new,changed)==len(changed);report.append({'disc':disc,'nonmovie_changed_sectors':len(changed),'status':'PASS'});print('Disc',disc,'nonmovie parity PASS',flush=True)
 out=ROOT/'work/source/readability38-parity-v1';assert not out.exists();out.mkdir(parents=True);(out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
