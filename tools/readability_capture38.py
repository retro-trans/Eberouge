"""FWF5 native capture guard using the unchanged12KiB reservation."""
import types
from pathlib import Path
import live_capture
from vwf import STORE,BASE,LETTER_ORIGIN_CACHE
from font_engine34 import GLYPH
from debug import PAD_RETURN,PC
ROOT=Path(__file__).resolve().parents[1]
PAYLOAD=0x2600;RESERVED=0x3000
ENGINE=ROOT/'work/source/readability38-menus-v5/engine.exe'
def configure():
 exe=ENGINE.read_bytes();ns=dict(vars(live_capture));scratch=STORE+PAYLOAD
 ns.update(FONT_SIZE=PAYLOAD,RESERVED=RESERVED,SCRATCH=scratch,SCRATCH_SIZE=RESERVED-PAYLOAD,RECT=scratch,STUB=scratch+0x20,STACK_TOP=scratch+0x300,PIXELS=scratch+0x300,PIXEL_BYTES=RESERVED-PAYLOAD-0x300)
 def preflight(r):
  actual=bytearray(r.read(STORE,PAYLOAD));expected=exe[-PAYLOAD:]
  for offset,size in [(LETTER_ORIGIN_CACHE-STORE,4),(GLYPH-STORE,32)]:actual[offset:offset+size]=expected[offset:offset+size]
  assert actual==expected,'FWF5 payload differs; no capture writes'
  for address,size in [(0x8002790c,8),(0x8002783c,4),(0x80027870,4),(0x800278b0,4),(0x80027788,8),(0x800277ac,8),(0x800277ec,8),(0x80027c00,4),(0x80027f58,4),(0x800296f0,4),(0x80029734,4)]:assert r.read(address,size)==exe[address-BASE:address-BASE+size]
  r.breakpoint(PAD_RETURN);regs=r.run();before=r.read(scratch,RESERVED-PAYLOAD);assert not any(before)
  for _ in range(16):regs=r.run();assert regs[PC]==PAD_RETURN
  assert r.read(scratch,len(before))==before
  print('FWF5 payload/hooks exact; private scratch empty and stable16 polls.',flush=True)
  return regs,before
 ns['preflight']=preflight;ns['capture']=types.FunctionType(ns['capture'].__code__,ns)
 return {'executable':exe,'capture':ns,'plan':{'abi':'FWF5','payload_bytes':PAYLOAD,'reservation_bytes':RESERVED}}
