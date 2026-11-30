"""Native MAIN item/location screens and a controlled registered status preview."""
import argparse,json,struct,sys,types
from pathlib import Path
from boot_smoke import reach
from debug import PC,PAD_RETURN,DIALOGUE_GP,VM_CALL_RETURN,VM_PREFETCH,VM_CONTEXT_PTR
from readability_runtime38 import configure,IMAGE
import readability_main38 as main
import readability_capture38
from letter_smoke import cstring
from vwf import STORE,BASE,LETTER_ORIGIN_CACHE
from font_engine34 import GLYPH
from tim import rgb
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
GP=DIALOGUE_GP
def short(r,off):return struct.unpack('<h',r.read(GP+off,2))[0]
def items_locations(r,polls,take,report,save):
 stages=[];report['extra_menus']=stages
 for target,label in [(0,'locations'),(1,'no-items')]:
  for _ in range(6):
   if short(r,0xc10)==target:break
   polls(16,0x4000)
  assert short(r,0xc10)==target
  reach(r,0x8002790c,0x20,polls=2400)
  count=short(r,0xdd8);ptr=struct.unpack('<I',r.read(GP+0xdd0,4))[0];assert 1<=count<=32
  labels=[cstring(r,p).decode('cp932') for p in struct.unpack('<'+'I'*count,r.read(ptr,count*4))]
  if label=='no-items':assert labels==['No items.'],labels
  else:assert 'Rest in Room' in labels and 'Headmaster' in labels,labels
  stages.append({'screen':label,'labels':labels,'native_type':short(r,0xdbc)});save()
  polls(64);take(label)
  reach(r,0x80025eb4,0x40,polls=2400);polls(32)
def daily(r,polls,take,report,save):
 record=int(report['weekly_fixture']['record'],16);before=r.read(record,8);assert before==struct.pack('<II',1,1)
 r.write(record,struct.pack('<II',1,0));report['daily_fixture']={'record':hex(record),'value':0,'basis':'Original MAIN daily/six-day branches use did==0 and did!=0. Source-bound preview before its loop executes; outer finally restores the original record.'};save()
 reach(r,0x80025eb4,0x20,polls=2400);polls(64);take('daily-menu')
 items_locations(r,polls,take,report,save);report['status']='PASS source-native daily location/item menus through original controller input.';save();return True
def status(r,polls,take,report,save):
 scope=readability_capture38.configure();exe=scope['executable'];scratch=STORE+readability_capture38.PAYLOAD
 reach(r,0x80025eb4,0x20,polls=2400);polls(64)
 reach(r,VM_PREFETCH,0x20,polls=2400)
 r.breakpoint(VM_PREFETCH)
 for _ in range(2000):
  regs=r.regs();context=regs[4];data=r.read(context,0x80);size=struct.unpack_from('<I',data,0x20)[0];code=struct.unpack_from('<I',data,0x28)[0];stack=struct.unpack_from('<I',data,0x7c)[0];prior=struct.unpack_from('<I',data,0x3c)[0]
  if size==report['guarded_main_loop']['code_size'] and stack==report['guarded_main_loop']['stack_offset']:break
  assert r.run()[PC]==VM_PREFETCH
 else:raise AssertionError('Balanced original MAIN statement boundary not reached')
 r.unbreak(VM_PREFETCH)
 # Original MAIN system-menu Stats branch begins at file0x113c / CODE0x1126.
 # Its unchanged preamble closes the normal UI and loads BGSTAT before
 # statscropen initializes its fields; simply invoking statscreen skips that.
 target=0x1126;prefix=bytes.fromhex('2903000000290100000080000000002a00310f04000000')
 actual=bytearray(r.read(code+target,len(prefix)));bound=struct.unpack_from('<I',actual,11)[0]
 symbol=BASE+exe.find(b'fadeout\0');registered=[struct.unpack_from('<I',exe,i+4)[0] for i in range(2048,len(exe)-8,4) if struct.unpack_from('<I',exe,i)[0]==symbol]
 assert registered==[0x80024960] and bound==registered[0]
 actual[11:15]=bytes(4);assert actual==prefix
 r.write(context+0x3c,struct.pack('<I',target))
 report['status_fixture']={'method':'After original inputicon confirmation and a verified balanced MAIN VM stack, preview the original system-menu Stats branch at CODE0x1126 before its operands. Its complete fade/close/loadbg/statscropen/statscreen sequence remains native. Controlled branch preview, not ordinary-route evidence. Temporary renderer name arguments only; no shared-name/save edits.','source_pc_before':hex(prior),'source_pc_target':hex(target),'stack_offset':stack,'names':[]};save()
 backup=r.read(scratch,32);assert not any(backup)
 try:
  for site,after,value in [(0x800296e8,0x800296f8,'Qualenac'),(0x8002972c,0x8002973c,'Russiyong')]:
   if not report['status_fixture']['names']:reach(r,site,0x20,polls=2400);now=r.regs()
   else:r.breakpoint(site);now=r.run();assert now[PC]==site;r.unbreak(site)
   original_pointer=now[2];original_name=cstring(r,original_pointer);old=original_name.decode('cp932');r.write(scratch,value.encode()+b'\0');r.setreg(2,scratch)
   r.breakpoint(after);assert r.run()[PC]==after;r.unbreak(after)
   r.write(scratch,backup);assert r.read(scratch,32)==backup
   assert cstring(r,original_pointer)==original_name
   report['status_fixture']['names'].append({'renderer_argument':value,'original_getter_value':old,'original_getter_pointer':hex(original_pointer),'shared_name_storage_untouched':True});save()
 finally:r.write(scratch,backup)
 polls(80);take('status-full-names');report['status_fixture']['private_argument_bytes_restored']=True;save();return True
def heading(r,polls,take,report,save):
 from week_runtime36_v2 import trace
 import week_runtime36_v2 as weekly
 weekly.queue_capture36=readability_capture38
 trace(r,polls,take,report,save)

def heading_visual(r,polls,take,report,save):
 from debug import MESSAGE
 reach(r,MESSAGE,0x20,polls=2400);regs=r.regs();assert 1<=regs[4]<=16
 pointers=struct.unpack('<'+'I'*regs[4],r.read(regs[5],regs[4]*4));texts=[cstring(r,p).decode('cp932') for p in pointers]
 assert any(t.startswith('Monday') for t in texts),texts
 report['heading_visual']={'text':texts,'scope':'Separate visual check; captures alter event wall time. Queue/progression proof is the independent capture-free weekly-v3 trace.'};save()
 polls(64);take('full-weekday-heading')
def run(mode):
 configure();main.plan_capture35=readability_capture38
 if '--script-image' not in sys.argv:sys.argv+=['--script-image',str(IMAGE)]
 if mode=='extras':main.main(on_entry=daily,build_version='0.1.38')
 elif mode=='weekly':main.main(on_confirm=heading,build_version='0.1.38')
 elif mode=='weekly-visual':main.main(on_confirm=heading_visual,build_version='0.1.38')
 elif mode=='status':main.main(on_entry=status,build_version='0.1.38')
 else:raise ValueError(mode)
if __name__=='__main__':run(sys.argv.pop(1))
