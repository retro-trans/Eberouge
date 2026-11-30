"""FWF4 native capture scope, with exact mutable font scratch ownership."""
import struct,types
import live_capture
import font_engine34 as engine
from debug import PAD_RETURN,PC
from vwf import STORE,BASE,LETTER_ORIGIN_CACHE

def configure():
    base=engine.name_layer.name_exe((engine.ROOT/'work/source/d1/SLPS_008.44').read_bytes())[0]
    exe,plan=engine.patched_exe(base)
    ns=dict(vars(live_capture));scratch=STORE+engine.PAYLOAD
    ns.update(FONT_SIZE=engine.PAYLOAD,RESERVED=engine.RESERVED,SCRATCH=scratch,SCRATCH_SIZE=engine.RESERVED-engine.PAYLOAD,
              RECT=scratch,STUB=scratch+0x20,STACK_TOP=scratch+0x300,PIXELS=scratch+0x300,
              PIXEL_BYTES=engine.RESERVED-engine.PAYLOAD-0x300)
    def preflight(remote):
        actual=bytearray(remote.read(STORE,engine.PAYLOAD));expected=exe[-engine.PAYLOAD:]
        origin=LETTER_ORIGIN_CACHE-STORE
        assert struct.unpack_from('<I',actual,origin)[0] in (7,13,14)
        actual[origin:origin+4]=expected[origin:origin+4]
        glyph=engine.GLYPH-STORE;actual[glyph:glyph+32]=expected[glyph:glyph+32]
        assert actual==expected,'FWF4 payload differs; no capture writes'
        source=(engine.ROOT/'work/source/d1/SLPS_008.44').read_bytes()
        _,names=engine.name_layer.name_exe(source)
        for row in names['patches']+plan['patches']:
            address=int(row['address'],16);size=row.get('bytes',len(bytes.fromhex(row.get('after',''))))
            if not size:size=4
            assert remote.read(address,size)==exe[address-BASE:address-BASE+size],hex(address)
        remote.breakpoint(PAD_RETURN);regs=remote.run();before=remote.read(scratch,engine.RESERVED-engine.PAYLOAD)
        assert not any(before),'Private debug scratch not empty'
        for _ in range(16):assert remote.run()[PC]==PAD_RETURN
        assert remote.read(scratch,len(before))==before
        print('FWF4 font/name hooks match; debug scratch empty and stable.',flush=True)
        return regs,before
    ns['preflight']=preflight;ns['capture']=types.FunctionType(live_capture.capture.__code__,ns)
    return {'executable':exe,'plan':plan,'capture':ns}
