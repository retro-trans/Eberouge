"""Move only hash-bound final36 images after package validation."""
import argparse,json,shutil
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];OUTPUT=(ROOT/'work/output').resolve()

def main():
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    source=a.images.resolve();source.relative_to((ROOT/'work/source/queue36-candidate-v1').resolve());moves=[]
    with ZipFile(OUTPUT/'Eberouge_v0.1.36.zip') as z:
        assert z.testzip() is None
        review=json.loads(z.read('docs/reviews/v0.1.36.json'));v=review['validation']
        assert v['native_progression'] and v['native_false_page_waits_before_progression']==0
        assert v['vcdiff_reconstruction']=='Both patches reconstruct every byte of the final images.'
        for row in json.loads(z.read('patches/checksums.json')):
            image=source/f'Eberouge (En) v0.1.36 (Disc {row["disc"]}).bin';assert digest(image)==row['patched_sha256']
            for path in [image,image.with_suffix('.cue')]:
                path.resolve().relative_to(source);dest=(OUTPUT/path.name).resolve();dest.relative_to(OUTPUT);assert not dest.exists()
                if path.suffix=='.cue':assert path.read_bytes()==z.read('patches/'+path.name)
                moves.append((path,dest))
    print(json.dumps({'moves':[[str(x),str(y)] for x,y in moves],'scope':'Promote only verified36 images/CUEs; historical retention separately.'},indent=2),flush=True)
    if not a.write:return
    for src,dest in moves:src.replace(dest)
    shutil.copy2(source/'queue-build.json',OUTPUT/'queue-build.json')
    print('Promoted both verified36 images and CUEs',flush=True)

if __name__=='__main__':main()
