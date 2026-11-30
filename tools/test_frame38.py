"""Check complete-frame sprite scaling, source descriptors and stack restoration."""
import argparse,json,struct,hashlib
from pathlib import Path
from test_font_engine34 import CPU,STACK
from readability_menus38 import FRAME,PAYLOAD,TEMPLATE
from vwf import _asm,STORE
ROOT=Path(__file__).resolve().parents[1];GP=0x80069e68
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();exe=(ROOT/'work/source/readability38-menus-v8/engine.exe').read_bytes();c=CPU(exe);seen=[]
 import unicorn.mips_const as M
 c.put(0x80029064,_asm('jr $ra\nnop',0x80029064))
 def sort():
  ptr=c.u.reg_read(M.UC_MIPS_REG_A0);seen.append((ptr,c.read(ptr,44),c.u.reg_read(M.UC_MIPS_REG_A1),c.u.reg_read(M.UC_MIPS_REG_A2)));return 0
 c.stubs[0x80029064]=sort;c.put(GP+0xdb8,struct.pack('<I',TEMPLATE));c.put(TEMPLATE+0x14,struct.pack('<I',0x80114000));c.put(0x8011400c,struct.pack('<I',0x80115000));c.put(0x80115004,struct.pack('<H',48));rows=[]
 for style in (2,5):
  c.put(GP+0xdbc,struct.pack('<H',style))
  for width in range(104,201,16):
   for height in (16,24,32,48):
    sprite=bytearray(range(44));struct.pack_into('<HH',sprite,8,width,height);struct.pack_into('<HH',sprite,28,4096,4096);c.put(0x80116000,sprite);c.put(STACK-0x60,b'\xa5'*16);c.put(STACK,b'\x5a'*16);seen.clear();c.run(FRAME,0x80116000,0x80117000,7)
    assert len(seen)==1 and seen[0][2:]==(0x80117000,7);actual=bytearray(seen[0][1]);expected=bytearray(sprite)
    if style==2:struct.pack_into('<H',expected,8,192);struct.pack_into('<H',expected,28,width*4096//192);assert seen[0][0]==STACK-0x40
    else:assert seen[0][0]==0x80116000
    assert actual==expected and c.read(0x80116000,44)==sprite
    assert c.read(STACK-0x60,16)==b'\xa5'*16 and c.read(STACK,16)==b'\x5a'*16
    assert struct.unpack_from('<H',actual,30)[0]==4096
    rows.append({'style':style,'width':width,'height':height,'source_width':struct.unpack_from('<H',actual,8)[0],'scale_x':struct.unpack_from('<H',actual,28)[0],'scale_y':4096})
 report={'version':'0.1.38','engine_sha256':hashlib.sha256(exe).hexdigest(),'status':'PASS','sprite_cases':len(rows),'wrapper_bytes':148,'stack_bytes':80,'unchanged_source_descriptors':True,'scope':'Complete native sprite passed to original sorter; proportional scale replaces texture clipping. Non-talk styles preserve exact source pointer/fields. GPU visual check separate.'};print(json.dumps(report,indent=2))
 if a.write:
  out=ROOT/'work/source/readability38-frame-cpu-v2';assert not out.exists();out.mkdir(parents=True);(out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
