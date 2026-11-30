"""Bind baseline reproduction, parser regression and native progression evidence."""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    paths=['work/source/queue36-candidate-v1/queue-build.json','work/source/dialogue-queue36-cpu-v2/checks.json',
        'work/ui/captures/week-trace35-v1/checks.json','work/source/week-trace35-session-v1/session-plan.json','work/source/week-trace35-session-v1/cleanup.json',
        'work/ui/captures/week36-v2/checks.json','work/source/week36-session-v2/session-plan.json','work/source/week36-session-v2/cleanup.json','work/source/queue36-patches-v1/manifest.json']
    build,cpu,baseline,oldsession,oldclean,native,session,clean,patches=map(read,paths)
    assert len(cpu['cases'])==54 and len(cpu['intentional_page_wait_cases'])==3
    assert cpu['baseline_heading']['last']['pending']==64543 and cpu['baseline_heading']['last']['reader']==2
    assert baseline['weekly_trace_summary']['overflow_waits']==30
    assert all(c['settings_byte_exact'] and c['owned_emulator_stopped'] and c['helper_exit_code']==0 for c in (oldclean,clean))
    proof=native['automatic_lesson_proof'];assert proof['message_count']==2 and proof['exact_heading_bytes']==18
    assert proof['page_waits_before_next_message']==0 and proof['injected_confirm_after_first_heading']==0 and native['weekly_fixture_restored']
    assert build['engine']==cpu['patch'] and session['image_sha256']==patches[0]['patched_sha256']==build['discs'][0]['sha256']
    paths+=['work/ui/captures/week36-v2/automatic-progression.png','work/ui/captures/week36-v1/lesson-1-heading.png',
        'work/ui/captures/week-trace35-v1/overflow-01.png','work/ui/captures/week-trace35-v1/overflow-02.png',
        'tools/dialogue_queue36.py','tools/queue_capture36.py','tools/week_runtime36_v2.py','tools/plan_runtime35.py']
    review={'version':'0.1.36','date':'2026-11-29','status':'Verified local bug-fix build; no release.',
        'changes':['Fix mixed ASCII queue decrement that replayed stale planning text and required repeated lesson confirmations.','Update title footer to0.1.36.'],
        'validation':{'normal_parser_cases':54,'printable_ASCII_glyphs':95,'intentional_page_wait_cases':3,
            'baseline_false_page_waits_observed':30,'native_exact_heading_bytes':18,'native_false_page_waits_before_progression':0,
            'injected_confirm_after_first_heading':0,'native_progression':True,'script_or_gameplay_data_changes':False,
            'vcdiff_reconstruction':'Pending.','settings':'Owned baseline/final sessions stopped and exact813-byte muted settings restored.'},
        'root_cause':build['engine'],'native_proof':proof,
        'coverage':{'English_source_operands':64290,'source_locked_technical_operands_remaining':12,'additional_audio_introduction_captions':16},
        'limits':['Guarded original DEBUG/MAIN weekly fixture; ordinary routes, save/reload, physical console and exact display timing unverified.',
            'Captures pause/advance the debug scene; the final event interval contains no captures until both source messages and exact heading drain are recorded.',
            'An earlier corrected trace reached the Sunday message while capturing but missed callbacks, so its first screenshot is progression evidence, not a Monday-heading capture.',
            'Older emulator save states retain the faulty code and possibly a corrupt queue. Boot the new CUE to load the fix.',
            'Existing subtitle audio/source qualifications remain unchanged.'],
        'previews':{'automatic-progression':'work/ui/captures/week36-v2/automatic-progression.png','baseline-corrupt-text':'work/ui/captures/week-trace35-v1/overflow-01.png'},
        'evidence':{path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in paths}}
    dest=ROOT/'docs/reviews/v0.1.36.json';print(json.dumps({'output':str(dest),'validation':review['validation'],'native_proof':proof},indent=2),flush=True)
    if a.write:assert not dest.exists();dest.write_text(json.dumps(review,indent=2)+'\n')

if __name__=='__main__':main()
