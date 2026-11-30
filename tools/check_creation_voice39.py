"""Independent changed-member, geometry, pixel-band and raw-sector checks."""
import argparse,hashlib,json,math
from pathlib import Path
from build_ui33 import get
from formats import members,unpack
from tim import parse
from disc import file_table
from cdsector import self_test
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();report=json.loads((ROOT/'work/source/creation-voice39-candidate-v2/creation-voice-build.json').read_text());allowed=set(report['changed_members']);results=[];plans=[]
 for d in (1,2):
  old=ROOT/f'work/output/Eberouge (En) v0.1.38 (Disc {d}).bin';new=ROOT/f'work/source/creation-voice39-candidate-v2/Eberouge (En) v0.1.39 (Disc {d}).bin';ba=get(old,'PICBG.ARC');na=get(new,'PICBG.ARC');bm={m.name:m for m in members(ba)};nm={m.name:m for m in members(na)};assert list(bm)==list(nm);changed=[]
  for name in bm:
   b=ba[bm[name].offset:bm[name].offset+bm[name].size];n=na[nm[name].offset:nm[name].offset+nm[name].size]
   if b==n:continue
   changed.append(name);assert name in allowed;rb=unpack(b);rn=unpack(n);bt=parse(rb,0);nt=parse(rn,0);assert rb[:bt['data_off']]==rn[:nt['data_off']] and (bt['w'],bt['h'],bt['bpp'])==(320,224,16)
   rect=next((r['caption_rectangle'] for r in report['layouts'] if r['resource']==name),(260,200,320,224))
   for y in range(224):
    for x in range(320):
     off=bt['data_off']+2*(y*320+x)
     if not(rect[0]<=x<rect[2] and rect[1]<=y<rect[3]):assert rb[off:off+2]==rn[off:off+2],(name,x,y)
     assert rb[off+1]&128==rn[off+1]&128
  assert set(changed)==allowed
  sectors=[]
  with old.open('rb') as b,new.open('rb') as n:
   table=file_table(b);assert table==file_table(n);row=next(r for r in table if r['path']=='PICBG.ARC');b.seek(row['lba']*2352);n.seek(row['lba']*2352)
   for lba in range(row['lba'],row['lba']+math.ceil(row['size']/2048)):
    if b.read(2352)!=n.read(2352):sectors.append(lba)
  results.append({'disc':d,'changed_members':changed,'raw_changed_sectors':len(sectors),'geometry_STP_and_pixels_outside_bands_exact':True});plans.append((new,sectors))
 print(json.dumps({'output':'work/source/creation-voice39-static-v2/checks.json','discs':results,'scope':'Complete archive comparison and bounded native pixels; --write checks every changed sector EDC/ECC and records proof.'},indent=2),flush=True)
 if not a.write:return
 for (image,sectors),r in zip(plans,results):assert self_test(image,sectors)==len(sectors);r['changed_sector_EDC_ECC']='PASS';print('Disc',r['disc'],'parity PASS',flush=True)
 out=ROOT/'work/source/creation-voice39-static-v2';assert not out.exists();out.mkdir(parents=True);(out/'checks.json').write_text(json.dumps({'version':'0.1.39','status':'PASS','discs':results},indent=2)+'\n')
if __name__=='__main__':main()
