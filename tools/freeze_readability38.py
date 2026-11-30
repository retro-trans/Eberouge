"""Point the final review/package notes at accepted candidate5 evidence."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 edits={'tools/review_readability38.py':{'readability38-patches-v3':'readability38-patches-v4','readability38-candidate-v4':'readability38-candidate-v5','readability38-menus-v7':'readability38-menus-v8','readability38-static-v3':'readability38-static-v4','readability38-cpu-v3':'readability38-cpu-v4','readability38-regression-v2':'readability38-regression-v3','readability38-frame-cpu-v1':'readability38-frame-cpu-v2','choice-v6':'choice-v7','status-v6':'status-v7','final4':'final5'},'docs/readability38.md':{'menus-v7':'menus-v8','candidate4':'candidate5'}}
 plans=[]
 for name,replacements in edits.items():
  path=ROOT/name;text=path.read_text(encoding='utf-8');counts=[]
  for old,new in replacements.items():
   assert old in text,(name,old);counts.append({'old':old,'new':new,'count':text.count(old)});text=text.replace(old,new)
  plans.append((path,text,counts))
 print(json.dumps({'files':[{'path':str(p),'replacements':c} for p,t,c in plans],'scope':'Only accepted artifact paths and lineage wording; no binary/data edits.'},indent=2))
 if a.write:
  for path,text,counts in plans:path.write_text(text,encoding='utf-8')
if __name__=='__main__':main()
