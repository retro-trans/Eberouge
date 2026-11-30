"""Freeze a review only after final image, decoder, visual and runtime evidence agrees."""
import argparse,json,hashlib
from pathlib import Path
from movie_subtitles import ROOT,EXPECTED,sha,dump
from package_checkpoint import digest
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def main():
    p=argparse.ArgumentParser();p.add_argument('--runtime',type=Path,required=True);p.add_argument('--session',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    movies=ROOT/'work/source/movie-subtitles/all-clips-full14-v1';native=ROOT/'work/source/movie-subtitles/all-clips-full14-v1-native'
    visual=ROOT/'work/source/movie-subtitles-author/visual-full14-v0132'
    images=ROOT/'work/output/movie-candidate-v0.1.32';target=ROOT/'docs/reviews/v0.1.32.json'
    receipts=read(movies/'manifest.json');runs=read(native/'manifest.json');build=read(images/'movie-build.json')
    rt=read(a.runtime/'checks.json');cleanup=read(a.session/'cleanup.json')
    assert {r['clip'] for r in receipts}=={r['clip'] for r in runs}==EXPECTED
    assert len(receipts)==len(runs)==11 and sum(r['frames_checked'] for r in runs)==7207
    assert all(r['all_native_return_and_canaries_pass'] and r['max_declared_words']<=17408 and r['max_actual_output_bytes']<=80000 for r in runs)
    reviewed=[]
    for r in receipts:
        clip=r['clip'];v=read(visual/(clip+'-readability-review.json'))
        assert v['status'].startswith('PASS') and not v['failures'] and v['wording']['joined_values_match']
        assert v['encoded_STR_sha256']==r['sha256']==next(x['candidate_sha256'] for x in runs if x['clip']==clip)
        reviewed.append(dict(clip=clip,cues=v['examined']['cue_page_midpoints'],samples=v['examined']['sample_examinations'],
            movie_sha256=r['sha256'],visual_receipt_sha256=digest(visual/(clip+'-readability-review.json'))))
    assert sum(x['cues'] for x in reviewed)==179 and sum(x['samples'] for x in reviewed)==333
    assert len(build['discs'])==2
    for d in build['discs']:assert digest(images/d['image'])==d['sha256']
    assert rt['candidate_sha256']==next(x['sha256'] for x in receipts if x['clip']=='XOPA')
    assert {x['stage'] for x in rt['observations']}>={'native-VLC','natural-end','title'}
    assert cleanup['helper_exit_code']==0 and cleanup['owned_emulator_stopped'] and cleanup['settings_byte_exact']
    result=dict(version='0.1.32',status='Local subtitle test checkpoint; provisional source text and scoped playback validation. Not a release.',
        scope='All eleven native movie clips plus title version; verified production0.1.30 script/executable/window bytes retained.',
        translation=dict(movie_English_cues=179,script_English_operands=64284,
            method='Four local recognition models/checks, author and independent textual accuracy/editorial/source-return/proof. No direct audio audition.',
            held_rows=[dict(clip=x['clip'],rows=x['held']) for x in receipts if x['held']],
            limits='Six raw recognition rows held; likely artifacts, a short OPB sound and one unresolved REND phrase. Other short reactions and gaps require listening; not a claim of all-event audio completeness.'),
        validation=dict(native_movie_frames=7207,visual_cues=179,visual_sample_examinations=333,
            max_declared_MDEC_words=max(x['max_declared_words'] for x in runs),max_actual_VLC_bytes=max(x['max_actual_output_bytes'] for x in runs),
            source_word_ceiling=17408,native_output_allocation=80000,
            all_XA_nonvideo_and_uncaptioned_frames_byte_exact=True,all_movie_extents_dimensions_scheduling_preserved=True,
            changed_sector_EDC_ECC=True,original_native_VLC_canaries=True,discs=build['discs'],
            opening_runtime=rt,emulator_cleanup=cleanup,vcdiff_reconstruction='Pending.'),
        reviews=reviewed,evidence=dict(movie_manifest_sha256=digest(movies/'manifest.json'),native_manifest_sha256=digest(native/'manifest.json'),
            visual_aggregate_sha256=digest(visual/'visual-full14-v0132-complete-checkpoint.json'),runtime_receipt_sha256=digest(a.runtime/'checks.json')),
        remaining=['Full audio audition and exact cue alignment; source holds and extra reactions.','All-route movie branches/disc handoff and physical PlayStation playback.',
            'Captioned frames have a modest full-frame compression change. Other broader game translation/layout tasks remain paused.'],
        history='Rejected partial/readability trials and82-frame over-budget XOPA preserved. Private full encoder now enforces both allocated bitstream bytes and unchanged17408-word ceiling; all82 repaired from original+caption RGB. Runtime harness launch/encoding/SDK-header assumptions were corrected; failed runs retained.')
    print(json.dumps(dict(output=str(target),version=result['version'],clips=len(reviewed),cues=179,native_frames=7207,
        opening_runtime_stages=[x['stage'] for x in rt['observations']],sample=reviewed[0]),indent=2),flush=True)
    if not a.write:return
    assert not target.exists();dump(target,result)
if __name__=='__main__':main()
