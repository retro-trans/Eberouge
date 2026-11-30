"""Package the isolated local movie test build with byte-exact VCDIFF proof."""
import argparse,json,mmap,hashlib
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from package_checkpoint import CompareSink,digest
from vcdiff import make,apply
ROOT=Path(__file__).resolve().parents[1];VERSION='0.1.32'
def clock(seconds):
    ms=round(Fraction(str(seconds))*1000);s,ms=divmod(ms,1000);m,s=divmod(s,60);h,m=divmod(m,60)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--review',type=Path,required=True)
    p.add_argument('--cues',type=Path,default=ROOT/'work/translation/en/movies/provisional-v2');p.add_argument('--prepared',type=Path)
    p.add_argument('--write',action='store_true');a=p.parse_args()
    images=[a.images/f'Eberouge (En) v{VERSION} (Disc {n}).bin' for n in (1,2)]
    review=json.loads(a.review.read_text(encoding='utf-8'));assert review['version']==VERSION
    assert review['validation']['native_movie_frames']==7207 and review['validation']['visual_cues']==179
    runtime_visual=ROOT/'work/source/movie-subtitles-author/visual-full14-v0132/runtime-v7-framebuffer-visual-review.json'
    runtime_review=json.loads(runtime_visual.read_text(encoding='utf-8'));assert runtime_review['status'].startswith('PASS')
    review['validation']['runtime_visual_review']='Independent actual first/final caption buffers and title URL/version pass.'
    review['evidence']['runtime_visual_receipt_sha256']=digest(runtime_visual)
    prepared={r['disc']:r for r in json.loads((a.prepared/'manifest.json').read_text(encoding='utf-8'))} if a.prepared else None
    assert all(x.is_file() and x.with_suffix('.cue').is_file() for x in images)
    out=ROOT/f'work/output/Eberouge_v{VERSION}.zip'
    cues=[json.loads(p.read_text(encoding='utf-8')) for p in sorted(a.cues.glob('*.en.json'))]
    assert len(cues)==11 and sum(len(x['cues']) for x in cues)==179
    print(json.dumps(dict(output=str(out),images=list(map(str,images)),clips=len(cues),cues=179,
        scope='Local test patch, no release/publication. Full reconstruction compare for both images; source review limitations included.'),indent=2),flush=True)
    if not a.write:return
    assert not out.exists();temp=out.with_suffix('.zip.part');assert not temp.exists();checks=[]
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
        for n,image in enumerate(images,1):
            original=ROOT/f'Eberouge (Japan) (Disc {n}).bin'
            if prepared:
                cached=prepared[n];patch=(a.prepared/cached['patch']).read_bytes()
                assert digest(original)==cached['original_sha256'] and digest(image)==cached['patched_sha256']
                assert hashlib.sha256(patch).hexdigest()==cached['patch_sha256']
                assert cached['reconstruction']=='Every reconstructed byte matches.'
            else:
                with original.open('rb') as sf,image.open('rb') as tf:
                    with mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as source,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as target:
                        patch=make(source,target);sink=CompareSink(target)
                        assert apply(source,patch,sink)==len(target)==sink.position
            z.writestr(f'patches/Eberouge-v{VERSION}-disc{n}.xdelta',patch)
            z.write(image.with_suffix('.cue'),'patches/'+image.with_suffix('.cue').name)
            checks.append(dict(disc=n,original_sha256=digest(original),patched_sha256=digest(image),patch_sha256=hashlib.sha256(patch).hexdigest()))
            print('Disc',n,'every reconstructed byte matches',flush=True)
        review.setdefault('validation',{}).update(vcdiff_reconstruction='Both patches reconstruct every byte of the final images.',image_checksums=checks)
        z.writestr('patches/checksums.json',json.dumps(checks,indent=2)+'\n')
        z.writestr(f'docs/reviews/v{VERSION}.json',json.dumps(review,indent=2)+'\n')
        z.write(runtime_visual,f'docs/reviews/v{VERSION}-runtime-visual.json')
        for path in (ROOT/'CHANGELOG.md',ROOT/'docs/movie_subtitles.md',ROOT/'tools/vcdiff.py'):
            z.write(path,path.relative_to(ROOT).as_posix())
        for name,label in [('frame-70-buffer-8.png','opening.png'),('frame-2410-buffer-8.png','final-opening-caption.png')]:
            z.write(ROOT/'work/ui/captures/v0132-movie-runtime-v7'/name,'preview/'+label)
        for path in sorted(a.cues.glob('*.en.json')):
            z.write(path,'translation/en/movies/'+path.name)
            d=json.loads(path.read_text(encoding='utf-8'));srt=[]
            for i,c in enumerate(d['cues'],1):
                start=Fraction(str(c['start']))+Fraction(11,75);end=Fraction(str(c['end']))+Fraction(11,75)
                srt.append(f'{i}\n{clock(start)} --> {clock(end)}\n{c["english"]}\n')
            z.writestr('translation/en/movies/'+d['clip']+'.srt','\n'.join(srt))
        z.writestr('README.txt',
            'Eberouge English movie subtitle test build0.1.32\n\n'
            'Apply each xdelta to the matching original Japanese BIN; use the supplied CUE filename.\n'
            'All11 native clips contain timed English captions. Audio, timing and physical movie extents are preserved.\n'
            'This test build uses production0.1.30 scripts/engine. The separate0.1.31 name experiment is not included.\n'
            'Subtitle wording is provisional: six uncertain recognition rows are held, including one short REND phrase.\n'
            'Full-clip audio audition, physical hardware and complete route playback remain unverified; see the review.\n'
            'The SRTs are editable reference sidecars aligned to first-video-frame time; the game uses baked captions.\n'
            'This is a local test package, not a published release.\n')
    with ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(out);a.review.write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
    print('Verified',out,out.stat().st_size,'bytes',flush=True)
if __name__=='__main__':main()
