"""Bind final scoped34 review to completed native and readback evidence."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text())
def digest(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    build='work/source/fusion-v0134/final-candidate-v1/font-build.json'
    cpu='work/source/fusion-v0134/native-v2/native-font-cpu.json'
    date='work/ui/captures/font34-date-v4/checks.json'
    opening='work/ui/captures/font34-opening-v1/checks.json'
    ram='work/ui/captures/font34-opening-v1/physical-ram-check.json'
    intro='work/ui/captures/font34-intro-g2-v1/checks.json'
    native='work/source/movie-font-v0134/native-v1/manifest.json'
    visual='work/source/movie-font-v0134/visual-v1/manifest.json'
    b,c,d,o,r,i,n,v=map(read,[build,cpu,date,opening,ram,intro,native,visual])
    assert b['engine']['executable_sha256']==c['engine_sha256']
    assert (d['month'],d['day'],d['confirmed_answer'])==(12,8,2)
    assert o['candidate_sha256']==next(x['candidate_sha256'] for x in n if x['clip']=='XOPA')
    assert any(x['stage']=='natural-end' and x['last_header']>=2590 for x in o['observations'])
    assert any(x['stage']=='title' for x in o['observations'])
    assert r['VLC_output_pointers'] and r['every_observed_output_span_in_RAM_and_disjoint_from_font_bank']
    assert i['caption_ids']==i['card_ids']==list(range(12,17))
    assert len(n)==11 and sum(x['frames_checked'] for x in n)==7207 and all(x['all_native_return_and_canaries_pass'] for x in n)
    assert max(x['max_declared_words'] for x in n)==17376
    assert len(v)==11 and sum(len(x['samples']) for x in v)==333
    assert len(c['question_fields'])==176 and len(c['glyph_cases'])==190 and len(c['date_fields'])==45
    evidence=[build,cpu,date,opening,ram,intro,native,visual,
        'work/source/fusion-v0134/patches-v1/manifest.json','tools/fonts/fusion-pixel/upstream.json',
        'work/ui/font34-movie-review/manifest.json','work/ui/font34-movie-stress-v2/manifest.json','work/ui/font34-movie-boundaries/manifest.json',
        'work/ui/fusion-font34-layout.json']
    for name in ['date-session-v4','opening-session-v1','intro-session-g2-v1']:
        folder='work/source/fusion-v0134/'+name
        cleanup=read(folder+'/cleanup.json')
        assert cleanup['settings_byte_exact'] and cleanup['owned_emulator_stopped'] and cleanup['helper_exit_code']==0
        evidence.extend([folder+'/session-plan.json',folder+'/cleanup.json'])
    previews={
        'birthday':'work/ui/captures/font34-date-v4/birthday-12-8.png',
        'questionnaire':'work/ui/captures/font34-date-v4/questionnaire.png',
        'questionnaire-answer2':'work/ui/captures/font34-date-v4/questionnaire-answer2.png',
        'next-questionnaire':'work/ui/captures/font34-date-v4/next-questionnaire.png',
        'creation-confirmation':'work/ui/captures/font34-date-v4/creation-confirmation.png',
        'movie-first':'work/ui/captures/font34-opening-v1/frame-70-buffer-8.png',
        'movie-last':'work/ui/captures/font34-opening-v1/frame-2410-buffer-8.png',
        'font-profile':'work/ui/fusion-v0134-v2/LDBG15._TI.png'}
    evidence+=list(previews.values())
    for folder in ['font34-movie-review','font34-movie-stress-v2','font34-movie-boundaries']:
        evidence += [str(path.relative_to(ROOT)).replace('\\','/') for path in sorted((ROOT/'work/ui'/folder).glob('*.png'))]
    for path in sorted((ROOT/'work/ui/captures/font34-intro-g2-v1').glob('*.png')):evidence.append(str(path.relative_to(ROOT)).replace('\\','/'))
    review={
        'version':'0.1.34','date':'2026-11-28','status':'Verified local test build; no release.',
        'changes':['Birthday date uses slash and blank day suffix on all twelve zodiac overlays.',
            'Complete questionnaire and shared heading fields use native proportional Fusion Pixel rendering.',
            'Fusion Pixel runtime Latin glyphs, generated localized UI, sixteen introduction captions and eleven movie caption fonts.'],
        'validation':{
            'questionnaire_fields':176,'maximum_question_field_pixels':212,'glyph_converter_cases':190,'nonLatin_fallback_cases':3,
            'date_numeric_cases':45,'native_birthday':[12,8],'native_questionnaire_answer':2,'native_name_fields':3,
            'native_intro_ids':i['caption_ids'],'introduction_captions':16,'movie_extents_unchanged':11,
            'movie_captions_retained':179,'movie_changed_frames':7207,'max_declared_movie_words':17376,
            'movie_readback_samples':333,'native_opening_completed':True,'font_bank_preserved_after_opening':True,
            'physical_movie_buffer_ranges_checked':True,'script_changes':False,'English_wording_changes':False,
            'vcdiff_reconstruction':'Pending.','settings':'Owned sessions stopped and exact813-byte muted settings restored.'},
        'coverage':{'English_source_operands':64290,'additional_audio_introduction_captions':16,'source_locked_technical_operands_remaining':12},
        'visual_review':{'reviewer':'Primary agent, direct inspection of decoded native-resolution images; not an independent second review.',
            'movies':'All179 cue midpoints,66 compression-stress samples and88 first/last cue boundary samples inspected. Complete readable Fusion captions; expected caption appearance/removal at sampled edges.',
            'UI':'Exact12/8 birthday, Latin confirmation, complete questionnaire answers, selection highlight and following question inspected. Existing user-example questionnaire also inspected on the UI-only preview.',
            'introductions':'All five native caption captures (IDs12–16), including the complete71-character Mariann caption, are readable. Subsequent card-region crops show the caption removed. Full generated Mariann profile also inspected; native crops do not show the entire profile card.',
            'opening':'Actual early/final RGB24 buffer8 captures are readable; final title VRAM shows the transparent selector and github.com/retro-trans /0.1.34 footer. Other buffer8/248 pairs remain available as evidence.'},
        'limits':['Physical console, complete routes, save/reload, disc change and exact DMA/display/speech timing not verified.',
            'Direct audio audition unavailable. All prior movie/introduction wording qualifications and six movie recognition holds remain unchanged.',
            'Native profile runtime sampled IDs12–16 on Disc1; all16 sprites rebuilt and all shared assets/executable read back on both discs.',
            'Font reservation uses8KiB more original heap than33; opening buffer ranges and payload guards pass, other gameplay allocation patterns remain unverified.',
            'Original decorative lettering and illustrated button numerals remain artwork; fixed keyboard/name cell geometry is retained.'],
        'failed_trials':['Initial wrong selected-tab member names rejected by dry-run.','Date harness first pressed Down during the native20-frame selection delay; expected12/8 assertion caught actual12/1.',
            'Date harness v2/v3 repeatedly rearmed the input breakpoint for one-poll waits; preserved failed evidence. Replaced by multi-poll waits, native v4 passes12/8 and answer2.',
            'Initial stress-sheet CLI relative path rejected after first output image; resolved paths and preserved failed folder; v2 completes all66.'],
        'previews':previews,'evidence':{key:digest(key) for key in sorted(set(evidence))}}
    path=ROOT/'docs/reviews/v0.1.34.json'
    print(json.dumps({'output':str(path),'validation':review['validation'],'evidence_files':len(review['evidence'])},indent=2),flush=True)
    if a.write:
        assert not path.exists();path.write_text(json.dumps(review,indent=2)+'\n')

if __name__=='__main__':main()
