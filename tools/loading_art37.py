"""Inventory the original loading-card family; dry-run before extraction."""
import argparse,hashlib,json,struct
from pathlib import Path
from formats import members,unpack
from tim import parse,to_image
ROOT=Path(__file__).resolve().parents[1]
NAMES=['DRANOI._TI','HOLDEN1._TI','HOLDEN2._TI','HOLDEN3._TI','RABISIT._TI']
DEST=ROOT/'work/ui/loading37-v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    arc=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();assert arc==(ROOT/'work/source/d2/PICBG.ARC').read_bytes()
    exe=(ROOT/'work/source/d1/SLPS_008.44').read_bytes();base=0x8000f800
    ptrs=struct.unpack_from('<3I',exe,0x8005154c-base)
    choices=[exe[v-base:v-base+16].split(b'\0')[0].decode('ascii') for v in ptrs]
    assert choices==['DRANOI','HOLDEN3','RABISIT']
    entries=[];payload=[]
    for name in NAMES:
        m=next(m for m in members(arc) if m.name==name);raw=unpack(arc[m.offset:m.offset+m.size]);t=parse(raw,0)
        assert (t['w'],t['h'],t['bpp'])==(320,224,16)
        entries.append({'member':name,'source_tim_sha256':sha(raw),'size':[t['w'],t['h']],'bpp':t['bpp'],'vram':[t['x'],t['y']],'tim_bytes':len(raw)})
        payload.append((name,to_image(t)))
    report={'version':'0.1.37','disc_source_archives_identical':True,'original_archive_sha256':sha(arc),'native_selector_table':'0x8005154c','native_choices':choices,'related_hugging_variants':['HOLDEN1','HOLDEN2'],'assets':entries}
    print(json.dumps(report,indent=2))
    if not a.write:return
    out=DEST/'source';assert not out.exists();out.mkdir(parents=True)
    for name,im in payload:im.save(out/(name+'.png'))
    (DEST/'inventory.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
