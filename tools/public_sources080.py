"""Prepare approved English rows for strip_jp; do not copy Japanese scripts."""
import argparse,json,sys
from pathlib import Path
from build import load_english
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();maps=load_english(ROOT/'work/translation/en');rows=[{'id':key,'en':value} for name in sorted(maps) for key,value in sorted(maps[name].items())];assert all(r['en'].isascii() for r in rows);target=ROOT/'work/source/release080-approved-english.working.json'
    print(json.dumps({'output':str(target),'rows':len(rows),'programs':len(maps),'sample':rows[:3],'source':'Current approved English-only maps, no source-Japanese fields.'},indent=2))
    if a.write:assert not target.exists();target.write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
