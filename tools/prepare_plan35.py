"""Prepare verified local35 patch bytes while native preview review runs."""
import argparse,hashlib,json,mmap
from pathlib import Path
from vcdiff import make,apply
from package_checkpoint import CompareSink,digest
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    images=[a.images/f'Eberouge (En) v0.1.35 (Disc {n}).bin' for n in (1,2)]
    print(json.dumps({'images':list(map(str,images)),'output':str(a.output),'scope':'Working VCDIFF files, exact reconstruction only. No publication or image changes.'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True);rows=[]
    for n,image in enumerate(images,1):
        original=ROOT/f'Eberouge (Japan) (Disc {n}).bin'
        with original.open('rb') as sf,image.open('rb') as tf:
            with mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as source,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as target:
                patch=make(source,target);sink=CompareSink(target);assert apply(source,patch,sink)==len(target)==sink.position
        path=a.output/f'Eberouge-v0.1.35-disc{n}.xdelta';path.write_bytes(patch)
        rows.append({'disc':n,'original_sha256':digest(original),'patched_sha256':digest(image),'patch_sha256':hashlib.sha256(patch).hexdigest(),'patch':path.name,'reconstruction':'Every reconstructed byte matches.'})
        (a.output/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n');print('Disc%d exact reconstruction passed'%n,flush=True)

if __name__=='__main__':main()
