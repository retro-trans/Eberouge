"""Prepare exact-reconstructing original-disc43 patches; preview by default."""
import argparse,hashlib,json,mmap
from vcdiff import make,apply
from package_checkpoint import CompareSink,digest
import meadow43 as m
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=m.ROOT/'work/source/meadow43-patches-v1'
    print(json.dumps({'images':str(m.OUT),'output':str(out),'scope':'Original-disc VCDIFF patches with every reconstructed byte compared.'},indent=2),flush=True)
    if not a.write:return
    assert not out.exists();out.mkdir(parents=True);rows=[]
    for d in (1,2):
        source=m.ROOT/f'Eberouge (Japan) (Disc {d}).bin';target=m.OUT/f'Eberouge (En) v0.1.43 (Disc {d}).bin'
        with source.open('rb') as sf,target.open('rb') as tf,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as src,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as dst:
            patch=make(src,dst);sink=CompareSink(dst);assert apply(src,patch,sink)==len(dst)==sink.position
        name=f'Eberouge-v0.1.43-disc{d}.xdelta';(out/name).write_bytes(patch);rows.append({'disc':d,'original_sha256':digest(source),'patched_sha256':digest(target),'patch_sha256':hashlib.sha256(patch).hexdigest(),'patch':name,'reconstruction':'Every reconstructed byte matches.'});(out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n');print('Disc',d,'exact reconstruction PASS',flush=True)
if __name__=='__main__':main()
