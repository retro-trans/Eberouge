"""Sequential, isolated muted native checks against final candidate3."""
import argparse,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def cases():
 yield 'choice-v4','readability_runtime38.py',['menu','--program','CAS_WK','--label-id','CAS_WK:0042C','--choices','1,1','--confirm-id','1']
 yield 'status-v4','readability_screens38.py',['status']
 yield 'weekly-v3','readability_screens38.py',['weekly']
 yield 'stainberg-v3','readability_runtime38.py',['story','--program','EVSTN01','--id','EVSTN01:00324','--max-captures','2','--settle-polls','80']
 yield 'extras-v4','readability_screens38.py',['extras']
 for group in (0,1,2):yield f'intro-g{group}-v2','readability_runtime38.py',['intro','--group',str(group)]
 yield 'opening-v2','readability_runtime38.py',['movie','--candidate','work/source/movie-font38-v1/XOPA/XOPA.STR']
def extra_cases():
 yield 'choice-v5','readability_runtime38.py',['menu','--program','CAS_WK','--label-id','CAS_WK:0042C','--choices','1,1','--confirm-id','1']
 yield 'status-v5','readability_screens38.py',['status']
 for group in (0,1,2):yield f'intro-g{group}-v3','readability_runtime38.py',['intro','--group',str(group)]
 yield 'weekly-visual-v1','readability_screens38.py',['weekly-visual']
def final_cases():
 yield 'choice-v7','readability_final38.py',['menu','--program','CAS_WK','--label-id','CAS_WK:0042C','--choices','1,1','--confirm-id','1']
 yield 'status-v7','readability_final38.py',['status']
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');p.add_argument('--extra',action='store_true');p.add_argument('--final',action='store_true');p.add_argument('--after-batch',action='store_true');p.add_argument('--after-extra',action='store_true');a=p.parse_args();assert not(a.extra and a.final);cue='work/source/readability38-candidate-v%d/Eberouge (En) v0.1.38 (Disc 1).cue'%(5 if a.final else 3);rows=[]
 for name,helper,args in (final_cases() if a.final else extra_cases() if a.extra else cases()):
  cmd=[sys.executable,'tools/ui33_session.py','--cue',cue,'--session',f'work/source/readability38-{name}-session','--helper','tools/'+helper]
  if a.write:cmd+=['--write']
  cmd+=['--',*args,'--output',f'work/ui/captures/readability38-{name}','--write'];rows.append((name,cmd))
 print(json.dumps({'candidate':cue,'tests':[n for n,c in rows],'scope':'One owned emulator at a time; no user emulator access, volume0; all failed and successful runs retained.'},indent=2),flush=True)
 if not a.write:
  for name,cmd in rows:assert subprocess.run(cmd,cwd=ROOT,stdout=subprocess.DEVNULL).returncode==0,name
  return
 if a.after_batch:
  assert a.extra
  while not (ROOT/'work/source/readability38-native-batch.json').exists():time.sleep(5)
 if a.after_extra:
  assert a.final
  while not (ROOT/'work/source/readability38-native-extra.json').exists():time.sleep(5)
 results=[]
 for name,cmd in rows:
  print('START',name,flush=True);rc=subprocess.run(cmd,cwd=ROOT).returncode;results.append({'name':name,'exit':rc});print('END',name,rc,flush=True)
 report=ROOT/('work/source/readability38-native-final-v2.json' if a.final else 'work/source/readability38-native-extra.json' if a.extra else 'work/source/readability38-native-batch.json');assert not report.exists();report.write_text(json.dumps(results,indent=2)+'\n');assert all(r['exit']==0 for r in results),results
if __name__=='__main__':main()
