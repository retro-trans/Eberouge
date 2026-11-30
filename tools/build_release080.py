"""Identify the verified43 cumulative build as public0.8.0; footer-only overlay."""
import argparse,json,math
from pathlib import Path
from build_ui33 import get,digest
from build import update_disc
from formats import members,pack,unpack
from build_readability38 import compact
from tim import parse,to_image
from cdsector import self_test
from disc import file_table
import font_art34,title_refresh33
ROOT=Path(__file__).resolve().parents[1]
VERSION='0.8.0';OUT=ROOT/'work/source/release080-candidate-v1';ART=ROOT/'work/ui/release080-v1'
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();images={d:ROOT/f'work/output/Eberouge (En) v0.1.43 (Disc {d}).bin' for d in (1,2)}
    for row in json.loads((ROOT/'docs/reviews/v0.1.43.json').read_text())['validation']['image_checksums']:assert digest(images[row['disc']])==row['patched_sha256']
    old=get(images[1],'PICBG.ARC');m=next(m for m in members(old) if m.name=='T_DES._TI');before=unpack(old[m.offset:m.offset+m.size]);new=font_art34.scope(title_refresh33)['background'](title_refresh33.source('PICBG.ARC',m.name),VERSION)
    bt,nt=parse(before,0),parse(new,0);assert before[:bt['data_off']]==new[:nt['data_off']];changed=0
    for y in range(224):
        for x in range(320):
            i=(y*320+x)*2
            if bt['data'][i:i+2]!=nt['data'][i:i+2]:assert 260<=x<320 and 200<=y<224;changed+=1
            assert bt['data'][i+1]&128==nt['data'][i+1]&128
    backgrounds=compact(old,{m.name:pack(new,old[m.offset+4:m.offset+8])});idx={r.name:r for r in members(backgrounds)}
    for r in members(old):
        if r.name!='T_DES._TI':s=idx[r.name];assert old[r.offset:r.offset+r.size]==backgrounds[s.offset:s.offset+s.size]
    report={'version':VERSION,'baseline':'Verified0.1.43','scope':'Title version footer only. Existing scripts, fonts, UI, voices, movies, saves and executable remain exact43.','changed_title_pixels':changed,'discs':[]}
    print(json.dumps({'output':str(OUT),'art':str(ART),**report},indent=2),flush=True)
    if not a.write:return
    assert not OUT.exists() and not ART.exists();OUT.mkdir(parents=True);ART.mkdir(parents=True);to_image(nt).save(ART/'title.png');to_image(nt).resize((960,672)).save(ART/'title-large.png');(ART/'layout.json').write_text(json.dumps(report,indent=2)+'\n')
    for d,source in images.items():
        assert get(source,'PICBG.ARC')==old;dest=OUT/f'Eberouge (En) v{VERSION} (Disc {d}).bin';update_disc(source,dest,{'PICBG.ARC':backgrounds});assert get(dest,'PICBG.ARC')==backgrounds
        with source.open('rb') as bf,dest.open('rb') as nf:
            table=file_table(bf);assert table==file_table(nf);extent=next(r for r in table if r['path']=='PICBG.ARC');lo=extent['lba']*2352;hi=lo+math.ceil(extent['size']/2048)*2352;bf.seek(0);nf.seek(0);off=0;sectors=[]
            while True:
                b,n=bf.read(2352),nf.read(2352)
                if not b:assert not n;break
                if b!=n:assert lo<=off<hi;sectors.append(off//2352)
                off+=2352
        assert source.stat().st_size==dest.stat().st_size and self_test(dest,sectors)==len(sectors)
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':d,'sha256':digest(dest),'bytes':dest.stat().st_size,'changed_sectors':sectors,'EDC_ECC':'PASS','all_other_raw_sectors_exact43':True,'ISO_table_unchanged':True});print('Disc',d,'footer/readback/parity PASS',flush=True)
    (OUT/'release-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
