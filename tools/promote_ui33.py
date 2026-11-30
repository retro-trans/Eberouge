"""Promote only hash-bound33 images after local package validation."""
import argparse,json,shutil
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];OUTPUT=(ROOT/'work/output').resolve();SOURCE=(ROOT/'work/source/ui33-intro-preview-v3').resolve()

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    package=OUTPUT/'Eberouge_v0.1.33.zip';moves=[]
    with ZipFile(package) as z:
        assert z.testzip() is None
        checks=json.loads(z.read('patches/checksums.json'));review=json.loads(z.read('docs/reviews/v0.1.33.json'))
        assert review['validation']['native_intro_groups']==3 and review['validation']['introduction_captions']==16
        assert review['validation']['vcdiff_reconstruction']=='Both patches reconstruct every byte of the final images.'
        for row in checks:
            image=SOURCE/f'Eberouge (En) v0.1.33 (Disc {row["disc"]}).bin'
            assert digest(image)==row['patched_sha256']
            for path in (image,image.with_suffix('.cue')):
                path.resolve().relative_to(SOURCE);dest=(OUTPUT/path.name).resolve();dest.relative_to(OUTPUT);assert not dest.exists()
                if path.suffix=='.cue':assert path.read_bytes()==z.read('patches/'+path.name)
                moves.append((path,dest))
    print(json.dumps({'moves':[[str(x),str(y)] for x,y in moves],'scope':'Move only four verified33 output files; older32 retention is a separate verified step.'},indent=2),flush=True)
    if not a.write:return
    for src,dest in moves:src.replace(dest)
    shutil.copy2(SOURCE/'ui-build.json',OUTPUT/'ui-build.json')
    print('Promoted both verified33 images and CUEs',flush=True)

if __name__=='__main__':main()
