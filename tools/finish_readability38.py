"""Preserve37 metadata and annotate historical fit counts with scoped38 checks."""
import argparse,json,shutil
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=(ROOT/'work/output').resolve();archive=(ROOT/'work/source/patches/v0137').resolve();archive.relative_to((ROOT/'work/source').resolve())
 with ZipFile(out/'Eberouge_v0.1.38.zip') as z:
  assert z.testzip() is None
  for row in json.loads(z.read('patches/checksums.json')):assert digest(out/f'Eberouge (En) v0.1.38 (Disc {row["disc"]}).bin')==row['patched_sha256']
 src=out/'loading-build.json';dest=archive/'loading-build.json';assert not dest.exists() and json.loads(src.read_text())['version']=='0.1.37'
 fit=out/'fit-report.json';backup=ROOT/'work/source/fit-report-v0.1.37-retained.json';assert not backup.exists();report=json.loads(fit.read_text());assert report['version']=='0.1.37';report['version']='0.1.38'
 report['readability38']={'review':'docs/reviews/v0.1.38.json','source_wording_operands_checked':61887,'reflowed_scripts':626,'parser_cases':612,'subtitle_font':'Noto Sans SemiBold','movie_caption_pages':179,'full_weekday_labels':7,'status_full_names':True,'legacy_fit_counts':'Historical fields retained as prior evidence, not relabeled as fresh38 native coverage.'}
 print(json.dumps({'archive_metadata':[str(src),str(dest)],'preserve_fit_report':str(backup),'update_fit_version':'0.1.38'},indent=2),flush=True)
 if a.write:archive.mkdir(parents=True,exist_ok=True);src.replace(dest);shutil.copy2(fit,backup);fit.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
