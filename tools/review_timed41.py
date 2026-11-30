"""Bind five natural voice lifecycles, native pixels and source checks to41."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();src=ROOT/'work/source/timed41-candidate-v1';prepared=ROOT/'work/source/timed41-patches-v1';build=read(src/'timed-build.json');rows=read(prepared/'manifest.json');static=read('work/source/timed41-static-v1/checks.json');native=read('work/ui/captures/timed41-v1/checks.json');session=ROOT/'work/source/timed41-session-v1';clean=read(session/'cleanup.json');plan=read(session/'session-plan.json')
    assert static['status']=='PASS' and native['status'].startswith('PASS') and native['birthday']==[12,8]
    assert clean=={'settings_byte_exact':True,'settings_sha256':'d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440','owned_emulator_stopped':True,'helper_exit_code':0}
    assert plan['image_sha256']==rows[0]['patched_sha256'] and plan['helper_sha256']==digest(ROOT/'tools/timed41_runtime.py')
    assert [e['voice'] for e in native['events'] if e['operation']=='voice']==['v11711','v11712','v11713','v11710','v11714']
    assert sum(e['operation']=='show' for e in native['events'])==sum(e['operation']=='hide' for e in native['events'])==10 and not native['active_captions']
    for c in native['captures']:
        assert c['voice_playing']==(1 if c['stage']=='during' else 0) and c['voice_result']==0
        assert len(c['active_captions'])==(2 if c['stage']=='during' else 0)
    # The instruction band is empty after each input starts. Original birthday
    # cursor touches the bottom3 rows, outside this checked y17..31 region.
    # Native viewport column0 is its black border, outside the background.
    for voice in ['v11711','v11712','v11713','v11710']:
        with Image.open(ROOT/f'work/ui/captures/timed41-v1/{voice}-after.png') as im:
            for y0 in [0,36]:
                colors=im.crop((1,y0+17,320,y0+32)).getcolors(1);assert colors and colors[0][1]==(16,16,32)
    for row,b,s in zip(rows,build['discs'],static['discs']):
        assert digest(src/f'Eberouge (En) v0.1.41 (Disc {row["disc"]}).bin')==row['patched_sha256']==b['sha256'];assert digest(prepared/row['patch'])==row['patch_sha256'] and row['reconstruction']=='Every reconstructed byte matches.';assert s['EDC_ECC']=='PASS' and s['executable_exact40'] and b['all_other_raw_sectors_exact'] and b['ISO_table_unchanged']
    evidence={}
    def add(p):
        p=Path(p);p=p if p.is_absolute() else ROOT/p;evidence[p.relative_to(ROOT).as_posix()]=digest(p)
    for p in (ROOT/'tools').glob('*41*.py'):add(p)
    for p in (ROOT/'work/ui/timed41-v1').iterdir():add(p)
    for p in (ROOT/'work/ui/captures/timed41-v1').iterdir():add(p)
    for name in ['session-plan.json','cleanup.json','runtime.log']:add(session/name)
    for p in (session/'tool-snapshot').glob('*.py'):add(p)
    assert read('work/translation/en/ui/timed41.en.json')['confirmation_action_label']=='Confirm details'
    for p in ['tools/local_overlay_delivery.py','tools/ui33_session.py','tools/readability_capture38.py','tools/intro_layer.py','tools/live_capture.py','tools/debug.py','tools/vcdiff.py','docs/timed41.md','work/translation/en/ui/creation-voice39.en.json','work/translation/en/ui/timed41.en.json',src/'timed-build.json',prepared/'manifest.json','work/source/timed41-static-v1/checks.json']:add(p)
    report={'version':'0.1.41','date':'2026-11-29','status':'Verified local temporary voice-caption build; no release.','validation':{'image_checksums':rows,'vcdiff_reconstruction':'Both patches reconstruct every byte of the final images.','five_temporary_captions_verified':True,'native_selected_runs_pass':True,'native_during_after_pairs':5,'framebuffers_each':2,'all_during_native_voice_playing':1,'all_after_voice_playing_and_natural_result':0,'caption_show_calls':10,'caption_delete_calls':10,'original_character_payloads_exact':1890,'new_native_caption_records':30,'new_script_calls':20,'changed_raw_sectors_per_disc':[s['changed_raw_sectors'] for s in static['discs']],'executable_audio_movies_save_data_and_other_scripts_exact40':True,'native_VM_stack_alignment_and_push_pop':static['native_VM_stack_alignment_and_push_pop'],'native_names':['Russiyong','Qualenac','Nack'],'native_birthday':[12,8],'visual_review':'All five complete captions and following clean fields inspected in both framebuffers; no seam clipping. Birthday font14 retained. Confirmation returns to Confirm details.','settings':'Owned muted emulator stopped; exact813-byte settings restored.'},'review_workflow':{'accuracy':'Five spoken lines unchanged from39 reviewed source; no semantic or wording changes. Existing blocking voice operands and original source branches retained.','editorial':'Subtitle lifetime follows each native voice; short field labels remain. Confirm details is the persistent UI action label after the complete spoken question clears.','proofreading':'Five full sentences, larger birthday font, both sprite halves, all during/after native pairs and Latin/default date confirmations checked.'},'qualifications':['Caption resources add native loading/object allocations in the existing two slots; loads finish before fade/voice and delete through original input wrappers. No new executable/font reservation, RAM extension or extra slot. Physical-console/resource-peak testing remains open.','VRAM captures freeze game state while copying; native flags establish voice lifecycle, not exact wall-clock alignment or direct audio audition.','Existing full-route, successful save/reload, populated/old-card and disc-handoff qualifications remain open.','Broader translation goal stays paused. No release or commit created.'],'evidence':dict(sorted(evidence.items()))}
    target=ROOT/'docs/reviews/v0.1.41.json';print(json.dumps({'output':str(target),'evidence_files':len(evidence),'captions':5,'source_calls_added':20,'native_voice_pairs':5},indent=2),flush=True)
    if a.write:assert not target.exists();target.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
