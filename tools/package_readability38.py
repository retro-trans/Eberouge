"""Package hash-bound local readability patches, evidence and font notices."""
import argparse,json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];VERSION='0.1.38'
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 review_path=ROOT/'docs/reviews/v0.1.38.json';review=json.loads(review_path.read_text());v=review['validation'];assert v['all_eight_requests_verified'] and v['native_selected_runs_pass']
 prepared=ROOT/'work/source/readability38-patches-v4';images=ROOT/'work/source/readability38-candidate-v5';rows=json.loads((prepared/'manifest.json').read_text());assert [r['disc'] for r in rows]==[1,2]
 output=ROOT/'work/output/Eberouge_v0.1.38.zip';assert not output.exists()
 print(json.dumps({'output':str(output),'scope':'Two original-disc patches, CUEs, final38 review/evidence and complete Fusion/Noto font licenses. No publication.'},indent=2),flush=True)
 if not a.write:return
 for path,expected in review['evidence'].items():assert digest(ROOT/path)==expected,path
 assert v['image_checksums']==rows
 temp=output.with_suffix('.zip.part');assert not temp.exists()
 with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
  written=set()
  def add(path,name=None):
   path=Path(path);name=name or path.relative_to(ROOT).as_posix()
   if name not in written:z.write(path,name);written.add(name)
  for r in rows:
   image=images/f'Eberouge (En) v{VERSION} (Disc {r["disc"]}).bin';assert digest(image)==r['patched_sha256'];assert digest(ROOT/f'Eberouge (Japan) (Disc {r["disc"]}).bin')==r['original_sha256']
   patch=prepared/r['patch'];assert digest(patch)==r['patch_sha256'] and r['reconstruction']=='Every reconstructed byte matches.'
   add(patch,'patches/'+patch.name);add(image.with_suffix('.cue'),'patches/'+image.with_suffix('.cue').name)
  z.writestr('patches/checksums.json',json.dumps(rows,indent=2)+'\n');add(review_path)
  for path in review['evidence']:add(ROOT/path)
  for name in ['README.md','CHANGELOG.md','docs/readability38.md','docs/debug_tools.md','docs/fusion_font.md','docs/movie_subtitles.md','docs/ui33.md','docs/queue36.md','docs/plan35.md','docs/loading37.md','docs/reviews/v0.1.37.json','docs/reviews/v0.1.34.json','docs/reviews/v0.1.33.json','work/translation/en/ui/readability38.en.json','work/ui/readability38/layout.json']:add(ROOT/name)
  for path in (ROOT/'tools').glob('*38*.py'):add(path)
  for path in (ROOT/'tools/fonts/noto-sans').rglob('*'):
   if path.is_file():add(path)
  fonts=ROOT/'tools/fonts/fusion-pixel'
  for size in ('8','10','12'):
   for path in (fonts/size).rglob('*'):
    if path.is_file():add(path)
  for name in ('LICENSE-OFL','upstream.json'):add(fonts/name)
  for path in (ROOT/'work/translation/en/movies/provisional-v2').glob('*.en.json'):add(path,'translation/en/movies/'+path.name)
  for path in (ROOT/'work/translation/en/character-intros/final-v1').glob('*.en.json'):add(path,'translation/en/character-intros/'+path.name)
  for path in (ROOT/'work/ui/readability38/selected-v2').glob('*'):add(path)
  z.writestr('README.txt','Eberouge English local test build0.1.38\n\nApply each patch to its matching original Japanese BIN and boot the supplied CUE beside it. Cold boot: old emulator states contain old code and cached archive offsets.\n\nNoto Sans SemiBold subtitles; full, clearer weekdays; proportional wrapping, compact choices and complete status names; translated inventory/club states and slash dates.\n\nFusion Pixel and Noto Sans are OFL1.1 fonts; original sources, licenses and provenance are included.\n\nSee docs/readability38.md and docs/reviews/v0.1.38.json for checks and existing audio, full-route, save and physical-hardware qualifications. Local testing only; no published release.\n')
 with ZipFile(temp) as z:assert z.testzip() is None
 temp.replace(output);print('Verified',output,output.stat().st_size,'bytes',flush=True)
if __name__=='__main__':main()
