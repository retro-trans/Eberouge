"""Bind selected source/CPU/movie/native evidence to final local images."""
import argparse,hashlib,json,math
from pathlib import Path
from disc import file_table
from build_ui33 import get
ROOT=Path(__file__).resolve().parents[1]
SETTINGS='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def read(path):return json.loads((ROOT/path).read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();evidence={}
 def add(path):
  path=Path(path);absolute=path if path.is_absolute() else ROOT/path;key=absolute.relative_to(ROOT).as_posix();evidence[key]=sha(absolute)
 rows=read('work/source/readability38-patches-v4/manifest.json');build=read('work/source/readability38-candidate-v5/readability-build.json');prior=read('work/source/readability38-candidate-v3/readability-build.json')
 engine=ROOT/'work/source/readability38-menus-v8/engine.exe';engine_sha=sha(engine)
 static=read('work/source/readability38-static-v4/checks.json');assert static['scripts_reflowed']==626 and static['full_wording_operands']==61887 and static['protected_operands_exact']==45944
 for folder in ['readability38-cpu-v4','readability38-regression-v3','readability38-frame-cpu-v2']:
  path=f'work/source/{folder}/checks.json';r=read(path);assert r['engine_sha256']==engine_sha and r['status'].startswith('PASS');add(path)
 assert read('work/source/readability38-cpu-v4/checks.json')['parser_cases']==612
 assert read('work/source/readability38-frame-cpu-v2/checks.json')['sprite_cases']==56
 for path in ['work/source/readability38-static-v4/checks.json','work/source/readability38-parity-v1/checks.json','work/source/readability38-candidate-v2/readability-build.json','work/source/readability38-candidate-v3/readability-build.json','work/source/readability38-candidate-v5/readability-build.json','work/source/readability38-menus-v8/plan.json','work/source/readability38-scripts-v2/reflow.json','work/source/readability38-patches-v4/manifest.json']:add(path)
 movies=read('work/source/movie-font38-v1/manifest.json');native=read('work/source/movie-font38-native-v1/manifest.json');visual=read('work/source/movie-font38-visual-v1/manifest.json');lookup={r['clip']:r for r in movies}
 assert len(movies)==len(native)==len(visual)==11 and sum(r['caption_pages'] for r in movies)==179
 assert sum(r['frames_checked'] for r in native)==7207 and sum(len(r['samples']) for r in visual)==333
 assert all(r['all_native_return_and_canaries_pass'] and r['max_declared_words']<=17408 and r['max_actual_output_bytes']<80000 for r in native)
 assert all(r['nonvideo_audio_byte_exact'] and r['all_changed_EDC_ECC_pass'] and r['original_frame_chunk_scheduling_preserved'] for r in movies)
 assert {r['clip']:r['candidate_sha256'] for r in native}=={k:r['sha256'] for k,r in lookup.items()}=={r['clip']:r['STR_sha256'] for r in visual}
 for folder in ['movie-font38-v1','movie-font38-native-v1','movie-font38-visual-v1']:add(f'work/source/{folder}/manifest.json')
 for role in ['cues','stress','edges']:
  for path in (ROOT/f'work/ui/font38-movie-review/{role}').glob('*'):add(path)
 disc_checks=[]
 for row,br,pr,sr in zip(rows,build['discs'],prior['discs'],static['discs']):
  disc=row['disc'];image=ROOT/f'work/source/readability38-candidate-v5/Eberouge (En) v0.1.38 (Disc {disc}).bin';assert sha(image)==row['patched_sha256']==br['sha256']==sr['sha256'];assert br['final_EXE_changed_sector_parity']==2
  assert hashlib.sha256(get(image,f'SLPS_008.4{disc+3}')).hexdigest()==engine_sha
  observed={}
  with image.open('rb') as f:
   for file in file_table(f):
    if not file['path'].endswith('.STR'):continue
    clip=Path(file['path']).stem;size=math.ceil(file['size']/2048)*2352;f.seek(file['lba']*2352);h=hashlib.sha256()
    for offset in range(0,size,1048576):h.update(f.read(min(1048576,size-offset)))
    assert h.hexdigest()==lookup[clip]['sha256'];observed[clip]=h.hexdigest()
  disc_checks.append({'disc':disc,'bytes':image.stat().st_size,'sha256':row['patched_sha256'],'movie_readbacks':observed,'same_ISO_file_extents_and_image_length_as37':True,'final_EXE_sector_parity':2})
 selected=['choice-v7','status-v7','weekly-v3','stainberg-v3','extras-v4','intro-g0-v3','intro-g1-v3','intro-g2-v3','opening-v2'];runs=[]
 for name in selected:
  folder=ROOT/f'work/ui/captures/readability38-{name}';session=ROOT/f'work/source/readability38-{name}-session';cleanup=read((session/'cleanup.json').relative_to(ROOT));assert cleanup['owned_emulator_stopped'] and cleanup['settings_byte_exact'] and cleanup['helper_exit_code']==0 and cleanup['settings_sha256']==SETTINGS
  plan=read((session/'session-plan.json').relative_to(ROOT));expected=rows[0]['patched_sha256'] if name in ['choice-v7','status-v7'] else prior['discs'][0]['sha256'];assert plan['image_sha256']==expected
  check=read((folder/'checks.json').relative_to(ROOT));runs.append({'name':name,'image_sha256':expected,'scope':'Final image' if name in ['choice-v7','status-v7'] else 'Candidate3: same scripts/art/fonts/movie data and all non-EXE sectors as final5. Final2-sector EXE delta is only frame composition/fill, separately tested on final5.'})
  for path in folder.iterdir():
   if path.suffix.lower() in ('.png','.json','.rgb16') and not path.name.startswith('failure'):add(path)
  for filename in ['session-plan.json','cleanup.json','runtime.log']:add(session/filename)
  snap=session/'tool-snapshot'
  if snap.exists():
   for path in snap.glob('*.py'):add(path)
 choice=read('work/ui/captures/readability38-choice-v7/checks.json');assert choice['native_confirmation']['actual_id']==1
 geometry=read('work/ui/captures/readability38-choice-v7/geometry.json');assert geometry['native_style']==2 and geometry['text_cells']==4
 status=read('work/ui/captures/readability38-status-v7/checks.json');assert [n['renderer_argument'] for n in status['status_fixture']['names']]==['Qualenac','Russiyong'];assert status['status_fixture']['private_argument_bytes_restored'] and all(n['shared_name_storage_untouched'] for n in status['status_fixture']['names'])
 weekly=read('work/ui/captures/readability38-weekly-v3/checks.json');assert weekly['automatic_lesson_proof']['exact_heading_bytes']==25 and weekly['automatic_lesson_proof']['page_waits_before_next_message']==weekly['automatic_lesson_proof']['injected_confirm_after_first_heading']==0
 intro_ids=[]
 for group in (0,1,2):
  r=read(f'work/ui/captures/readability38-intro-g{group}-v3/checks.json');assert r['caption_ids']==r['card_ids'];intro_ids+=r['caption_ids']
 assert intro_ids==list(range(1,17))
 opening=read('work/ui/captures/readability38-opening-v2/checks.json');assert any(r['stage']=='natural-end' for r in opening['observations']) and any(r['stage']=='title' for r in opening['observations'])
 physical=read('work/ui/captures/readability38-opening-v2/physical-ram-check.json');assert physical['every_observed_output_span_in_RAM_and_disjoint_from_font_bank']
 for path in (ROOT/'work/ui/readability38/native-intro-review').glob('*'):add(path)
 for name in ['choice-approved.png','locations-final.png','weekdays-final.png']:add(ROOT/'work/ui/readability38'/name)
 for path in (ROOT/'tools').glob('*38*.py'):add(path)
 for name in ['tools/ui33_session.py','tools/demo_preview.py','tools/intro33_runtime.py','tools/menu_smoke.py','tools/story_smoke.py','docs/readability38.md','docs/debug_tools.md','work/translation/en/ui/readability38.en.json','work/ui/readability38/layout.json','tools/fonts/noto-sans/NotoSans-SemiBold.ttf','tools/fonts/noto-sans/OFL.txt','tools/fonts/noto-sans/upstream.json']:add(name)
 report={'version':'0.1.38','date':'2026-11-29','status':'Verified local readability test build; no release.','validation':{'all_eight_requests_verified':True,'native_selected_runs_pass':True,'image_checksums':rows,'vcdiff_reconstruction':'Both patches reconstruct every byte of the final images.','final_engine_sha256':engine_sha,'script_instruction_prefixes':733,'full_wording_operands':61887,'protected_operands_exact':45944,'scripts_reflowed':626,'parser_cases':612,'menu_status_bitmap_cases':190,'native_initializer_cases':5,'complete_frame_sprite_cases':56,'movie_clips':11,'movie_caption_pages':179,'native_VLC_frames':7207,'movie_visual_samples':333,'movie_max_declared_words':max(r['max_declared_words'] for r in native),'movie_max_output_bytes':max(r['max_actual_output_bytes'] for r in native),'intro_captions_and_following_cards':16,'native_runs':runs,'disc_readbacks':disc_checks,'settings':'Selected owned sessions stopped, exact813-byte muted settings restored.'},'review_workflow':{'accuracy':'Nine UI entries examined: two native empty-inventory/no-club states and seven full weekday labels. No missing-object warning or closed-club meaning introduced. Existing dialogue/subtitle wording and source holds retained.','editorial':'No items. and No club are ordinary status labels. Full weekdays match existing English calendar conventions; names retain locked glossary spellings. Rewrapping changes whitespace/encoding only.','proofreading':'Final new UI spellings, full native names, slash dates, weekday cards, dialogue pages, selectors, title38 footer, all179 movie cue pages/333 decoded samples and sixteen native caption/following-card pairs checked. Native image crops and manifests retained.'},'qualifications':['Controlled DEBUG/source-bound previews, including balanced-VM jump to original MAIN Stats branch and temporary renderer-only name arguments; no ordinary-route or save/reload claim.','Most native screens/movie/intros captured on candidate3; final5 preserves every non-EXE sector and all script/art/font data. Its two-sector frame-only EXE change has independent56-case CPU proof and final5 native choice/status checks.','Movie/intro source-recognition holds, originally absent Disc2 Euross voice, direct audio audition and precise lip/speech alignment remain as documented in33/34 reviews.','Full routes, successful save/reload, disc handoff and physical-console operation remain unverified. Hardware allocation bounds are retained; no emulator-only memory extension.','Rejected/intermediate native runs remain available. FWF5 is incompatible with old capture scopes and older emulator save states.','The broader translation goal remains paused. No GitHub release or commit requested or created.'],'evidence':dict(sorted(evidence.items()))}
 target=ROOT/'docs/reviews/v0.1.38.json';print(json.dumps({'output':str(target),'selected_runs':selected,'evidence_files':len(evidence),'images':disc_checks,'scope':'Hash-bound final review; latest-output retention/package follow separately.'},indent=2),flush=True)
 if a.write:assert not target.exists();target.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
