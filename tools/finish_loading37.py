"""Archive prior queue metadata and record the loading-card overlay."""
import argparse,json,shutil
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    out=(ROOT/'work/output').resolve();archive=(ROOT/'work/source/patches/v0136').resolve();archive.relative_to((ROOT/'work/source').resolve())
    with ZipFile(out/'Eberouge_v0.1.37.zip') as z:
        assert z.testzip() is None
        for row in json.loads(z.read('patches/checksums.json')):assert digest(out/f'Eberouge (En) v0.1.37 (Disc {row["disc"]}).bin')==row['patched_sha256']
    src=out/'queue-build.json';dest=archive/'queue-build.json';assert not dest.exists() and json.loads(src.read_text())['version']=='0.1.36'
    fit=out/'fit-report.json';backup=ROOT/'work/source/fit-report-v0.1.36-retained.json';assert not backup.exists()
    report=json.loads(fit.read_text());assert report['version']=='0.1.36';report['version']='0.1.37'
    report['loading_card_assets']=5;report['loading_card_review']='docs/reviews/v0.1.37.json'
    print(json.dumps({'archive_metadata':[str(src),str(dest)],'preserve_old_fit_report':str(backup),'update_fit_version':'0.1.37','scope':'Retain historical script/font counts and distinguish the five artwork captions.'},indent=2),flush=True)
    if a.write:
        archive.mkdir(parents=True,exist_ok=True);src.replace(dest);shutil.copy2(fit,backup);fit.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
