"""Isolated0.1.32: exact production30 scripts/engine plus native movie subtitles."""
import argparse,hashlib,json,math,struct
from pathlib import Path
from build import update_disc
from disc import file_table,read_form1
from formats import members,unpack
from title import patch_archives_members,title_background
from movie_subtitles import ROOT,EXPECTED,sha,dump,validate
VERSION='0.1.32'
BASE_HASH={1:'6de8a69221b4a8fcf11aab4cd5b4acb1ed8df6f87117303b0299bc574056cea8',
           2:'dc0246529d9c9d4a6ecb86c9f8f4d02ebdde5ea36bcbd6f47d7aba2dbf9e8a8d'}
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def get_file(path,name):
    with path.open('rb') as f:
        row=next(r for r in file_table(f) if r['path']==name)
        return read_form1(f,row['lba'],row['size'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--movies',type=Path,required=True);p.add_argument('--native-report',type=Path,required=True)
    p.add_argument('--baseline-dir',type=Path,default=ROOT/'work/output')
    p.add_argument('--output',type=Path,default=ROOT/'work/output/movie-candidate-v0.1.32');p.add_argument('--write',action='store_true');a=p.parse_args()
    receipts=json.loads((a.movies/'manifest.json').read_text(encoding='utf-8'))
    native_rows=json.loads((a.native_report/'manifest.json').read_text(encoding='utf-8'))
    native={r['clip']:r for r in native_rows}
    assert len(receipts)==len(native_rows)==len(native)==11 and {r['clip'] for r in receipts}==set(native)==EXPECTED
    for r in receipts:
        candidate=ROOT/r['path'];assert digest(candidate)==r['sha256']==native[r['clip']]['candidate_sha256']
        n=native[r['clip']];assert n['partial_limit'] is None and n['frames_checked']==r['changed_frames']
        assert n['all_native_return_and_canaries_pass'] is True and n['max_declared_words']<=17408 and n['max_actual_output_bytes']<=0x13880
        assert n['encoding']=='full-captioned-frames' and r['encoding']=='full'
        assert n['original_sha256']==r['original_str_sha256']==digest(ROOT/'work/source/movies'/(r['clip']+'.STR'))
        bound=json.loads((a.native_report/(r['clip']+'.json')).read_text(encoding='utf-8'))
        assert all(bound[k]==v for k,v in n.items())
        assert n['helper_sha256']==digest(ROOT/'work/source/movie-subtitles-peer/native_vlc_probe.py')
        assert n['audit_sha256']==digest(ROOT/'tools/movie_native_audit.py')
        assert r['cue_file_sha256']==digest(ROOT/'work/translation/en/movies/provisional-v2'/(r['clip']+'.en.json'))
    baseline={n:a.baseline_dir/f'Eberouge (En) v0.1.30 (Disc {n}).bin' for n in (1,2)}
    for n,path in baseline.items():assert digest(path)==BASE_HASH[n]
    print(json.dumps(dict(version=VERSION,output=str(a.output),baseline='Verified production0.1.30',clips=len(receipts),
        modified_scope='Only native movie video sectors and title version art. XA audio/extents/engine/scripts preserved.',
        held_rows=[dict(clip=r['clip'],rows=r['held']) for r in receipts if r['held']],
        source_status='Provisional subtitle source review: unresolved short speech remains held; no complete audition claim.'),indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    original_bg=get_file(ROOT/'Eberouge (Japan) (Disc 1).bin','PICBG.ARC')
    member=next(r for r in members(original_bg) if r.name=='T_DES._TI')
    title=unpack(original_bg[member.offset:member.offset+member.size])
    new_bg=patch_archives_members(get_file(baseline[1],'PICBG.ARC'),{'T_DES._TI':lambda _:title_background(title,VERSION)})
    report=[]
    by_clip={r['clip']:r for r in receipts}
    for n,base in baseline.items():
        final=a.output/f'Eberouge (En) v{VERSION} (Disc {n}).bin'
        stage=final.with_name(final.stem+'-stage.bin')
        update_disc(base,stage,{'PICBG.ARC':new_bg})
        with base.open('rb') as f:before={r['path']:r for r in file_table(f)}
        modified=[]
        with stage.open('r+b') as f:
            after={r['path']:r for r in file_table(f)}
            for name,row in after.items():
                if not name.endswith('.STR'):continue
                assert row==before[name],f'Movie extent changed: {name}'
                clip=Path(name).stem;record=by_clip[clip];movie=(ROOT/record['path']).read_bytes()
                count=math.ceil(row['size']/2048);assert len(movie)==count*2352
                f.seek(row['lba']*2352);old=f.read(len(movie));assert sha(old)==record['original_str_sha256']
                cue_plan=json.loads((ROOT/record['path']).with_name('cue-plan.json').read_text(encoding='utf-8'))
                allowed={i for c in cue_plan['pages'] for i in range(c['start_frame'],c['end_frame_exclusive'])}
                fresh=validate(old,movie,allowed)
                assert fresh['changed_frames']==record['changed_frames'] and fresh['changed_sectors']==record['changed_sectors']
                writes=0
                for i in range(count):
                    off=i*2352;b=movie[off:off+2352];previous=old[off:off+2352]
                    if b==previous:continue
                    assert b[:24]==previous[:24] and struct.unpack_from('<I',b,24)[0]==0x80010160
                    f.seek((row['lba']+i)*2352);f.write(b);writes+=1
                assert writes==record['changed_sectors']
                f.seek(row['lba']*2352);assert sha(f.read(len(movie)))==record['sha256']
                modified.append(dict(clip=clip,lba=row['lba'],iso_size=row['size'],raw_size=len(movie),changed_video_sectors=writes,
                    movie_sha256=record['sha256'],native_decoder_frames=native[clip]['frames_checked']))
            for name in ('SCRIPT.ARC',f'SLPS_008.4{3+n}','PICWI.ARC'):
                assert read_form1(f,after[name]['lba'],after[name]['size'])==get_file(base,name),name
        stage.replace(final)
        final.with_suffix('.cue').write_text(f'FILE "{final.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report.append(dict(disc=n,baseline_sha256=BASE_HASH[n],image=final.name,sha256=digest(final),movies=modified,
            script_engine_window_byte_exact=True))
        dump(a.output/'movie-build.json',dict(version=VERSION,status='Isolated local subtitle candidate; runtime/visual checks pending, not a release.',
            movie_receipts_sha256=digest(a.movies/'manifest.json'),native_receipts_sha256=digest(a.native_report/'manifest.json'),discs=report))
        print('Disc',n,'raw movie readback and unchanged engine/scripts pass',flush=True)
if __name__=='__main__':main()
