"""Remove only redundant full33 trial images after verified final promotion."""
import argparse,json
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];SOURCE=(ROOT/'work/source').resolve();OUTPUT=(ROOT/'work/output').resolve()
FOLDERS=['ui33-preview-v1','ui33-preview-v2','ui33-preview-v3','ui33-intro-preview-v1','ui33-intro-preview-v2']

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    with ZipFile(OUTPUT/'Eberouge_v0.1.33.zip') as z:
        assert z.testzip() is None
        for row in json.loads(z.read('patches/checksums.json')):
            latest=OUTPUT/f'Eberouge (En) v0.1.33 (Disc {row["disc"]}).bin';assert digest(latest)==row['patched_sha256']
    removals=[]
    for name in FOLDERS:
        folder=(SOURCE/name).resolve();folder.relative_to(SOURCE)
        for n in (1,2):
            image=folder/f'Eberouge (En) v0.1.33 (Disc {n}).bin'
            for path in (image,image.with_suffix('.cue')):
                target=path.resolve();target.relative_to(folder);target.relative_to(SOURCE)
                if target.exists():removals.append(target)
    print(json.dumps({'remove_only_redundant_full_trial_files':[str(x) for x in removals],
        'preserve':'All source, manifests, correction receipts, native RAM/VRAM and captures remain.'},indent=2),flush=True)
    if a.write:
        for path in removals:path.unlink()

if __name__=='__main__':main()
