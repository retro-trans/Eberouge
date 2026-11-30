"""Build scoped34 over delivered33, optionally replacing movie caption fonts."""
import argparse,hashlib,json,math
from pathlib import Path
from build import update_disc
from build_ui33 import get,digest
from disc import file_table,read_form1
from formats import members
from title import patch_archives_members
import font_art34 as art
import font_engine34 as engine
import intro_layer
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--movies',type=Path)
    p.add_argument('--baseline-dir',type=Path,default=ROOT/'work/output')
    p.add_argument('--write',action='store_true');a=p.parse_args()
    oldreview=json.loads((ROOT/'docs/reviews/v0.1.33.json').read_text());checks=oldreview['validation']['image_checksums']
    baseline={n:a.baseline_dir/f'Eberouge (En) v0.1.33 (Disc {n}).bin' for n in (1,2)}
    for row in checks:assert digest(baseline[row['disc']])==row['patched_sha256']
    original_bg=(ROOT/'work/source/d1/PICBG.ARC').read_bytes()
    original_wi=(ROOT/'work/source/d1/PICWI.ARC').read_bytes()
    bgedits={}
    from formats import unpack
    edits=art.background_edits(original_bg)
    for row in members(original_bg):
        if row.name in edits:bgedits[row.name]=edits[row.name](unpack(original_bg[row.offset:row.offset+row.size]))
    wisedits={}
    edits=art.window_edits()
    for row in members(original_wi):
        if row.name in edits:wisedits[row.name]=edits[row.name](unpack(original_wi[row.offset:row.offset+row.size]))
    bg=patch_archives_members(get(baseline[1],'PICBG.ARC'),{k:(lambda _,v=v:v) for k,v in bgedits.items()})
    wi=patch_archives_members(get(baseline[1],'PICWI.ARC'),{k:(lambda _,v=v:v) for k,v in wisedits.items()})
    ch=patch_archives_members(get(baseline[1],'PICCH.ARC'),{f'SB{i:04d}._TI':(lambda raw,text=r['english']:art.caption(raw,text)) for i,r in enumerate(intro_layer.cues(),1)})
    exe,plan=engine.patched_exe(get(baseline[1],'SLPS_008.44'))
    movies=None
    if a.movies:
        movies={r['clip']:r for r in json.loads((a.movies/'manifest.json').read_text())}
        assert len(movies)==11
        for clip,r in movies.items():
            assert digest(a.movies/clip/(clip+'.STR'))==r['sha256']
            assert r['nonvideo_audio_byte_exact'] and r['encoding']=='full' and r['native_max_declared_RLE_words']<=17408
    report={'version':'0.1.34','base':'Delivered0.1.33','engine':plan,'backgrounds':sorted(bgedits),'windows':sorted(wisedits),
            'intro_caption_count':16,'movie_font':'Fusion Pixel12' if movies else 'Unchanged33 (UI-only preview)',
            'script_changes':False,'discs':[]}
    print(json.dumps({k:v for k,v in report.items() if k!='engine'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    for n,source in baseline.items():
        assert get(source,'PICBG.ARC')==get(baseline[1],'PICBG.ARC') and get(source,'PICWI.ARC')==get(baseline[1],'PICWI.ARC')
        assert get(source,'PICCH.ARC')==get(baseline[1],'PICCH.ARC')
        other_exe,_=engine.patched_exe(get(source,f'SLPS_008.4{n+3}'));assert other_exe==exe
        dest=a.output/f'Eberouge (En) v0.1.34 (Disc {n}).bin'
        update_disc(source,dest,{'PICBG.ARC':bg,'PICWI.ARC':wi,'PICCH.ARC':ch,f'SLPS_008.4{n+3}':exe})
        kept=[]
        with source.open('rb') as before,dest.open('r+b') as after:
            rows={r['path']:r for r in file_table(before)};current={r['path']:r for r in file_table(after)}
            for name,row in rows.items():
                if name.endswith('.STR'):
                    assert row==current[name];length=math.ceil(row['size']/2048)*2352
                    before.seek(row['lba']*2352);old=before.read(length)
                    if movies:
                        clip=Path(name).stem;new=(a.movies/clip/(clip+'.STR')).read_bytes();assert len(new)==length
                        after.seek(row['lba']*2352);after.write(new)
                        expected=movies[clip]['sha256']
                    else:new=old;expected=hashlib.sha256(old).hexdigest()
                    after.seek(row['lba']*2352);assert hashlib.sha256(after.read(length)).hexdigest()==expected
                    kept.append({'path':name,'sha256':expected,'extent_unchanged':True})
                elif name not in ('PICBG.ARC','PICWI.ARC','PICCH.ARC',f'SLPS_008.4{n+3}'):
                    assert row==current[name]
                    count=math.ceil(row['size']/2048)*2352;before.seek(row['lba']*2352);after.seek(row['lba']*2352)
                    for off in range(0,count,1048576):
                        span=min(1048576,count-off);assert before.read(span)==after.read(span),name
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':n,'image':dest.name,'sha256':digest(dest),'movies':kept,'all_other_files_raw_exact':True})
        (a.output/'font-build.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print('Disc',n,'readback and unchanged scripts/audio/other files PASS',flush=True)

if __name__=='__main__':main()
