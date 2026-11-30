"""Make compact contact sheets from actual encoded subtitle readback."""
import argparse,json,re
from pathlib import Path
from PIL import Image,ImageDraw
import fusion_font
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true')
    p.add_argument('--role',choices=['cue midpoint','highest internal compression','first/last cue boundary'],default='cue midpoint')
    p.add_argument('--output',type=Path);a=p.parse_args()
    folder=ROOT/'work/source/movie-font-v0134/visual-v1';rows=json.loads((folder/'manifest.json').read_text())
    selected=[]
    for row in rows:
        paths={int(re.search(r'\[(\d+)\]\.png$',f.name)[1]):f for f in (folder/row['clip']/'decoded').glob('*.png')}
        for sample in row['samples']:
            if sample['role']==a.role:selected.append(dict(sample,clip=row['clip'],path=str(paths[sample['index']].relative_to(ROOT))))
    assert len(rows)==11 and len(selected)=={'cue midpoint':179,'highest internal compression':66,'first/last cue boundary':88}[a.role]
    dest=(a.output or ROOT/'work/ui/font34-movie-review').resolve()
    print(json.dumps({'clips':len(rows),'samples':len(selected),'role':a.role,'sheets':(len(selected)+14)//15,'output':str(dest)},indent=2))
    if not a.write:return
    assert not dest.exists();dest.mkdir(parents=True)
    sheets=[]
    for start in range(0,len(selected),15):
        image=Image.new('RGB',(960,420),(20,23,32));draw=ImageDraw.Draw(image)
        for j,r in enumerate(selected[start:start+15]):
            x=(j%3)*320;y=(j//3)*84
            draw.text((x+3,y+3),r['clip']+' '+r['label'],font=fusion_font.native(10),fill='white')
            with Image.open(ROOT/r['path']) as frame:image.paste(frame.crop((0,160,320,224)),(x,y+20))
        path=dest/f'cues-{start//15+1:02d}.png';image.save(path);sheets.append(str(path.relative_to(ROOT)))
    (dest/'manifest.json').write_text(json.dumps({'samples':selected,'sheets':sheets},indent=2)+'\n')

if __name__=='__main__':main()
