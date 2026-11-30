"""Prepare reconstructing patch bytes while final runtime review is in progress."""
import argparse,json,mmap,hashlib
from pathlib import Path
from vcdiff import make,apply
from package_checkpoint import CompareSink,digest
from movie_subtitles import ROOT,dump
def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    images=[a.images/f'Eberouge (En) v0.1.32 (Disc {n}).bin' for n in (1,2)]
    print(json.dumps(dict(images=list(map(str,images)),output=str(a.output),scope='Local working VCDIFF bytes; compare every reconstructed byte. No image changes, archive/release or validation claim beyond reconstruction.'),indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True);rows=[]
    for n,image in enumerate(images,1):
        original=ROOT/f'Eberouge (Japan) (Disc {n}).bin'
        with original.open('rb') as sf,image.open('rb') as tf:
            with mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as source,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as target:
                patch=make(source,target);sink=CompareSink(target);assert apply(source,patch,sink)==len(target)==sink.position
        path=a.output/f'Eberouge-v0.1.32-disc{n}.xdelta';path.write_bytes(patch)
        rows.append(dict(disc=n,original_sha256=digest(original),patched_sha256=digest(image),
            patch_sha256=hashlib.sha256(patch).hexdigest(),patch=path.name,reconstruction='Every reconstructed byte matches.'))
        dump(a.output/'manifest.json',rows);print('Disc',n,'exact reconstruction passed',flush=True)
if __name__=='__main__':main()
