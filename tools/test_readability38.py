"""Execute native parser, bitmap uploads and complete native menu initialization."""
import argparse,json,struct,hashlib
from pathlib import Path
from test_font_engine34 import CPU,STACK,RETURN
from test_dialogue_queue36 import run
import test_dialogue_queue36 as parser_module
from readability_menus38 import DRAW,PAYLOAD,TEMPLATE
from readability_scripts38 import wrap
from fusion_font import glyph,advance
from vwf import STORE,_asm,dialogue_pair
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
GP=0x80069e68
def oracle(text,width):
 stride=width//2;out=bytearray(stride*16*(text.count('\n')+1));x=0;y=3
 for ch in text:
  if ch=='\n':x=0;y+=16;continue
  g=glyph(ch,10)
  for yy in range(10):
   for xx in range(8):
    if g.getpixel((xx,yy)):
     for dx,dy,v in [(0,0,15),(1,1,6)]:
      at=(y+yy+dy)*stride+(x+xx+dx)//2;out[at]|=v<<(4*((x+xx+dx)%2))
  x+=advance(ch,10)
 return bytes(out)
def geometry(exe,texts):
 c=CPU(exe)
 for site in [0x800289e4,0x80029020,0x80029064]:c.put(site,_asm('jr $ra\nnop',site));c.stubs[site]=lambda:0
 values=iter([132,84]);c.put(0x80050960,_asm('jr $ra\nnop',0x80050960));c.stubs[0x80050960]=lambda:next(values)
 def h(o,v):c.put(GP+o,struct.pack('<H',v))
 def w(o,v):c.put(GP+o,struct.pack('<I',v))
 # Caps are normally populated when the actual TIM is loaded.
 c.put(TEMPLATE+0x22,struct.pack('<H',24));c.put(TEMPLATE+0x7a,struct.pack('<H',24))
 w(0xdb8,TEMPLATE);w(0xdb4,0x80051ca8);h(0xdbc,2);h(0xdc0,2);h(0xdd8,len(texts));h(0xdc8,0);h(0xdcc,0);w(0xdd0,0x80110000)
 for i,t in enumerate(texts):c.put(0x80110000+i*4,struct.pack('<I',0x80111000+i*512));c.put(0x80111000+i*512,t.encode()+b'\0')
 c.put(0x80100000,bytes(128));c.run(0x8002790c,0x80100000)
 obj=struct.unpack('<4H',c.read(0x80100020,8));height=max(t.count('\n')+1 for t in texts)*16
 assert all(struct.unpack('<H',c.read(TEMPLATE+offset,2))[0]==obj[2] for offset in (0x20,0x4c,0x78))
 assert c.read(TEMPLATE+0xc,1)==bytes([obj[2]-16])
 assert obj[0:2]==(120,20) and obj[3]==48+min(len(texts),2)*height and 104<=obj[2]<=200
 assert [r[1] for r,p in c.uploads]==[400,448][:min(2,len(texts))]
 assert all(r[0]==768 and r[2]<=40 and r[1]+r[3]<=496 for r,p in c.uploads)
 return {'texts':texts,'object_xywh':obj,'uploads':[r for r,p in c.uploads],'cache_clears':c.clears}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();exe=(ROOT/'work/source/readability38-menus-v8/engine.exe').read_bytes();c=CPU(exe);assert c.read(STORE,PAYLOAD)==exe[-PAYLOAD:]
 cases=[]
 for code in range(32,127):
  for x,y,width in [(768,400,160),(320,0,96)]:
   text=chr(code);c.put(0x80110000,text.encode()+b'\0');c.uploads=[];c.syncs=0;c.put(STACK-0xf80,b'\xa5'*16);c.put(STACK,b'\x5a'*16);c.run(DRAW,x,y,0x80110000)
   assert c.uploads==[((x,y,width//4,16),oracle(text,width))] and c.syncs==1
   assert c.read(STACK-0xf80,16)==b'\xa5'*16 and c.read(STACK,16)==b'\x5a'*16
   cases.append({'ascii':code,'width':width})
 for text in ['Qualenac','Russiyong','WWWWWWWWWWWW','No club',' 2/29',"Sure\nI'll pass",'First line\nSecond line\nThird line']:
  width=160 if '\n' in text else 96;c.put(0x80110000,text.encode()+b'\0');c.uploads=[];c.run(DRAW,768 if width==160 else 320,400 if width==160 else 0,0x80110000)
  assert c.uploads[0][1]==oracle(text,width),(text,c.uploads[0][0],[(i,x,y) for i,(x,y) in enumerate(zip(c.uploads[0][1],oracle(text,width))) if x!=y][:8])
 parser=[]
 parser_cpu=CPU(exe)
 def reuse_parser(_):
  parser_cpu.uploads=[];parser_cpu.clears=[];parser_cpu.syncs=0
  parser_cpu.put(GP+0xc1c,bytes(0x48));parser_cpu.put(0x8008f51c,bytes(192))
  return parser_cpu
 parser_module.CPU=reuse_parser
 texts=[b'A',b'ABC',b'Wednesday: Martial Magic\n',b'\x1d\0Monday   : Martial Arts\n',wrap('before the elegance of the great Stainberg,').encode()+b'\n',b'A'+dialogue_pair('B')+b'C\n',dialogue_pair('A')+b'B'+dialogue_pair('C')+b'\n']
 texts+=[dialogue_pair('%') if code==37 else bytes([code]) for code in range(32,127)]
 for text in texts:
  for start in [0,1008,1023]:
   for speed in [0,2]:
    r=run(exe,text,start,speed);assert r['last']=={'pending':0,'writer':(start+len(text))%1024,'reader':(start+len(text))%1024,'state':3},(text,start,speed,r)
    assert all(0<=s['pending']<=len(text) for s in r['stages']);parser.append({'text_hex':text.hex(),'start':start,'speed':speed,'uploads':r['uploads']})
 pages=[]
 for text,consumed in [(b'W'*60,48),(b'A'*120,96)]:
  for start in [0,1008,1023]:
   r=run(exe,text,start);assert r['last']=={'pending':len(text)-consumed,'writer':(start+len(text))%1024,'reader':(start+consumed)%1024,'state':4},r
   pages.append({'text':text[:1].decode(),'length':len(text),'consumed':consumed,'start':start})
 layouts=[geometry(exe,rows) for rows in [['Sure',"I'll pass"],['Only one'],['A longer option\ncontinues here','Short'],['First\nSecond\nThird','Short'],['One','Two','Three','Four']]]
 report={'version':'0.1.38','engine_sha256':hashlib.sha256(exe).hexdigest(),'status':'PASS native code with GPU/BIOS leaves modeled','parser_cases':len(parser),'glyph_bitmap_cases':len(cases),'full_field_and_multiline_cases':7,'intentional_page_wait_cases':len(pages),'native_initializer_cases':len(layouts),'layouts':layouts,'parser':parser,'pages':pages,'limits':'CPU proof; native visual, DMA/scheduler and routes are separate.'}
 print(json.dumps({k:v for k,v in report.items() if k not in ['parser','layouts']},indent=2))
 if a.write:
  out=ROOT/'work/source/readability38-cpu-v4';assert not out.exists();out.mkdir(parents=True);(out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
