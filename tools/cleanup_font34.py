"""Remove only hash-verified superseded UI preview ROMs after final promotion."""
import argparse,json
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    output=(ROOT/'work/output').resolve();folder=(ROOT/'work/source/fusion-v0134/ui-preview-v1').resolve()
    folder.relative_to((ROOT/'work/source/fusion-v0134').resolve())
    with ZipFile(output/'Eberouge_v0.1.34.zip') as z:
        assert z.testzip() is None
        for row in json.loads(z.read('patches/checksums.json')):
            assert digest(output/f'Eberouge (En) v0.1.34 (Disc {row["disc"]}).bin')==row['patched_sha256']
    removals=[]
    report=json.loads((folder/'font-build.json').read_text())
    for row in report['discs']:
        image=(folder/row['image']).resolve();image.relative_to(folder);assert image.parent==folder
        assert digest(image)==row['sha256']
        cue=image.with_suffix('.cue');assert image.name in cue.read_text()
        removals.extend([image,cue])
    metadata=[]
    archive=(ROOT/'work/source/patches').resolve()
    for name,version in [('ui-build.json','0.1.33'),('movie-build.json','0.1.32')]:
        src=(output/name).resolve();src.relative_to(output)
        assert json.loads(src.read_text())['version']==version
        dest=(archive/('v'+version.replace('.',''))/name).resolve();dest.relative_to(archive);assert not dest.exists()
        metadata.append((src,dest))
    print(json.dumps({'verified_superseded_preview_removals':list(map(str,removals)),
        'archive_old_metadata':[[str(x),str(y)] for x,y in metadata],
        'retained':'Final output ROMs, source originals, every preview log/art/capture and font-build metadata.'},indent=2),flush=True)
    if a.write:
        for src,dest in metadata:
            dest.parent.mkdir(parents=True,exist_ok=True);src.replace(dest)
        for path in removals:path.unlink()

if __name__=='__main__':main()
