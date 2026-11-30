"""Re-execute questionnaire/date/non-Latin converter proofs on the final EXE."""
import argparse,hashlib,io,json,sys
from contextlib import redirect_stdout
from pathlib import Path
import test_font_engine34 as regression
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();exe=(ROOT/'work/source/readability38-menus-v8/engine.exe').read_bytes();CPU=regression.CPU
 regression.CPU=lambda other=None:CPU(exe if other is None else other)
 regression.PLAN={**regression.PLAN,'executable_sha256':hashlib.sha256(exe).hexdigest()}
 saved=sys.argv;sys.argv=[saved[0]];text=io.StringIO()
 try:
  with redirect_stdout(text):regression.main()
 finally:sys.argv=saved
 report=json.loads(text.getvalue());report['version']='0.1.38';report['exercised_test_source_sha256']=hashlib.sha256(Path(regression.__file__).read_bytes()).hexdigest();report['scope']='Existing176 questionnaire fields,190 Latin converter cases,45 numeric dates,three non-Latin fallbacks and five control/overflow fallbacks re-executed on final38 EXE. GPU/BIOS leaves modeled.'
 print(json.dumps(report,indent=2),flush=True)
 if a.write:
  out=ROOT/'work/source/readability38-regression-v3';assert not out.exists();out.mkdir(parents=True);(out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
