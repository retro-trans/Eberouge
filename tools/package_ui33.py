"""Package scoped33 local test patches after native runtime/source gates."""
import argparse,hashlib,json,mmap
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from package_checkpoint import CompareSink,digest
from vcdiff import make,apply
ROOT=Path(__file__).resolve().parents[1];VERSION='0.1.33'

def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--review',type=Path,required=True)
    p.add_argument('--prepared',type=Path);p.add_argument('--write',action='store_true');a=p.parse_args()
    images=[a.images/f'Eberouge (En) v{VERSION} (Disc {n}).bin' for n in (1,2)]
    review=json.loads(a.review.read_text(encoding='utf-8'));assert review['version']==VERSION
    assert review['validation']['introduction_captions']==16 and review['validation']['movie_extents_unchanged']==11
    assert review['validation']['native_name_fields']==3 and review['validation']['native_intro_groups']==3
    out=ROOT/f'work/output/Eberouge_v{VERSION}.zip'
    print(json.dumps({'output':str(out),'images':list(map(str,images)),'scope':'Local review/test only; exact reconstruction of both original-disc patches. No release.'},indent=2),flush=True)
    if not a.write:return
    assert not out.exists();temp=out.with_suffix('.zip.part');assert not temp.exists();checks=[]
    prepared={r['disc']:r for r in json.loads((a.prepared/'manifest.json').read_text())} if a.prepared else None
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
        for n,image in enumerate(images,1):
            original=ROOT/f'Eberouge (Japan) (Disc {n}).bin'
            if prepared:
                cached=prepared[n];patch=(a.prepared/cached['patch']).read_bytes()
                assert digest(original)==cached['original_sha256'] and digest(image)==cached['patched_sha256']
                assert hashlib.sha256(patch).hexdigest()==cached['patch_sha256'] and cached['reconstruction']=='Every reconstructed byte matches.'
            else:
                with original.open('rb') as sf,image.open('rb') as tf:
                    with mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as source,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as target:
                        patch=make(source,target);sink=CompareSink(target);assert apply(source,patch,sink)==len(target)==sink.position
            z.writestr(f'patches/Eberouge-v{VERSION}-disc{n}.xdelta',patch)
            z.write(image.with_suffix('.cue'),'patches/'+image.with_suffix('.cue').name)
            checks.append({'disc':n,'original_sha256':digest(original),'patched_sha256':digest(image),'patch_sha256':hashlib.sha256(patch).hexdigest()})
            print('Disc%d exact reconstruction passed'%n,flush=True)
        review['validation']['vcdiff_reconstruction']='Both patches reconstruct every byte of the final images.'
        review['validation']['image_checksums']=checks
        z.writestr('patches/checksums.json',json.dumps(checks,indent=2)+'\n')
        z.writestr('docs/reviews/v0.1.33.json',json.dumps(review,indent=2)+'\n')
        paths=[ROOT/'CHANGELOG.md',ROOT/'docs/ui33.md',ROOT/'tools/vcdiff.py',ROOT/'tools/build_ui33.py',ROOT/'tools/intro_layer.py',ROOT/'tools/title_refresh33.py',
               ROOT/'work/translation/en/character-intros/final-v1/introductions.en.json',ROOT/'work/translation/en/character-intros/final-v1/intro-cue-plan.en.json',
               ROOT/'work/ui/title-refresh-v0133/imagegen-prompt.txt',ROOT/'work/ui/title-refresh-v0133/title-plan.json',
               ROOT/'work/source/character-intros-peer/intro-language-final-v1-peer.json']
        written=set()
        for path in paths:
            name=path.relative_to(ROOT).as_posix()
            z.write(path,name);written.add(name)
        for path in review['evidence']:
            if path not in written:
                z.write(ROOT/path,path);written.add(path)
        visual=json.loads((ROOT/'work/source/character-intros-author/runtime-final-v1/native-visual-review.json').read_text(encoding='utf-8'))
        for path in visual['input_sha256']:
            if path.endswith('.png') and path not in written:z.write(ROOT/path,path);written.add(path)
        z.write(ROOT/'work/ui/title-refresh-v0133/imagegen-restoration.png','work/ui/title-refresh-v0133/imagegen-restoration.png')
        for name,path in review.get('previews',{}).items():z.write(ROOT/path,'preview/'+name+'.png')
        # Keep the existing editable movie sidecars with their original review notes.
        for path in sorted((ROOT/'work/translation/en/movies/provisional-v2').glob('*.en.json')):
            z.write(path,'translation/en/movies/'+path.name)
        z.writestr('README.txt','Eberouge English local test build0.1.33\n\n'
            'Apply each xdelta to the matching original Japanese BIN and use its supplied CUE.\n'
            'Fixes the title selector with ImageGen background restoration, adds16 native character-introduction captions, and starts all name fields on ABC with Russiyong / Qualenac / Nack.\n'
            'Retains all eleven subtitled movies from0.1.32 byte for byte.\n'
            'Introduction wording uses three local recognizers and story-source context; direct audio audition remains unverified. The earlier movie recognition holds are unchanged.\n'
            'See docs/reviews/v0.1.33.json for native runtime evidence and open physical-hardware/save/route limits.\n'
            'This is a local test package, not a published release.\n')
    with ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(out);a.review.write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
    print('Verified',out,out.stat().st_size,'bytes',flush=True)

if __name__=='__main__':main()
