"""Repair mixed ASCII glyph tail without clobbering the queue decrement register."""
import hashlib
from vwf import STORE,MIXED_ASCII,_asm
from plan_capture35 import configure
PAYLOAD=0x2400
SITE=MIXED_ASCII+0x74

def patch(base):
    expected=configure()['executable'];assert base==expected
    before=_asm('move $s1,$zero\nj 0x8001dca0\nmove $v0,$a2',SITE)
    after=_asm('sll $a1,$a1,4\nj 0x8001dcb8\naddiu $a1,$a1,0x140',SITE)
    offset=len(base)-PAYLOAD+SITE-STORE
    assert base[offset:offset+12]==before and len(before)==len(after)==12
    result=base[:offset]+after+base[offset+12:]
    return result,{'address':hex(SITE),'file_offset':offset,'before':before.hex(),'after':after.hex(),
        'baseline35_sha256':hashlib.sha256(base).hexdigest(),'executable_sha256':hashlib.sha256(result).hexdigest(),
        'cause':'ASCII tail set S1=0 to skip one second-byte decrement, but the original parser reuses S1 for all following queue bytes in that tick. Pending data never reaches zero, then wraps while rereading old ring-buffer contents.',
        'fix':'Preserve S1, build original glyph coordinates and jump directly to the original glyph-upload call, skipping only the double-byte reader/count update.',
        'hardware':'Three existing payload instructions replaced. Identical EXE length,12KiB reservation, stack,1024-byte queue and original VRAM allocations.'}
