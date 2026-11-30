"""Exact original-disc42 VCDIFF reconstruction, no publication."""
import argparse, hashlib, json, mmap
from pathlib import Path
from vcdiff import make, apply
from package_checkpoint import CompareSink, digest
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();images=ROOT/'work/source/questionnaire42-candidate-v1';out=ROOT/'work/source/questionnaire42-patches-v1'
    print(json.dumps({'images':str(images),'output':str(out),'scope':'Two original-disc patches, every reconstructed byte compared.'},indent=2),flush=True)
    if not a.write:return
    assert not out.exists();out.mkdir(parents=True);rows=[]
    for d in (1,2):
        original=ROOT/f'Eberouge (Japan) (Disc {d}).bin';image=images/f'Eberouge (En) v0.1.42 (Disc {d}).bin'
        with original.open('rb') as sf,image.open('rb') as tf,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as source,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as target:
            patch=make(source,target);sink=CompareSink(target);assert apply(source,patch,sink)==len(target)==sink.position
        name=f'Eberouge-v0.1.42-disc{d}.xdelta';(out/name).write_bytes(patch);rows.append({'disc':d,'original_sha256':digest(original),'patched_sha256':digest(image),'patch_sha256':hashlib.sha256(patch).hexdigest(),'patch':name,'reconstruction':'Every reconstructed byte matches.'});(out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n');print('Disc',d,'exact reconstruction PASS',flush=True)
if __name__=='__main__':main()
