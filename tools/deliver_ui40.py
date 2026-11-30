"""Review, package and promote scoped UI40; every mutation requires --write."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];V='0.1.40';OUT=ROOT/'work/output';SRC=ROOT/'work/source/ui40-candidate-v1';PATCH=ROOT/'work/source/ui40-patches-v1';REVIEW=ROOT/'docs/reviews/v0.1.40.json';ZIP=OUT/'Eberouge_v0.1.40.zip'
SETTINGS='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def image(d,folder=SRC):return folder/f'Eberouge (En) v{V} (Disc {d}).bin'
def fresh(p,data):
    assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
def review(write):
    rows=read(PATCH/'manifest.json');build=read(SRC/'ui-build.json');checks=read('work/source/ui40-static-v2/checks.json');assert checks['status']=='PASS'
    evidence={}
    def add(p):
        p=Path(p);p=p if p.is_absolute() else ROOT/p;evidence[p.relative_to(ROOT).as_posix()]=digest(p)
    for row,b,c in zip(rows,build['discs'],checks['discs']):
        assert digest(image(row['disc']))==row['patched_sha256']==b['sha256'] and digest(PATCH/row['patch'])==row['patch_sha256'];assert row['reconstruction']=='Every reconstructed byte matches.'
        assert b['all_other_raw_sectors_exact'] and b['ISO_table_unchanged'] and c['changed_raw_sectors']==62 and c['all_changed_EDC_ECC']=='PASS'
    birthday=read('work/ui/captures/ui40-birthday-v1/checks.json');assert birthday['version']==V and birthday['status'].startswith('PASS') and birthday['birthday']==[12,8]
    story=read('work/ui/captures/ui40-story-v4/checks.json');assert len(story['captures'])==2 and not story['requested_ids_not_seen']
    first,last=story['captures'];assert first['event']['call']==last['event']['call']=='0xf3a' and first['queue_at_capture']['state']==4
    assert first['queue_at_capture']['pending']==25 and first['queue_at_capture']['row']==3
    fixture=story['runtime_player_fixture'];assert fixture['value']=='Russiyong' and fixture['original_record_restored'] and fixture['native_allocation_freed']
    nameless=read('work/ui/captures/ui40-story-v3/checks.json');assert len(nameless['captures'])==1 and nameless['player_fixture'] is None
    save=read('work/ui/captures/ui40-save-v1/checks.json');assert save['status'].startswith('PASS') and save['calls'][-1]['function']=='saveloadselect'
    outer=read('work/source/ui40-save-outer-v1/cleanup.json');assert outer['settings_byte_exact'] and outer['owned_emulator_stopped'] and outer['wrapper_exit_code']==0 and outer['settings_sha256']==SETTINGS and outer['test_card_sha256'] is None
    for role in ['birthday','story','save']:
        attempt=4 if role=='story' else 1
        session=ROOT/f'work/source/ui40-{role}-session-v{attempt}';clean=read(session/'cleanup.json');plan=read(session/'session-plan.json')
        assert clean['settings_byte_exact'] and clean['owned_emulator_stopped'] and clean['helper_exit_code']==0 and plan['image_sha256']==rows[0]['patched_sha256']
        if role!='save':assert clean['settings_sha256']==SETTINGS
        for name in ['session-plan.json','runtime.log','cleanup.json']:add(session/name)
        for p in (session/'tool-snapshot').glob('*.py'):add(p)
        for p in (ROOT/f'work/ui/captures/ui40-{role}-v{attempt}').glob('*'):
            if p.suffix in ['.png','.json']:add(p)
    for p in (ROOT/'work/ui/ui40-v1').iterdir():add(p)
    for p in ['work/ui/captures/ui40-story-v3/checks.json','work/ui/captures/ui40-story-v3/page1-vram.png','work/source/ui40-story-session-v3/session-plan.json','work/source/ui40-story-session-v3/cleanup.json']:add(p)
    for p in (ROOT/'tools').glob('*40*.py'):add(p)
    for p in ['tools/story_fixture.py','tools/live_capture.py','tools/debug.py','tools/vcdiff.py','tools/test_font_engine34.py']:add(p)
    for p in ['tools/creation_voice39_runtime.py','tools/ui33_session.py','tools/readability_capture38.py','tools/readability_runtime38.py','tools/story_smoke.py','tools/test_dialogue_queue36.py','docs/ui40.md','work/translation/en/ui/ui40.en.json',SRC/'ui-build.json',PATCH/'manifest.json','work/source/ui40-static-v2/checks.json','work/source/ui40-save-outer-v1/cleanup.json']:add(p)
    report={'version':V,'date':'2026-11-29','status':'Verified local UI test build; no release.','validation':{'image_checksums':rows,'vcdiff_reconstruction':'Both patches reconstruct every byte of the final images.','all_three_requests_checked':True,'native_selected_runs_pass':True,'birthday_font':'Noto Sans SemiBold14, antialiased,276px plus outline','save_year_markers_translated':6,'changed_raw_sectors_per_disc':62,'runtime_scripts_audio_movies_save_records_exact39':True,'native_birthday':[12,8],'native_story_pages':2,'original_pagination_CPU_cases':6,'native_save_preview':'Empty slots on a private new card; no slot confirmed.','visual_review':'Larger complete birthday caption, all six Year art labels, title40 and both native English story pages reviewed.','settings':'Owned emulator stopped; exact813-byte original muted settings restored.'},'review_workflow':{'accuracy':'One new UI term, six graphic instances: source school-year markers become Year. Existing five birthday instruction semantics retained; only its font size changes. Three source dialogue rows examined with adjacent question/reply; complete sentence and original call boundaries retained.','editorial':'Ordinary Year field label; complete polite birthday instruction uses the available native width. No shortened dialogue or added meaning.','proofreading':'All six Year labels, complete birthday spelling/punctuation, default-name/date input and title footer checked; story ending so little about history? remains complete on the next page.'},'qualifications':['Native story and SAVE checks use the original guarded DEBUG path, not a full route. SAVE has only empty rows; no populated/old-save compatibility, successful persistence/reload or disc-handoff approval.','Original Japanese page boundary has isolated actual-parser CPU evidence with GPU/BIOS leaves modeled; native English screenshots are separate evidence.','No executable, script, save format, audio, movie or allocation changes. Existing direct audio-audition and physical-console qualifications remain open.','Broader translation goal remains paused; no commit or release created.'],'evidence':dict(sorted(evidence.items()))}
    print(json.dumps({'stage':'review','output':str(REVIEW),'evidence_files':len(evidence),'native_story_pending_before_page':first['queue_at_capture']['pending']},indent=2),flush=True)
    if write:fresh(REVIEW,report)
def package(write):
    r=read(REVIEW);rows=read(PATCH/'manifest.json');assert r['validation']['image_checksums']==rows
    for p,h in r['evidence'].items():assert digest(ROOT/p)==h,p
    assert not ZIP.exists();base=OUT/'Eberouge_v0.1.39.zip';assert base.exists()
    print(json.dumps({'stage':'package','output':str(ZIP),'base':str(base),'replace':'Patches and current docs; add UI40 English-only evidence; no publication.'},indent=2),flush=True)
    if not write:return
    temp=ZIP.with_suffix('.zip.part');assert not temp.exists()
    with ZipFile(base) as old,ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
        assert old.testzip() is None;written=set()
        for info in old.infolist():
            if info.filename.startswith('patches/') or info.filename in ['README.md','CHANGELOG.md','README.txt']:continue
            z.writestr(info,old.read(info.filename));written.add(info.filename)
        def add(p,name=None):
            p=Path(p);name=name or p.relative_to(ROOT).as_posix()
            if name not in written:z.write(p,name);written.add(name)
        for row in rows:
            assert digest(image(row['disc']))==row['patched_sha256'] and digest(PATCH/row['patch'])==row['patch_sha256']
            assert digest(ROOT/f'Eberouge (Japan) (Disc {row["disc"]}).bin')==row['original_sha256']
            add(PATCH/row['patch'],'patches/'+row['patch']);cue=image(row['disc']).with_suffix('.cue');add(cue,'patches/'+cue.name)
        z.writestr('patches/checksums.json',json.dumps(rows,indent=2)+'\n')
        for p in ['README.md','CHANGELOG.md','docs/reviews/v0.1.40.json']:add(ROOT/p)
        for p in r['evidence']:add(ROOT/p)
        z.writestr('README.txt','Eberouge English local test build0.1.40\n\nLarger antialiased birthday instruction; English save-slot year markers. Reported dialogue page split matches the original, with complete ending retained. All39 fixes retained.\n\nApply original-disc patches to matching Japanese BINs; cold boot supplied40 CUE beside its BIN. Old emulator states can restore cached art.\n\nSee docs/ui40.md and docs/reviews/v0.1.40.json. Full routes, save/reload and physical hardware remain unverified. Fusion Pixel/Noto source fonts and notices included. No published release.\n')
    with ZipFile(temp) as z:
        assert z.testzip() is None
        for p,h in r['evidence'].items():assert hashlib.sha256(z.read(p)).hexdigest()==h,p
    temp.replace(ZIP);print('Verified',ZIP.stat().st_size,'bytes',flush=True)
def promote(write):
    moves=[]
    with ZipFile(ZIP) as z:
        assert z.testzip() is None and json.loads(z.read('docs/reviews/v0.1.40.json'))==read(REVIEW)
        for row in json.loads(z.read('patches/checksums.json')):
            src=image(row['disc']);assert digest(src)==row['patched_sha256']
            for p in [src,src.with_suffix('.cue')]:
                p.resolve().relative_to(SRC.resolve());dest=(OUT/p.name).resolve();dest.relative_to(OUT.resolve());assert not dest.exists()
                if p.suffix=='.cue':assert p.read_bytes()==z.read('patches/'+p.name)
                moves.append((p,dest))
    print(json.dumps({'stage':'promote','moves':[[str(a),str(b)] for a,b in moves]},indent=2),flush=True)
    if write:
        for a,b in moves:a.replace(b)
        assert not (OUT/'ui-build.json').exists();shutil.copy2(SRC/'ui-build.json',OUT/'ui-build.json')
def finish(write):
    archive=(ROOT/'work/source/patches/v0139').resolve();archive.relative_to((ROOT/'work/source').resolve());src=OUT/'creation-voice-build.json';dest=archive/src.name;backup=ROOT/'work/source/fit-report-v0.1.39-retained.json'
    assert read(src)['version']=='0.1.39' and not dest.exists() and not backup.exists();fit=OUT/'fit-report.json';data=read(fit);assert data['version']=='0.1.39'
    for r in read(REVIEW)['validation']['image_checksums']:assert digest(image(r['disc'],OUT))==r['patched_sha256']
    data['version']=V;data['ui40']={'review':'docs/reviews/v0.1.40.json','save_year_markers':6,'birthday_caption_font':'Noto Sans SemiBold14','reported_story_page_boundary_matches_original':True,'earlier_counts':'Retained historical evidence, not new40 route coverage.'}
    print(json.dumps({'stage':'finish','archive_metadata':[str(src),str(dest)],'preserve_fit':str(backup),'fit_version':V},indent=2),flush=True)
    if write:archive.mkdir(parents=True,exist_ok=True);src.replace(dest);shutil.copy2(fit,backup);fit.write_text(json.dumps(data,indent=2)+'\n')
def verify(write):
    r=read(REVIEW);receipt=ROOT/'work/source/ui40-delivery-check.json'
    with ZipFile(ZIP) as z:
        assert z.testzip() is None and json.loads(z.read('docs/reviews/v0.1.40.json'))==r
        for row in json.loads(z.read('patches/checksums.json')):
            src=image(row['disc'],OUT);assert digest(src)==row['patched_sha256'] and src.with_suffix('.cue').read_bytes()==z.read('patches/'+src.with_suffix('.cue').name)
            assert src.with_suffix('.cue').read_text().split('"')[1]==src.name and hashlib.sha256(z.read('patches/'+row['patch'])).hexdigest()==row['patch_sha256']
        for p,h in r['evidence'].items():assert digest(ROOT/p)==h and hashlib.sha256(z.read(p)).hexdigest()==h,p
        for p in ['README.md','CHANGELOG.md']:assert z.read(p)==(ROOT/p).read_bytes()
        for p in ['tools/fonts/noto-sans/NotoSans-SemiBold.ttf','tools/fonts/noto-sans/OFL.txt','tools/fonts/fusion-pixel/LICENSE-OFL']:assert p in z.namelist()
    assert sorted(p.name for p in OUT.rglob('*.bin'))==[image(d).name for d in (1,2)] and len(list(OUT.rglob('*.cue')))==2
    assert [p.name for p in OUT.glob('*.zip')]==[ZIP.name] and not list(OUT.glob('*.part'))
    versions=sorted([re.fullmatch(r'Eberouge_v(0\.\d+\.\d+)\.zip',p.name)[1] for p in [*OUT.glob('Eberouge_v*.zip'),*(ROOT/'work/source/patches').rglob('Eberouge_v*.zip')]],key=lambda v:tuple(map(int,v.split('.'))));assert versions==[f'0.1.{i}' for i in range(31,41)]
    assert read(OUT/'fit-report.json')['version']==V and (OUT/'ui-build.json').read_bytes()==(SRC/'ui-build.json').read_bytes()
    settings=ROOT/'work/emulator/duckstation/settings.ini';assert digest(settings)==SETTINGS and settings.stat().st_size==813
    result={'version':V,'status':'PASS final local delivery','image_checksums':r['validation']['image_checksums'],'package_bytes':ZIP.stat().st_size,'evidence_files':len(r['evidence']),'retained_patch_versions':versions,'only_latest_full_outputs':True,'settings_byte_exact_and_muted':True,'release_created':False}
    print(json.dumps({'stage':'verify','receipt':str(receipt),'checks':result},indent=2),flush=True)
    if write:fresh(receipt,result)
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['review','package','promote','finish','verify']);p.add_argument('--write',action='store_true');a=p.parse_args();globals()[a.stage](a.write)
if __name__=='__main__':main()
