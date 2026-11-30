"""Register Eberouge's two verified PS1 IDs in the central library checkout."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CHECKOUT=ROOT/'work/source/retro-trans-tools-release080'
sys.path.insert(0,str(CHECKOUT))
from retro_trans.game_library import validate
ENTRY={'game_id':'eberouge','name':'Eberouge','repo':'retro-trans/Eberouge','package_ids':[{'platform':'PS1','kind':'disc-id','id':'SLPS-00844'},{'platform':'PS1','kind':'disc-id','id':'SLPS-00845'}]}
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();path=CHECKOUT/'retro_trans/resources/game-library.json';data=json.loads(path.read_text(encoding='utf8'));assert not any(g['game_id']=='eberouge' or g['repo']=='retro-trans/Eberouge' for g in data['games']);before=list(data['games']);data['games']=[*before,ENTRY];validate(data);assert [g for g in data['games'] if g['game_id']!='eberouge']==before
    print(json.dumps({'path':str(path),'new_entry':ENTRY,'other_games_unchanged':len(before)},indent=2))
    if a.write:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
