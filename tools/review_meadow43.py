"""Freeze reviewed43 evidence for local packaging; preview first."""
import argparse,json
from pathlib import Path
from package_checkpoint import digest
import meadow43 as m
ROOT=m.ROOT
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    rows=read('work/source/meadow43-patches-v1/manifest.json');build=read(m.OUT/'meadow-build.json');static=read('work/source/meadow43-static-v1/checks.json');native=read('work/ui/captures/meadow43-v2/checks.json');session=ROOT/'work/source/meadow43-session-v2';cleanup=read(session/'cleanup.json')
    assert cleanup['settings_byte_exact'] and cleanup['owned_emulator_stopped'] and cleanup['helper_exit_code']==0
    assert len(native['captures'])==1 and 'EV_FER01:00B80' in native['captures'][0]['event']['associated_ids']
    assert static['status']=='PASS' and static['CPU']['cases']==172
    for row,b,s in zip(rows,build['discs'],static['discs']):
        assert row['patched_sha256']==b['sha256']==digest(m.OUT/f'Eberouge (En) v0.1.43 (Disc {row["disc"]}).bin')
        assert row['reconstruction']=='Every reconstructed byte matches.' and s['EDC_ECC']=='PASS'
    evidence={}
    def add(path):
        path=Path(path);path=path if path.is_absolute() else ROOT/path;evidence[path.relative_to(ROOT).as_posix()]=digest(path)
    for path in (ROOT/'tools').glob('*43*.py'):add(path)
    for folder in [m.ART,ROOT/'work/ui/captures/meadow43-v2',session/'tool-snapshot']:
        for path in folder.iterdir():
            if path.is_file():add(path)
    for path in [m.OUT/'engine.exe',m.OUT/'meadow-build.json','work/source/meadow43-patches-v1/manifest.json','work/source/meadow43-static-v1/checks.json','work/ui/meadow43-delivery.json','docs/meadow43.md','AGENTS.md','docs/gameplay-guide.html','tools/ui33_session.py','tools/local_overlay_delivery.py','tools/live_capture.py','tools/story_smoke.py','tools/letter_smoke.py','tools/debug.py','tools/fusion_font.py','tools/fonts/fusion-pixel/upstream.json','docs/debug_tools.md']:
        add(path)
    for name in ['session-plan.json','cleanup.json','runtime.log']:add(session/name)
    report={'version':m.VERSION,'date':'2026-11-30','status':'Verified local Meadow heading build; no release.','validation':{'image_checksums':rows,'font':'Fusion Pixel12 proportional Latin, native size','Meadow_assignments_covered':2,'existing_heading_wording_and_all_scripts_exact42':True,'CPU_cases':172,'other_location_labels_fallback':114,'native_selected_runs_pass':True,'native_scene':'EV_FER01:00B80','visual_review':'Meadow inspected in both native framebuffers, centered and unclipped, with readable native pixel glyphs. Existing banner and dialogue remain.','changed_raw_sectors_per_disc':[r['changed_raw_sectors'] for r in static['discs']],'EDC_ECC':'PASS','vcdiff_reconstruction':'Both patches reconstruct every byte of the final images.','same_EXE_length_heap_reservation_and_native_texture':True,'settings':'Owned emulator muted, stopped and exact813-byte settings restored.'},'review_workflow':{'accuracy':'Existing Meadow wording retained at both source assignments. No translation edits.','editorial':'Native12px pixel font and proportional spacing replace the smaller fixed-advance heading. No Noto Sans introduced.','proofreading':'Meadow spelling, center alignment, native16px strip fit, both framebuffers, title version and unchanged script bytes checked.'},'qualifications':['Controlled original DEBUG scene preview, not a full route or a save/reload test.','FWF6 consumes previously unused private capture bytes inside the unchanged12KiB font reservation; old capture tools must reject the new ABI.','GPU leaves are modeled in CPU checks; actual native rendering is separate evidence.','Only Meadow is restyled. Prior subtitle fonts and other labels remain inherited from42.','Physical-console, full-route, save/reload and disc-handoff qualifications remain open.','Broader translation goal stays paused. No commit or release created.'],'evidence':dict(sorted(evidence.items()))}
    report['delivery_exception']={'preserve_full_version':'0.1.42','reason':'User explicitly chose Keep the current game open on2026-11-30. No user-emulator stop or old BIN/CUE removal. Its patch ZIP is archived separately.'}
    report['qualifications']+=['Selected session-v2 captures both displayed buffers only; other VRAM is blank container padding. Session-v1 failed capture attribution after a preflight advanced the dialogue; retained as failed evidence.']
    target=ROOT/'docs/reviews/v0.1.43.json';print(json.dumps({'output':str(target),'evidence_files':len(evidence),'font':report['validation']['font'],'native_scene':report['validation']['native_scene']},indent=2),flush=True)
    if a.write:assert not target.exists();target.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
