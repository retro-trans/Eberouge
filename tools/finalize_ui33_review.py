"""Bind final33 evidence and refresh versioned coverage after all runtime gates."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8'))
def digest(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    build=read('work/source/ui33-intro-preview-v3/ui-build.json')
    baseline=read('work/output/movie-build.json');assert build['version']=='0.1.33' and baseline['version']=='0.1.32'
    movies=[]
    for new,old in zip(build['discs'],baseline['discs']):
        assert new['disc']==old['disc']
        by_clip={r['clip']:r for r in old['movies']}
        for row in new['movies']:
            assert row['extent_unchanged'] and row['raw_sha256']==by_clip[Path(row['path']).stem]['movie_sha256']
            movies.append(row)
    assert len(movies)==11
    names=read('work/ui/captures/ui33-names-v2/checks.json')
    assert [r['string'] for r in names if r['stage'].endswith('-confirmed')]==['Russiyong','Qualenac','Nack']
    displays=[r for r in names if r['stage'].endswith('-first-display')]
    assert len(displays)==3 and all(r['tab']==3 and r['no_user_tab_switch'] for r in displays)
    groups=['g0-v5','g1-v1','g2-v2'];ids=set();runtime=[];missing=[]
    for i,label in enumerate(groups):
        cap='work/ui/captures/intro33-'+label;session='work/source/intro33-runtime-'+label
        if not (ROOT/cap/'checks.json').exists() or not (ROOT/session/'cleanup.json').exists():missing.append(label);continue
        r=read(cap+'/checks.json');clean=read(session+'/cleanup.json')
        expected=set((range(1,6),range(6,12),range(12,17))[i])
        assert set(r['caption_ids'])==set(r['card_ids'])==expected
        assert clean['helper_exit_code']==0 and clean['settings_byte_exact'] and clean['owned_emulator_stopped']
        assert clean['settings_sha256']=='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'
        ids|=expected;runtime.extend([cap+'/checks.json',session+'/cleanup.json'])
    visual='work/source/character-intros-author/runtime-final-v1/native-visual-review.json'
    if not (ROOT/visual).is_file():missing.append('Independent final native visual review')
    print(json.dumps({'version':'0.1.33','native_name_fields':3,'native_introduction_ids':sorted(ids),'raw_movie_extents_retained':len(movies),'pending':missing},indent=2),flush=True)
    if not a.write:return
    assert not missing and ids==set(range(1,17))
    visual_data=read(visual)
    assert visual_data['status'].startswith('PASS') and visual_data['scope']['profiles']==16 and visual_data['scope']['total_images']==32
    for path,expected in visual_data['input_sha256'].items():assert digest(path)==expected,path
    evidence=[
        'work/source/name-editor/name-entry-v0133/name-layer-cpu-report.json',
        'work/source/name-editor/name-entry-v0133/name-layer-existing-controls.json',
        'work/source/character-intros-author/final-v1/author-complete-checkpoint.json',
        'work/source/character-intros-peer/intro-language-final-v1-peer.json',
        'work/source/character-intros-peer/intro-wrapper-native-cpu-peer.json',
        'work/source/character-intros-peer/intro-portrait-lifecycle-cpu-peer.json',
        'work/source/character-intros-peer/intro-corrected-native-v2-peer.json',
        'work/source/character-intros-peer/intro-script-loader-sentinel-peer.json',
        'work/source/character-intros-peer/intro-sorted-archive-native-lookup-peer.json',
        'work/source/character-intros-peer/intro-native-tim-codec-peer.json',
        'work/source/character-intros-author/implementation-audit-v1/sorted-directory-correction-addendum.json',
        'work/source/character-intros-author/implementation-audit-v1/guard-and-native-names-addendum.json',
        'work/ui/captures/ui33-names-v2/checks.json','work/source/ui33-runtime-v2/cleanup.json',
        'work/source/ui33-intro-preview-v3/ui-build.json','work/ui/title-refresh-v0133/title-plan.json',visual,*runtime]
    evidence += ['tools/intro_layer.py','tools/title_refresh33.py','tools/build_ui33.py',
                 'work/source/name-editor/name-entry-v0133/name_layer.py',
                 'work/translation/en/character-intros/final-v1/introductions.en.json',
                 'work/translation/en/character-intros/final-v1/intro-cue-plan.en.json',
                 'work/source/intro33-runtime-g2-v2/session-plan.json']
    # Final sorted tool only changes the resource directory; exact script is
    # already bound by the earlier wrapper, lifecycle and corrected-loader gates.
    review={'version':'0.1.33','date':'2026-11-28','status':'Verified local test build; no release.',
        'changes':['ImageGen restoration of title regions, original transparent flower selector, current footer.',
                   'Six Latin defaults plus ABC initialization and reviewed native mixed-byte name/creation layer.',
                   'Sixteen full introduction captions during original portrait voices, removed before profile cards.'],
        'validation':{'native_name_fields':3,'introduction_captions':16,'native_intro_groups':3,'native_caption_and_card_captures':32,
                      'movie_extents_unchanged':11,'movie_captions_retained':179,'vcdiff_reconstruction':'Pending',
                      'native_VM_wrappers':32,'native_script_bindings':317,'native_sorted_resource_lookups':1890,'native_TIM_parses':48,
                      'source_voice_and_string_spans':'All original142 literal spans and16 voice operands unchanged.',
                      'runtime_method':'Guarded original debug/group preview, native callbacks, no subtitle confirmation input; captures pause and perturb timing.',
                      'native_names_method':'Ordinary Right to Done and Circle; actual output allocations exact, no name value/state writes.',
                      'settings':'All owned sessions stop and restore the exact813-byte muted settings.'},
        'art':{'mode':'ImageGen edit','asset':'work/ui/title-refresh-v0133/imagegen-restoration.png','full_prompt':'work/ui/title-refresh-v0133/imagegen-prompt.txt'},
        'coverage':{'English_source_operands':64290,'additional_audio_introduction_captions':16,'source_locked_technical_operands_remaining':12},
        'limits':['Direct audio audition unavailable; three-model/source-context introduction wording remains qualified.',
                  'Existing movie recognition holds unchanged. Disc2 source lacks Euross v11233; no audio fabricated.',
                  'Live profile groups checked through Disc1; Disc2 direct boot did not reach the guarded title preview entry and was stopped. Shared caption archives/executable read back identically on both discs.',
                  'Uninterrupted natural attract loop, precise speech alignment, lip motion, complete routes, old-card persistence/save-reload and physical hardware not verified.'],
        'failed_trials':'Missing FUNC empty-name terminator and non-NUL YKLZ kind corrected; append-only directory reproduced native lookup failure/red-green pixels. Historical evidence retained separately.',
        'evidence':{path:digest(path) for path in evidence},
        'previews':{'title':'work/ui/captures/ui33-names-v2/title.png','Latin-default':'work/ui/captures/ui33-names-v2/surname.png',
                    'introduction':'work/ui/captures/intro33-g0-v5/01-caption.png'},'discs':build['discs']}
    target=ROOT/'docs/reviews/v0.1.33.json';assert not target.exists()
    target.write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
    fit=read('work/output/fit-report.json');assert fit['version']=='0.1.30' and fit['translated_operands']==64284
    backup=ROOT/'work/source/fit-report-v0.1.30-retained.json';assert not backup.exists();backup.write_bytes((ROOT/'work/output/fit-report.json').read_bytes())
    fit.update(version='0.1.33',base_render_checks_version='0.1.30',translated_operands=64290,translated_scripts=636,
               additional_introduction_captions=16,movie_captions=179,remaining_source_locked_technical_operands=12)
    (ROOT/'work/output/fit-report.json').write_text(json.dumps(fit,indent=2)+'\n',encoding='utf-8')
    print('Saved bound review and current coverage',flush=True)

if __name__=='__main__':main()
