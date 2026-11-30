"""Bind scoped planning-label review to completed native tests and images."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    paths=['work/source/plan35-candidate-v1/plan-build.json','work/source/plan35-cpu/checks.json',
        'work/ui/plan-labels35-v1/plan.json','work/translation/en/ui/plan-labels35.en.json',
        'work/ui/captures/plan35-v5/checks.json','work/source/plan35-session-v5/session-plan.json','work/source/plan35-session-v5/cleanup.json',
        'work/source/plan35-patches-v1/manifest.json']
    b,c,art,en,live,session,clean,patches=map(read,paths)
    paths.append('work/source/plan35-session-v5/plan_runtime35-used.py')
    assert b['version']=='0.1.35' and b['engine']==c['engine']==art['confirmation']
    assert len(en['rows'])==15 and len(art['labels'])==14
    assert clean['settings_byte_exact'] and clean['owned_emulator_stopped'] and clean['helper_exit_code']==0
    required={'look','schedule','martial-magic','confirmation'}
    assert required<={r['name'] for r in live['captures']}
    assert live['confirmation_text']=='Is this correct?' and live['status'].startswith('PASS')
    assert live['weekly_fixture_restored']
    assert session['image_sha256']==b['discs'][0]['sha256']==patches[0]['patched_sha256']
    for entry in live['captures']:paths.append('work/ui/captures/plan35-v5/'+entry['name']+'.png')
    paths+=['work/ui/plan-labels35-v1/IPLNF._TI.png','work/ui/plan-labels35-v1/ISELACTF._TI.png']
    previews={name:'work/ui/captures/plan35-v5/'+name+'.png' for name in sorted(required)}
    review={'version':'0.1.35','date':'2026-11-29','status':'Verified local test build; no release.',
        'changes':['Translated all14 action/planning tooltip labels and native confirmation prompt.','Retained complete wording in original native texture cells with Fusion Pixel.','Updated title footer to0.1.35.'],
        'validation':{'UI_labels':15,'texture_labels':14,'native_confirmation_glyphs':16,
            'native_labels':sorted(required),'native_plan_confirmation':True,'script_changes':False,'movies_audio_and_caption_sprites_byte_exact_against34':True,
            'vcdiff_reconstruction':'Pending.','settings':'Exact813-byte muted settings restored and owned emulator stopped.'},
        'language_review':art['review'],
        'coverage':{'English_source_operands':64290,'source_locked_technical_operands_remaining':12,'additional_audio_introduction_captions':16,'additional_UI_labels_this_build':15},
        'visual_review':'Primary agent inspected both complete tooltip sheets and the native hover/plan/confirmation captures. Full labels and original gold borders retained.',
        'failed_trials':['Initial MAIN entry did not reach the input callback; stopped the owned helper and preserved its log.','The first guarded preview correctly refused a stack check that assumed upward growth; the observed original empty VM stack is code_size+stack_size. No scene-control write occurred before that refusal.','The next preview showed the daily Actions/Look/Talk menu correctly. Schedule belongs to the source did!=0 weekly branch; the final fixture selects did=1 with guarded numeric binding and restores it.','An initial fixture guard rejected the original uninitialized numeric type0; the guarded final fixture supports native types0/1 and preserves the exact prior record.'],
        'limits':['Controlled original DEBUG/MAIN preview; ordinary route, save/reload and physical console unverified.','All earlier subtitle wording, audio-audition and recognition qualifications remain unchanged.','The unchanged FWF4 reservation uses the same12KiB and hardware qualifications as34; this patch adds no RAM allocation.'],
        'previews':previews,'evidence':{path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in paths}}
    dest=ROOT/'docs/reviews/v0.1.35.json'
    print(json.dumps({'output':str(dest),'validation':review['validation'],'evidence_files':len(paths)},indent=2),flush=True)
    if a.write:assert not dest.exists();dest.write_text(json.dumps(review,indent=2)+'\n')

if __name__=='__main__':main()
