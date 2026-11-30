"""Package original-disc patches, complete UI labels and pinned font notices."""
import argparse,hashlib,json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];VERSION='0.1.37'

def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--replace',action='store_true');p.add_argument('--write',action='store_true');a=p.parse_args()
    review_path=ROOT/'docs/reviews/v0.1.37.json';review=json.loads(review_path.read_text());v=review['validation']
    assert v['native_loading_cards']==5 and v['other_disc_files_raw_exact']
    rows=json.loads((a.prepared/'manifest.json').read_text());assert [r['disc'] for r in rows]==[1,2]
    output=ROOT/f'work/output/Eberouge_v{VERSION}.zip'
    if output.exists():
        assert a.replace,'Existing package requires explicit --replace'
        with ZipFile(output) as previous:
            assert previous.testzip() is None and json.loads(previous.read('patches/checksums.json'))==rows
    print(json.dumps({'output':str(output),'images':str(a.images),'scope':'Verified local patches, native evidence, loading-card art and font notices. No release.'},indent=2),flush=True)
    if not a.write:return
    temp=output.with_suffix('.zip.part');assert not temp.exists()
    for path,expected in review['evidence'].items():assert digest(ROOT/path)==expected,path
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
        written=set()
        def add(path,name=None):
            path=Path(path);name=name or path.relative_to(ROOT).as_posix()
            if name not in written:z.write(path,name);written.add(name)
        for r in rows:
            image=a.images/f'Eberouge (En) v{VERSION} (Disc {r["disc"]}).bin';assert digest(image)==r['patched_sha256']
            assert digest(ROOT/f'Eberouge (Japan) (Disc {r["disc"]}).bin')==r['original_sha256']
            patch=a.prepared/r['patch'];assert digest(patch)==r['patch_sha256'] and r['reconstruction']=='Every reconstructed byte matches.'
            add(patch,'patches/'+patch.name);add(image.with_suffix('.cue'),'patches/'+image.with_suffix('.cue').name)
        v['vcdiff_reconstruction']='Both patches reconstruct every byte of the final images.';v['image_checksums']=rows
        z.writestr('patches/checksums.json',json.dumps(rows,indent=2)+'\n')
        z.writestr('docs/reviews/v0.1.37.json',json.dumps(review,indent=2)+'\n')
        for path in review['evidence']:add(ROOT/path)
        for name in ['docs/loading37.md','docs/reviews/v0.1.36.json','docs/queue36.md','docs/reviews/v0.1.35.json','work/translation/en/ui/loading37.en.json','work/translation/en/ui/plan-labels35.en.json','tools/week_trace.py','tools/plan_runtime35.py','tools/plan_capture35.py','tools/font_capture34.py','README.md','CHANGELOG.md','docs/plan35.md','docs/debug_tools.md','docs/fusion_font.md','docs/ui33.md','docs/movie_subtitles.md','docs/reviews/v0.1.34.json','docs/reviews/v0.1.33.json','tools/vcdiff.py']:add(ROOT/name)
        for path in (ROOT/'tools').glob('*37*.py'):add(path)
        for path in (ROOT/'tools').glob('*36*.py'):add(path)
        for path in (ROOT/'work/ui/loading37-v1/selected-v2').glob('*'):add(path)
        for name in ('prompts.json','DRANOI-prompt.txt','inventory.json','conversion.json'):add(ROOT/'work/ui/loading37-v1'/name)
        fonts=ROOT/'tools/fonts/fusion-pixel'
        for size in ('8','10','12'):
            for path in (fonts/size).rglob('*'):
                if path.is_file():add(path)
        for name in ('LICENSE-OFL','upstream.json'):add(fonts/name)
        for path in (ROOT/'work/translation/en/movies/provisional-v2').glob('*.en.json'):add(path,'translation/en/movies/'+path.name)
        for path in (ROOT/'work/translation/en/character-intros/final-v1').glob('*.en.json'):add(path,'translation/en/character-intros/'+path.name)
        z.writestr('README.txt','Eberouge English local test build0.1.37\n\nApply each patch to its matching original Japanese BIN and use the supplied CUE.\n\nTranslates all five loading/disc-change cards using ImageGen lettering. Retains the36 queue repair and all prior translations and gameplay data. Boot the new CUE; older emulator save states contain the faulty code.\n\nFusion Pixel by TakWolf and contributors, pinned2026.11.10; OFL1.1 and source fonts/notices included.\n\nSee docs/loading37.md and docs/reviews/v0.1.37.json for source/CPU/native checks and existing hardware/save/audio qualifications. This is a local test package, not a published release.\n')
    with ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(output);review_path.write_text(json.dumps(review,indent=2)+'\n');print('Verified',output,output.stat().st_size,'bytes',flush=True)

if __name__=='__main__':main()
