"""Scoped35 over delivered34: tooltip art, confirmation and version footer only."""
import argparse,json,math
from pathlib import Path
from build import update_disc
from build_ui33 import get,digest
from disc import file_table
from formats import members,unpack
from title import patch_archives_members
import font_art34,title_refresh33,plan_labels35 as labels
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline-dir',type=Path,default=ROOT/'work/output');p.add_argument('--write',action='store_true');a=p.parse_args()
    old=json.loads((ROOT/'docs/reviews/v0.1.34.json').read_text());sources={n:a.baseline_dir/f'Eberouge (En) v0.1.34 (Disc {n}).bin' for n in (1,2)}
    for row in old['validation']['image_checksums']:assert digest(sources[row['disc']])==row['patched_sha256']
    wi=get(sources[1],'PICWI.ARC');edits={name:(lambda raw,name=name:labels.texture(raw,name)[0]) for name in ('IPLNF._TI','ISELACTF._TI')}
    newwi=patch_archives_members(wi,edits)
    original=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();m=next(m for m in members(original) if m.name=='T_DES._TI')
    title=font_art34.scope(title_refresh33)['background'](unpack(original[m.offset:m.offset+m.size]),'0.1.35')
    bg=get(sources[1],'PICBG.ARC');newbg=patch_archives_members(bg,{'T_DES._TI':lambda _:title})
    exe,engine=labels.patched_exe(get(sources[1],'SLPS_008.44'))
    report={'version':'0.1.35','base':'Delivered0.1.34','UI_labels':15,'changed_window_members':list(edits),'engine':engine,'discs':[]}
    print(json.dumps({k:v for k,v in report.items() if k!='discs'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    for n,source in sources.items():
        name=f'SLPS_008.4{n+3}'
        assert get(source,'PICWI.ARC')==wi and get(source,'PICBG.ARC')==bg and labels.patched_exe(get(source,name))[0]==exe
        target=a.output/f'Eberouge (En) v0.1.35 (Disc {n}).bin'
        update_disc(source,target,{'PICWI.ARC':newwi,'PICBG.ARC':newbg,name:exe})
        for filename,expected in [('PICWI.ARC',newwi),('PICBG.ARC',newbg),(name,exe)]:assert get(target,filename)==expected
        unchanged=[]
        with source.open('rb') as sf,target.open('rb') as tf:
            before={r['path']:r for r in file_table(sf)};after={r['path']:r for r in file_table(tf)};assert before.keys()==after.keys()
            for path,row in before.items():
                if path in ('PICWI.ARC','PICBG.ARC',name):continue
                assert row==after[path];size=math.ceil(row['size']/2048)*2352;sf.seek(row['lba']*2352);tf.seek(row['lba']*2352)
                for at in range(0,size,1048576):
                    count=min(1048576,size-at);assert sf.read(count)==tf.read(count),path
                unchanged.append(path)
        # Only the named TIM members may differ, preserving resource ordering.
        for before,after,names in [(wi,newwi,set(edits)),(bg,newbg,{'T_DES._TI'})]:
            bm=list(members(before));am=list(members(after));assert [m.name for m in bm]==[m.name for m in am]
            for x,y in zip(bm,am):
                if x.name not in names:assert before[x.offset:x.offset+x.size]==after[y.offset:y.offset+y.size],x.name
        target.with_suffix('.cue').write_text(f'FILE "{target.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':n,'image':target.name,'sha256':digest(target),'all_other_files_raw_exact':unchanged})
        (a.output/'plan-build.json').write_text(json.dumps(report,indent=2)+'\n')
        print('Disc',n,'exact changed-member readback and unchanged scripts/movies/audio PASS',flush=True)

if __name__=='__main__':main()
