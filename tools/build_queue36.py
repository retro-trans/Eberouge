"""Build36 over delivered35: corrected ASCII queue tail and footer only."""
import argparse,json,math
from pathlib import Path
from build import update_disc
from build_ui33 import get,digest
from disc import file_table
from formats import members,unpack
from title import patch_archives_members
import font_art34,title_refresh33,dialogue_queue36
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline-dir',type=Path,default=ROOT/'work/output');p.add_argument('--write',action='store_true');a=p.parse_args()
    old=json.loads((ROOT/'docs/reviews/v0.1.35.json').read_text());sources={n:a.baseline_dir/f'Eberouge (En) v0.1.35 (Disc {n}).bin' for n in (1,2)}
    for row in old['validation']['image_checksums']:assert digest(sources[row['disc']])==row['patched_sha256']
    original=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();m=next(m for m in members(original) if m.name=='T_DES._TI')
    title=font_art34.scope(title_refresh33)['background'](unpack(original[m.offset:m.offset+m.size]),'0.1.36')
    bg=get(sources[1],'PICBG.ARC');newbg=patch_archives_members(bg,{'T_DES._TI':lambda _:title})
    exe,engine=dialogue_queue36.patch(get(sources[1],'SLPS_008.44'))
    report={'version':'0.1.36','base':'Delivered0.1.35','engine':engine,'scope':'ASCII queue decrement preserved; title footer only. No script or gameplay/stat changes.','discs':[]}
    print(json.dumps({k:v for k,v in report.items() if k!='discs'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    for n,source in sources.items():
        name=f'SLPS_008.4{n+3}';assert get(source,'PICBG.ARC')==bg and dialogue_queue36.patch(get(source,name))[0]==exe
        target=a.output/f'Eberouge (En) v0.1.36 (Disc {n}).bin';update_disc(source,target,{'PICBG.ARC':newbg,name:exe})
        assert get(target,'PICBG.ARC')==newbg and get(target,name)==exe
        kept=[]
        with source.open('rb') as sf,target.open('rb') as tf:
            before={r['path']:r for r in file_table(sf)};after={r['path']:r for r in file_table(tf)};assert before.keys()==after.keys()
            for path,row in before.items():
                if path in ('PICBG.ARC',name):continue
                assert row==after[path];size=math.ceil(row['size']/2048)*2352;sf.seek(row['lba']*2352);tf.seek(row['lba']*2352)
                for at in range(0,size,1048576):
                    count=min(1048576,size-at);assert sf.read(count)==tf.read(count),path
                kept.append(path)
        bm=list(members(bg));am=list(members(newbg));assert [m.name for m in bm]==[m.name for m in am]
        for x,y in zip(bm,am):
            if x.name!='T_DES._TI':assert bg[x.offset:x.offset+x.size]==newbg[y.offset:y.offset+y.size]
        target.with_suffix('.cue').write_text(f'FILE "{target.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':n,'image':target.name,'sha256':digest(target),'all_other_files_raw_exact':kept})
        (a.output/'queue-build.json').write_text(json.dumps(report,indent=2)+'\n');print('Disc',n,'readback and unchanged scripts/gameplay/UI/movies/audio PASS',flush=True)

if __name__=='__main__':main()
