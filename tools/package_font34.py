"""Package verified local Fusion34 patches, evidence and upstream font notices."""
import argparse,hashlib,json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];VERSION='0.1.34'

def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True)
    p.add_argument('--review',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True)
    p.add_argument('--write',action='store_true');a=p.parse_args()
    review=json.loads(a.review.read_text());assert review['version']==VERSION
    v=review['validation']
    assert (v['questionnaire_fields'],v['date_numeric_cases'],v['movie_changed_frames'])==(176,45,7207)
    assert v['native_birthday']==[12,8] and v['native_questionnaire_answer']==2
    assert v['native_opening_completed'] and v['font_bank_preserved_after_opening']
    assert v['physical_movie_buffer_ranges_checked'] and v['native_intro_ids']==list(range(12,17))
    checks=json.loads((a.prepared/'manifest.json').read_text());assert len(checks)==2
    images=[a.images/f'Eberouge (En) v{VERSION} (Disc {n}).bin' for n in (1,2)]
    output=ROOT/f'work/output/Eberouge_v{VERSION}.zip'
    print(json.dumps({'output':str(output),'images':list(map(str,images)),
        'review':str(a.review),'scope':'Verified patches and local evidence/font licenses; no release.'},indent=2),flush=True)
    if not a.write:return
    assert not output.exists();part=output.with_suffix('.zip.part');assert not part.exists()
    for key,expected in review['evidence'].items():assert digest(ROOT/key)==expected,key
    with ZipFile(part,'w',ZIP_DEFLATED,compresslevel=7) as z:
        written=set()
        def add(path,name=None):
            path=Path(path);name=name or path.relative_to(ROOT).as_posix()
            if name not in written:z.write(path,name);written.add(name)
        for row,image in zip(checks,images):
            assert row['disc']==images.index(image)+1
            assert digest(image)==row['patched_sha256']
            assert digest(ROOT/f'Eberouge (Japan) (Disc {row["disc"]}).bin')==row['original_sha256']
            patch=a.prepared/row['patch'];assert digest(patch)==row['patch_sha256']
            assert row['reconstruction']=='Every reconstructed byte matches.'
            add(patch,'patches/'+patch.name);add(image.with_suffix('.cue'),'patches/'+image.with_suffix('.cue').name)
        v['vcdiff_reconstruction']='Both patches reconstruct every byte of the final images.'
        v['image_checksums']=checks
        z.writestr('patches/checksums.json',json.dumps(checks,indent=2)+'\n')
        z.writestr('docs/reviews/v0.1.34.json',json.dumps(review,indent=2)+'\n')
        for path in [ROOT/'CHANGELOG.md',ROOT/'README.md',ROOT/'docs/fusion_font.md',ROOT/'docs/debug_tools.md',ROOT/'tools/vcdiff.py']:
            add(path)
        for path in (ROOT/'tools').glob('*font34*.py'):add(path)
        for name in ['fusion_font.py','font_engine34.py','font_art34.py','font_capture34.py','font_ui_runtime34.py','font_movie_runtime34.py','font_intro_runtime34.py','fetch_fusion_font.py','test_font_engine34.py']:
            add(ROOT/'tools'/name)
        fonts=ROOT/'tools/fonts/fusion-pixel'
        for folder in ['8','10','12']:
            for path in (fonts/folder).rglob('*'):
                if path.is_file():add(path)
        for name in ['LICENSE-OFL','upstream.json']:add(fonts/name)
        for path in review['evidence']:add(ROOT/path)
        for name,path in review['previews'].items():add(ROOT/path,'preview/'+name+'.png')
        for path in (ROOT/'work/ui/font34-movie-review').glob('*.png'):add(path)
        for path in (ROOT/'work/translation/en/movies/provisional-v2').glob('*.en.json'):add(path,'translation/en/movies/'+path.name)
        for path in (ROOT/'work/translation/en/character-intros/final-v1').glob('*.en.json'):add(path,'translation/en/character-intros/'+path.name)
        z.writestr('README.txt','Eberouge English local test build 0.1.34\n\n'
            'Apply each xdelta to its matching original Japanese BIN, then use the supplied CUE.\n'
            'Birthday dates use a slash with a blank day suffix. Questionnaire text uses proportional spacing and retains complete answers.\n'
            'Fusion Pixel fonts by TakWolf and contributors (2026.11.10), OFL 1.1; source fonts and notices included.\n'
            'Existing English subtitle wording and source qualifications remain unchanged; no direct audio audition is claimed.\n'
            'See docs/fusion_font.md and docs/reviews/v0.1.34.json for scoped evidence and hardware/save/route limits.\n'
            'This is a local test package, not a published release.\n')
    with ZipFile(part) as z:assert z.testzip() is None
    part.replace(output);a.review.write_text(json.dumps(review,indent=2)+'\n')
    print('Verified',output,output.stat().st_size,'bytes',flush=True)

if __name__=='__main__':main()
