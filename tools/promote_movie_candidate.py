"""Move only verified latest movie test BIN/CUE files into output root."""
import argparse,json
from pathlib import Path
from zipfile import ZipFile
from movie_subtitles import ROOT,dump
from package_checkpoint import digest
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    output=(ROOT/'work/output').resolve();candidate=(output/'movie-candidate-v0.1.32').resolve()
    assert candidate.parent==output
    with ZipFile(output/'Eberouge_v0.1.32.zip') as z:
        assert z.testzip() is None;checks=json.loads(z.read('patches/checksums.json'));moves=[]
        for r in checks:
            image=candidate/f'Eberouge (En) v0.1.32 (Disc {r["disc"]}).bin'
            assert digest(image)==r['patched_sha256']
            cue=image.with_suffix('.cue');assert cue.read_bytes()==z.read('patches/'+cue.name)
            for source in (image,cue):
                source=source.resolve();target=output/source.name
                assert source.parent==candidate and target.parent==output and not target.exists()
                moves.append((source,target))
    print(json.dumps(dict(moves=[dict(source=str(s),target=str(t)) for s,t in moves],
        scope='Verified32 images/CUEs only, same-volume move; no removal or original/source changes.'),indent=2),flush=True)
    if not a.write:return
    for source,target in moves:source.replace(target)
    dump(output/'movie-build.json',json.loads((candidate/'movie-build.json').read_text(encoding='utf-8')))
    print('Verified latest movie test images now in output root',flush=True)
if __name__=='__main__':main()
