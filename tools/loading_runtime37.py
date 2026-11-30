"""Preview original loading assets through the native background loader."""
import argparse,json,os,struct,types
from pathlib import Path
from debug import Remote,PC,PAD_RETURN
from boot_smoke import reach
from queue_capture36 import configure
from loading_art37 import ROOT,DEST,sha
from tim import parse,to_image
from PIL import Image
import font_engine34 as engine
from vwf import STORE,LETTER_ORIGIN_CACHE,BASE
CALL=0x800131e0;DONE=0x8001b878
POINTERS={'DRANOI':0x8006a0f0,'HOLDEN1':0x8006a0e8,'HOLDEN2':0x8006a0e8,'HOLDEN3':0x8006a0e8,'RABISIT':0x8006a0e0}
def main():
 p=argparse.ArgumentParser();p.add_argument('--asset',choices=list(POINTERS),required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
 print(json.dumps({'asset':a.asset,'native_call':hex(CALL),'stop_after_original_draws':hex(DONE),'capture':'Native VRAM via StoreImage/DrawSync, same reserved capture area and executable as36; no capture-time frame advance.','temporary_edit':'Native background-name argument only; HOLDEN1/2 temporarily change original HOLDEN3 digit and restore.','output':str(a.output)},indent=2),flush=True)
 if not a.write:return
 assert not a.output.exists();a.output.mkdir(parents=True);cfg=configure();ns=dict(cfg['capture']);exe=cfg['executable'];events={}
 with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
  r.socket.settimeout(45);reach(r,CALL,0x800)
  assert r.read(CALL,24)==exe[CALL-BASE:CALL-BASE+24] and r.regs()[31]==0x8001b868
  events['natural_choice_pointer']=hex(r.regs()[4]);ptr=POINTERS[a.asset];backup=r.read(0x8006a0e8,8);assert backup==b'HOLDEN3\0'
  try:
   if a.asset in ('HOLDEN1','HOLDEN2'):r.write(0x8006a0ee,a.asset[-1].encode('ascii'))
   r.setreg(4,ptr);r.breakpoint(DONE);regs=r.run();assert regs[PC]==DONE;r.unbreak(DONE)
  finally:
   r.write(0x8006a0e8,backup);assert r.read(0x8006a0e8,8)==backup
  # Same immutable allocation/payload and capture stub as36. Freeze this brief
  # loading-screen interval rather than advancing16 input polls into the movie.
  def preflight(remote):
   actual=bytearray(remote.read(STORE,engine.PAYLOAD));expected=exe[-engine.PAYLOAD:]
   for off,size in [(LETTER_ORIGIN_CACHE-STORE,4),(engine.GLYPH-STORE,32)]:actual[off:off+size]=expected[off:off+size]
   assert actual==expected
   saved=remote.regs();scratch=remote.read(ns['SCRATCH'],ns['SCRATCH_SIZE']);assert not any(scratch)
   assert saved[PC]==DONE and remote.read(ns['SCRATCH'],len(scratch))==scratch
   return saved,scratch
  ns['preflight']=preflight;cap=types.FunctionType(ns['capture'].__code__,ns)
  pixels=cap(r,[0,0,320,480]);native=Image.new('RGB',(320,480));native.putdata([((v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31) for v in struct.unpack('<153600H',pixels)])
  native.save(a.output/'framebuffers.png')
  expected=(DEST/'selected-v2'/(a.asset+'.tim')).read_bytes()[20:]
  # Native opaque background draw can clear the source STP bit; compare RGB555.
  actual_rgb=[v&0x7fff for v in struct.unpack('<153600H',pixels)]
  expected_rgb=[v&0x7fff for v in struct.unpack('<71680H',expected)]
  expected_visible=[v for i,v in enumerate(expected_rgb) if i%320]
  matches=[]
  for y in range(257):
   frame=actual_rgb[y*320:(y+224)*320]
   if [v for i,v in enumerate(frame) if i%320]==expected_visible:
    assert all(frame[i*320]==0 for i in range(224));matches.append(y)
  events.update(version='0.1.37',asset=a.asset,method='Original background loader and two original draw calls, controlled argument; native StoreImage/DrawSync capture at frozen post-draw callback.',raw_exact_asset_rows=matches,framebuffer_sha256=sha(pixels),temporary_name_restored=True,scratch_restored=True,registers_restored=True,
   comparison='Every visible RGB555 pixel x1..319 exact in224 rows; original renderer clips x0 to black. Source STP bits validated separately in TIM conversion.',limits='Controlled loader preview; not an end-to-end disc-change route test. Private capture reservation and executable unchanged from36; capture validates full payload and empty scratch without advancing this brief screen interval.')
  assert matches,'Selected asset not found exactly in native framebuffers'
  y=matches[0];pic=native.crop((0,y,320,y+224));pic.save(a.output/'screen.png');pic.resize((960,672),Image.NEAREST).save(a.output/'preview.png')
 (a.output/'checks.json').write_text(json.dumps(events,indent=2)+'\n');print(json.dumps(events,indent=2),flush=True)
if __name__=='__main__':main()
