"""Inventory and review the native weekday/status/date graphics."""
import argparse,json
from pathlib import Path
from formats import members,unpack
from tim import parse,to_image,rgb
from PIL import Image,ImageDraw,ImageFont
import fusion_font,struct
ROOT=Path(__file__).resolve().parents[1]
NAMES=['TAROTMO._TI','TAROTTU._TI','TAROTWE._TI','TAROTTH._TI','TAROTFR._TI','TAROTSA._TI','CAL01._TI','B_PERSON._TI','I_STATF._TI','B_BIRTH._TI']
DAYS={'TAROTMO._TI':'Monday','TAROTTU._TI':'Tuesday','TAROTWE._TI':'Wednesday','TAROTTH._TI':'Thursday','TAROTFR._TI':'Friday','TAROTSA._TI':'Saturday'}
def weekday(raw,name):
 t=parse(raw,0);assert (t['w'],t['h'],t['bpp'])==(56,80,8);palette=t['clut'][0];source=to_image(t);pixels=bytearray(t['data'])
 def near(color):return min((i for i,v in enumerate(palette) if v),key=lambda i:sum((a-b)**2 for a,b in zip(rgb(palette[i]),color)))
 dark=near(tuple(v//3 for v in source.getpixel((8,68))));white=near((255,255,255));black=near((0,0,0))
 # Native cards overlap by16px. Keep the full word in source x16..54.
 mask=Image.new('L',(56,80));outline=Image.new('L',(56,80));pos=(35,71)
 ImageDraw.Draw(outline).text(pos,DAYS[name],font=fusion_font.native(8),fill=255,anchor='mm',stroke_width=1,stroke_fill=255)
 ImageDraw.Draw(mask).text(pos,DAYS[name],font=fusion_font.native(8),fill=255,anchor='mm')
 assert outline.getbbox()[0]>=14 and outline.getbbox()[2]<=56
 for y in range(64,77):
  for x in range(4,55):pixels[y*56+x]=white if mask.getpixel((x,y)) else black if outline.getpixel((x,y)) else dark
 return raw[:t['data_off']]+pixels+raw[t['end']:]
def introduction(raw,text):
 t=parse(raw,0);assert (t['w'],t['h'],t['bpp'])==(168,224,8)
 f=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),12);lines=[]
 for word in text.split(' '):
  trial=lines[-1]+' '+word if lines else word
  if lines and f.getlength(trial)<=152:lines[-1]=trial
  else:lines.append(word)
 assert ' '.join(lines)==text and len(lines)<=4
 top=224-(15*len(lines)+10);pixels=bytearray(168*224);pixels[top*168:]=bytes([1])*((224-top)*168);pixels[top*168:(top+1)*168]=bytes([18])*168
 mask=Image.new('L',(168,224));d=ImageDraw.Draw(mask)
 for n,line in enumerate(lines):d.text((84,top+4+n*15),line,font=f,fill=255,anchor='mt')
 for y in range(top+1,224):
  for x in range(168):
   v=mask.getpixel((x,y))
   if v:pixels[y*168+x]=2+(v*15+127)//255
 return raw[:t['data_off']]+pixels+raw[t['end']:],lines
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=ROOT/'work/ui/readability38/source';b=(ROOT/'work/source/d1/PICWI.ARC').read_bytes()
 print(json.dumps({'output':str(out),'members':NAMES},indent=2))
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True)
 for n in NAMES:
  m=next(m for m in members(b) if m.name==n);t=parse(unpack(b[m.offset:m.offset+m.size]),0);im=to_image(t);im.resize((im.width*4,im.height*4),Image.NEAREST).save(out/(n+'.png'))
if __name__=='__main__':main()
