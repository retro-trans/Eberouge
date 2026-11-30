"""Hash-bound39 review, packaging and local delivery; preview each stage first."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from package_checkpoint import digest

ROOT=Path(__file__).resolve().parents[1]
VERSION='0.1.39'
SOURCE=ROOT/'work/source/creation-voice39-candidate-v2'
PREPARED=ROOT/'work/source/creation-voice39-patches-v2'
OUT=ROOT/'work/output'
REVIEW=ROOT/'docs/reviews/v0.1.39.json'
PACKAGE=OUT/'Eberouge_v0.1.39.zip'
SETTINGS='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'

def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8'))

def write_json(path, value):
    assert not path.exists(), path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')

def image(disc, folder=SOURCE):
    return folder/f'Eberouge (En) v{VERSION} (Disc {disc}).bin'

def review_stage(write):
    rows=read(PREPARED/'manifest.json')
    build=read(SOURCE/'creation-voice-build.json')
    static=read('work/source/creation-voice39-static-v2/checks.json')
    native=read('work/ui/captures/creation-voice39-v3/checks.json')
    session=ROOT/'work/source/creation-voice39-session-v3'
    clean=read(session/'cleanup.json');plan=read(session/'session-plan.json')
    language=read('work/source/creation-voice39/language-review.json')
    assert clean=={'settings_byte_exact':True,'settings_sha256':SETTINGS,'owned_emulator_stopped':True,'helper_exit_code':0}
    assert plan['image_sha256']==rows[0]['patched_sha256']
    assert digest(ROOT/'tools/creation_voice39_runtime.py')==plan['helper_sha256']
    assert static['status']=='PASS' and build['executable_scripts_voice_movies_and_other_archives_exact']
    assert native['status'].startswith('PASS') and native['birthday']==[12,8]
    voices=['v11711','v11712','v11713','v11710','v11714']
    assert [r['voice'] for r in native['voice_calls'] if r['voice'] in voices]==voices
    assert all(r['argc']==2 and r['original_second_argument']==1 for r in native['voice_calls'] if r['voice'] in voices)
    assert [r['name'] for r in native['stages']]==['title','surname','given-name','nickname','birthday','confirmation']
    assert language['rows_examined']==7 and language['rows_subtitled']==5
    captions=read('work/translation/en/ui/creation-voice39.en.json')
    assert captions=={r['voice']:r['english'] for r in language['entries']}
    assert [r['disc'] for r in rows]==[1,2]
    for row,br,sr in zip(rows,build['discs'],static['discs']):
        assert digest(image(row['disc']))==row['patched_sha256']==br['sha256']
        assert digest(PREPARED/row['patch'])==row['patch_sha256']
        assert row['reconstruction']=='Every reconstructed byte matches.'
        assert br['all_other_raw_sectors_exact'] and br['ISO_table_unchanged']
        assert sr['raw_changed_sectors']==103 and sr['changed_sector_EDC_ECC']=='PASS'
        assert sr['geometry_STP_and_pixels_outside_bands_exact'] and sr['changed_members']==build['changed_members']
    evidence={}
    def add(path):
        path=Path(path);path=path if path.is_absolute() else ROOT/path
        evidence[path.relative_to(ROOT).as_posix()]=digest(path)
    for path in (ROOT/'tools').glob('*39*.py'):add(path)
    for path in (ROOT/'work/ui/creation-voice39-v2').iterdir():add(path)
    for path in (ROOT/'work/ui/captures/creation-voice39-v3').iterdir():add(path)
    for name in ['session-plan.json','runtime.log','cleanup.json']:add(session/name)
    for path in (session/'tool-snapshot').glob('*.py'):add(path)
    for path in ['docs/creation_voice39.md','work/translation/en/ui/creation-voice39.en.json','work/source/creation-voice39/audio-v1/manifest.json','work/source/creation-voice39-static-v2/checks.json',SOURCE/'creation-voice-build.json',PREPARED/'manifest.json']:add(path)
    local={}
    for path in [ROOT/'work/source/creation-voice39/language-review.json',*(ROOT/'work/source/creation-voice39/asr-v1').glob('*.working.json')]:
        local[path.relative_to(ROOT).as_posix()]=digest(path)
    assert len(local)==4
    report={'version':VERSION,'date':'2026-11-29','status':'Verified local creation-voice caption build; no release.',
      'validation':{'five_entry_prompts_verified':True,'native_selected_runs_pass':True,'image_checksums':rows,'vcdiff_reconstruction':'Both patches reconstruct every byte of the final images.','changed_members':build['changed_members'],'changed_raw_sectors_per_disc':103,'all_non_PICBG_raw_sectors_exact_against38':True,'TIM_geometry_STP_and_outside_pixels_exact':True,'additional_runtime_allocation_bytes':0,'native_voice_order':voices,'native_birthday':[12,8],'native_names':['Russiyong','Qualenac','Nack'],'settings':'Owned muted emulator stopped; exact813-byte settings restored.','visual_review':'Five final screens and title39 inspected in both native framebuffers; all complete captions fit, keyboard/date/YES-NO controls and gold frames remain clear.'},
      'review_workflow':{k:language[k] for k in ['rows_examined','rows_subtitled','accuracy','editorial','proofreading','excluded_context','limits']},
      'caption_entries':[{k:r[k] for k in ['voice','english','audio_sha256']} for r in language['entries']],
      'qualifications':['Source readings use three cached recognizers plus original BEGIN/field context; no direct audio audition or precise speech-end timing claim. Entry instructions persist on their own input screen.','Adjacent personality-questionnaire preamble and story handoff are outside the requested entry fields. Original Disc2 lacks these seven voice records; audio remains exact.','Only six existing backgrounds change. Runtime code, scripts, movies, voices, input handling and timing remain exact against38. No new hardware allocation.','Full routes, successful save/reload, disc handoff and physical-console operation remain unverified as in38.','Two rejected native harness attempts and prototype art remain separate local evidence. Final run uses the original New Game path and actual native callback registry.','Broader translation goal remains paused. No release or commit created.'],
      'evidence':dict(sorted(evidence.items())),'local_source_evidence':local}
    print(json.dumps({'stage':'review','output':str(REVIEW),'packaged_evidence_files':len(evidence),'local_transcript_files_excluded':len(local),'five_prompts':captions},indent=2),flush=True)
    if write:write_json(REVIEW,report)

def package_stage(write):
    review=read(REVIEW);rows=read(PREPARED/'manifest.json')
    assert review['validation']['image_checksums']==rows
    for path,h in review['evidence'].items():assert digest(ROOT/path)==h,path
    base=OUT/'Eberouge_v0.1.38.zip';assert base.exists() and not PACKAGE.exists()
    print(json.dumps({'stage':'package','output':str(PACKAGE),'base':str(base),'replace':'patches, current README/changelog; add39 English-only review/evidence','publication':False},indent=2),flush=True)
    if not write:return
    temp=PACKAGE.with_suffix('.zip.part');assert not temp.exists()
    with ZipFile(base) as old,ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
        assert old.testzip() is None;written=set()
        for info in old.infolist():
            if info.filename.startswith('patches/') or info.filename in ['README.md','CHANGELOG.md','README.txt']:continue
            z.writestr(info,old.read(info.filename));written.add(info.filename)
        def add(path,name=None):
            path=Path(path);name=name or path.relative_to(ROOT).as_posix()
            if name not in written:z.write(path,name);written.add(name)
        for row in rows:
            assert digest(image(row['disc']))==row['patched_sha256']
            assert digest(ROOT/f'Eberouge (Japan) (Disc {row["disc"]}).bin')==row['original_sha256']
            assert digest(PREPARED/row['patch'])==row['patch_sha256'] and row['reconstruction']=='Every reconstructed byte matches.'
            add(PREPARED/row['patch'],'patches/'+row['patch'])
            cue=image(row['disc']).with_suffix('.cue');add(cue,'patches/'+cue.name)
        z.writestr('patches/checksums.json',json.dumps(rows,indent=2)+'\n')
        for name in ['README.md','CHANGELOG.md','docs/creation_voice39.md','docs/reviews/v0.1.39.json']:add(ROOT/name)
        for name in review['evidence']:add(ROOT/name)
        z.writestr('README.txt','Eberouge English local test build0.1.39\n\nFive character-creation voice instructions now have persistent English captions in Noto Sans SemiBold. All38 fixes retained.\n\nApply each original-disc patch to its matching Japanese BIN. Cold boot the supplied39 CUE beside its BIN; older states can restore cached backgrounds.\n\nSee docs/creation_voice39.md and docs/reviews/v0.1.39.json for scope, checks and qualifications. Fusion Pixel and Noto Sans original fonts/licenses are included. Local test build; no published release.\n')
    with ZipFile(temp) as z:
        assert z.testzip() is None
        for name,h in review['evidence'].items():assert hashlib.sha256(z.read(name)).hexdigest()==h,name
        assert not set(review['local_source_evidence']).intersection(z.namelist())
        assert not any(n.endswith('.bin') for n in z.namelist())
    temp.replace(PACKAGE);print('Verified package',PACKAGE.stat().st_size,'bytes',flush=True)

def promote_stage(write):
    moves=[]
    with ZipFile(PACKAGE) as z:
        assert z.testzip() is None and json.loads(z.read('docs/reviews/v0.1.39.json'))==read(REVIEW)
        for row in json.loads(z.read('patches/checksums.json')):
            src=image(row['disc']);assert digest(src)==row['patched_sha256']
            for path in [src,src.with_suffix('.cue')]:
                path.resolve().relative_to(SOURCE.resolve());dest=(OUT/path.name).resolve();dest.relative_to(OUT.resolve());assert not dest.exists()
                if path.suffix=='.cue':assert path.read_bytes()==z.read('patches/'+path.name)
                moves.append((path,dest))
    print(json.dumps({'stage':'promote','moves':[[str(a),str(b)] for a,b in moves]},indent=2),flush=True)
    if write:
        for src,dest in moves:src.replace(dest)
        assert not (OUT/'creation-voice-build.json').exists()
        shutil.copy2(SOURCE/'creation-voice-build.json',OUT/'creation-voice-build.json')

def finish_stage(write):
    archive=(ROOT/'work/source/patches/v0138').resolve();archive.relative_to((ROOT/'work/source').resolve())
    src=OUT/'readability-build.json';dest=archive/src.name;backup=ROOT/'work/source/fit-report-v0.1.38-retained.json'
    assert read(src)['version']=='0.1.38' and not dest.exists() and not backup.exists()
    fit=OUT/'fit-report.json';report=read(fit);assert report['version']=='0.1.38'
    for row in read(REVIEW)['validation']['image_checksums']:assert digest(image(row['disc'],OUT))==row['patched_sha256']
    report['version']=VERSION;report['creation_voice39']={'review':'docs/reviews/v0.1.39.json','entry_voice_captions':5,'native_inputs_checked':True,'runtime_script_audio_unchanged_against38':True,'legacy_fit_counts':'Earlier fields remain historical evidence; no broader39 coverage claimed.'}
    print(json.dumps({'stage':'finish','archive_metadata':[str(src),str(dest)],'preserve_fit':str(backup),'fit_version':VERSION},indent=2),flush=True)
    if write:
        archive.mkdir(parents=True,exist_ok=True);src.replace(dest);shutil.copy2(fit,backup);fit.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

def verify_stage(write):
    review=read(REVIEW);receipt=ROOT/'work/source/creation-voice39-delivery-check.json'
    with ZipFile(PACKAGE) as z:
        assert z.testzip() is None and json.loads(z.read('docs/reviews/v0.1.39.json'))==review
        for row in json.loads(z.read('patches/checksums.json')):
            final=image(row['disc'],OUT);assert digest(final)==row['patched_sha256']
            assert final.with_suffix('.cue').read_bytes()==z.read('patches/'+final.with_suffix('.cue').name)
            assert final.with_suffix('.cue').read_text().split('"')[1]==final.name
            assert hashlib.sha256(z.read('patches/'+row['patch'])).hexdigest()==row['patch_sha256']
        for path,h in review['evidence'].items():assert digest(ROOT/path)==h and hashlib.sha256(z.read(path)).hexdigest()==h,path
        for path,h in review['local_source_evidence'].items():assert digest(ROOT/path)==h and path not in z.namelist()
        for name in ['tools/fonts/noto-sans/NotoSans-SemiBold.ttf','tools/fonts/noto-sans/OFL.txt','tools/fonts/fusion-pixel/LICENSE-OFL']:assert name in z.namelist()
        for name in ['README.md','CHANGELOG.md']:assert z.read(name)==(ROOT/name).read_bytes()
    assert sorted(p.name for p in OUT.rglob('*.bin'))==[image(d).name for d in (1,2)]
    assert sorted(p.name for p in OUT.rglob('*.cue'))==[image(d).with_suffix('.cue').name for d in (1,2)]
    assert [p.name for p in OUT.glob('*.zip')]==[PACKAGE.name] and not list(OUT.glob('*.part'))
    assert read(OUT/'fit-report.json')['version']==VERSION
    assert (OUT/'creation-voice-build.json').read_bytes()==(SOURCE/'creation-voice-build.json').read_bytes()
    bundles=list(OUT.glob('Eberouge_v*.zip'))+list((ROOT/'work/source/patches').rglob('Eberouge_v*.zip'))
    versions=sorted([re.fullmatch(r'Eberouge_v(0\.\d+\.\d+)\.zip',p.name)[1] for p in bundles],key=lambda s:tuple(map(int,s.split('.'))))
    assert versions==[f'0.1.{n}' for n in range(30,40)]
    settings=ROOT/'work/emulator/duckstation/settings.ini';assert digest(settings)==SETTINGS and settings.stat().st_size==813
    report={'version':VERSION,'status':'PASS final local delivery','images':review['validation']['image_checksums'],'packaged_evidence_files':len(review['evidence']),'package_bytes':PACKAGE.stat().st_size,'retained_patch_versions':versions,'only_latest_full_outputs':True,'settings_byte_exact_and_muted':True,'release_created':False}
    print(json.dumps({'stage':'verify','receipt':str(receipt),'checks':report},indent=2),flush=True)
    if write:write_json(receipt,report)

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['review','package','promote','finish','verify']);p.add_argument('--write',action='store_true');a=p.parse_args()
    globals()[a.stage+'_stage'](a.write)

if __name__=='__main__':main()
