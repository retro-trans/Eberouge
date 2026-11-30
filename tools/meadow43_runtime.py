"""FWF6-guarded native story preview; original DEBUG selector, no save edits."""
import os,sys,types,struct
from pathlib import Path
import live_capture,story_smoke,letter_smoke
import meadow43 as m
from font_engine34 import GLYPH
from vwf import LETTER_ORIGIN_CACHE
from debug import PAD_RETURN,PC
from build_ui33 import get
from formats import members,unpack

def configure():
    exe=(m.OUT/'engine.exe').read_bytes();scratch=m.STORE+m.PAYLOAD;ns=dict(vars(live_capture))
    ns.update(FONT_SIZE=m.PAYLOAD,RESERVED=m.RESERVED,SCRATCH=scratch,SCRATCH_SIZE=m.RESERVED-m.PAYLOAD,RECT=scratch,STUB=scratch+0x20,STACK_TOP=scratch+0x300,PIXELS=scratch+0x300,PIXEL_BYTES=m.RESERVED-m.PAYLOAD-0x300)
    def verify(r):
        actual=bytearray(r.read(m.STORE,m.PAYLOAD));expected=exe[-m.PAYLOAD:]
        for address,size in [(LETTER_ORIGIN_CACHE,4),(GLYPH,32)]:at=address-m.STORE;actual[at:at+size]=expected[at:at+size]
        assert actual==expected,'FWF6 payload mismatch; no scratch writes'
        assert r.read(m.SCENE_CAPTION_CALL,4)==exe[m.SCENE_CAPTION_CALL-m.BASE:m.SCENE_CAPTION_CALL-m.BASE+4]
        before=r.read(scratch,m.RESERVED-m.PAYLOAD);assert not any(before)
        return r.regs(),before
    def preflight(r):
        r.breakpoint(PAD_RETURN);regs=r.run();_,before=verify(r)
        for _ in range(16):regs=r.run();assert regs[PC]==PAD_RETURN
        assert r.read(scratch,len(before))==before
        return regs,before
    # Full stability checks run at scene entry. Captures must stay frozen at
    # the observed page boundary, rather than advance16 more dialogue polls.
    ns['preflight']=verify;native_capture=types.FunctionType(ns['capture'].__code__,ns)
    def capture(r,rect):
        assert rect==[0,0,1024,512]
        # Capture both displayed buffers only; other VRAM is deliberately blank
        # in the legacy helper's1024x512 image container, not claimed observed.
        observed=native_capture(r,[0,0,320,480]);result=bytearray(1024*512*2)
        for row in range(480):result[row*2048:row*2048+640]=observed[row*640:(row+1)*640]
        return bytes(result)
    ns['capture']=capture
    return {'capture':ns,'preflight':preflight,'executable':exe}

def main():
    scope=configure();image=m.OUT/'Eberouge (En) v0.1.43 (Disc 1).bin';arc=get(image,'SCRIPT.ARC');scripts={Path(r.name).stem:unpack(arc[r.offset:r.offset+r.size]) for r in members(arc)}
    def relocate(source,program,english):return scripts[program],[]
    story_smoke.relocate=relocate;letter_smoke.relocate=relocate;story_smoke.VERSION=m.VERSION
    story_smoke.preflight=scope['preflight'];story_smoke.capture=scope['capture']['capture']
    letter_smoke.preflight=story_smoke.preflight;letter_smoke.capture=story_smoke.capture
    story_smoke.main()
if __name__=='__main__':main()
