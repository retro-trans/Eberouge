"""Enlarge a native evidence viewport for visual inspection; no game asset edits."""
import argparse,json
from pathlib import Path
from PIL import Image
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--rectangle',default='0,8,320,232');p.add_argument('--scale',type=int,default=3);p.add_argument('--write',action='store_true');a=p.parse_args();rect=tuple(map(int,a.rectangle.split(',')));assert len(rect)==4 and a.scale in (2,3,4)
 print(json.dumps({'input':str(a.input),'output':str(a.output),'rectangle':rect,'scale':a.scale,'scope':'Nearest-neighbor evidence crop only.'},indent=2))
 if a.write:
  assert not a.output.exists();a.output.parent.mkdir(parents=True,exist_ok=True)
  with Image.open(a.input) as im:
   assert 0<=rect[0]<rect[2]<=im.width and 0<=rect[1]<rect[3]<=im.height
   tile=im.crop(rect);tile.resize((tile.width*a.scale,tile.height*a.scale),Image.NEAREST).save(a.output)
if __name__=='__main__':main()
