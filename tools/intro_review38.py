"""Contact sheets of native captions and their following cards, both buffers."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();rows=[]
 for group,ids in [(0,range(1,6)),(1,range(6,12)),(2,range(12,17))]:
  folder=ROOT/f'work/ui/captures/readability38-intro-g{group}-v3'
  check=json.loads((folder/'checks.json').read_text());assert check['caption_ids']==check['card_ids']==list(ids)
  for i in ids:
   rows.append((i,folder/f'{i:02d}-caption.png',folder/f'{i:02d}-card.png'))
 out=ROOT/'work/ui/readability38/native-intro-review';print(json.dumps({'captions':len(rows),'following_cards':len(rows),'framebuffers_each':2,'output':str(out)},indent=2))
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True)
 for start in range(0,16,4):
  sheet=Image.new('RGB',(1536,656),(20,23,32));d=ImageDraw.Draw(sheet)
  for j,(i,caption,card) in enumerate(rows[start:start+4]):
   tiles=[]
   for file in (caption,card):
    with Image.open(file) as im:
     tiles.extend([im.crop((64,160,256,232)),im.crop((64,400,256,472))] if im.size==(320,480) else [im.crop((0,0,192,72)),im.crop((0,72,192,144))])
   for n,tile in enumerate(tiles):
    x=n*384;y=j*164;d.text((x+4,y+3),f'{i:02d} '+['caption A','caption B','following card A','following card B'][n],fill='white');sheet.paste(tile.resize((384,144),Image.NEAREST),(x,y+20))
  sheet.save(out/f'captions-{start//4+1:02d}.png')
 (out/'manifest.json').write_text(json.dumps({'captions':16,'following_cards':16,'buffers_each':2,'scope':'Native image crops; source wording frozen.'},indent=2)+'\n')
if __name__=='__main__':main()
