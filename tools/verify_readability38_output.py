"""Final delivery check: package, images, evidence, font notices and retention."""
import argparse,json,hashlib,re
from pathlib import Path
from zipfile import ZipFile
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=ROOT/'work/output';report_path=ROOT/'work/source/readability38-delivery-check.json'
 print(json.dumps({'output':str(out),'report':str(report_path),'scope':'Verify current image/package/evidence hashes, exact CUEs, fonts, only latest full outputs and retained29–38 patches; write a receipt only.'},indent=2),flush=True)
 if not a.write:return
 review=json.loads((ROOT/'docs/reviews/v0.1.38.json').read_text());image_rows=[]
 with ZipFile(out/'Eberouge_v0.1.38.zip') as z:
  assert z.testzip() is None and json.loads(z.read('docs/reviews/v0.1.38.json'))==review
  for row in json.loads(z.read('patches/checksums.json')):
   image=out/f'Eberouge (En) v0.1.38 (Disc {row["disc"]}).bin';assert digest(image)==row['patched_sha256'];cue=image.with_suffix('.cue');assert cue.read_bytes()==z.read('patches/'+cue.name) and cue.read_text().split('"')[1]==image.name;image_rows.append({'disc':row['disc'],'sha256':row['patched_sha256']})
  for name,h in review['evidence'].items():assert digest(ROOT/name)==h and hashlib.sha256(z.read(name)).hexdigest()==h,name
  for name in ['tools/fonts/noto-sans/NotoSans-SemiBold.ttf','tools/fonts/noto-sans/OFL.txt','tools/fonts/noto-sans/upstream.json','tools/fonts/fusion-pixel/LICENSE-OFL','tools/fonts/fusion-pixel/upstream.json','work/translation/en/ui/readability38.en.json','work/ui/readability38/layout.json']:assert name in z.namelist()
 assert sorted(p.name for p in out.rglob('*.bin'))==[f'Eberouge (En) v0.1.38 (Disc {d}).bin' for d in (1,2)]
 assert len(list(out.rglob('*.cue')))==2 and [p.name for p in out.glob('*.zip')]==['Eberouge_v0.1.38.zip'] and not list(out.glob('*.part'))
 bundles=list(out.glob('Eberouge_v*.zip'))+list((ROOT/'work/source/patches').rglob('Eberouge_v*.zip'));versions=sorted([re.fullmatch(r'Eberouge_v(0\.\d+\.\d+)\.zip',p.name)[1] for p in bundles],key=lambda s:tuple(map(int,s.split('.'))));assert versions==[f'0.1.{n}' for n in range(29,39)]
 assert json.loads((out/'fit-report.json').read_text())['version']=='0.1.38'
 assert (out/'readability-build.json').read_bytes()==(ROOT/'work/source/readability38-candidate-v5/readability-build.json').read_bytes()
 settings=ROOT/'work/emulator/duckstation/settings.ini';assert digest(settings)=='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440' and settings.stat().st_size==813
 report={'version':'0.1.38','status':'PASS final local delivery','images':image_rows,'evidence_files':len(review['evidence']),'package_bytes':(out/'Eberouge_v0.1.38.zip').stat().st_size,'patch_versions':versions,'only_latest_full_output':True,'font_notices_present':True,'settings_byte_exact_and_muted':True,'release_created':False}
 assert not report_path.exists();report_path.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':main()
