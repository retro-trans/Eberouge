"""Bounded blank-spacing corrections for Euross's existing letter pages.

The native renderer has18 columns by13 rows, with fixed glyph metadata and VRAM
pitch. Retain that allocation. Skip only complete empty textout statements using
the original VM's absolute-jump opcode. All translated rows and voice/page calls
remain in place. The jumps preserve compiled CODE length/alignment; formatting
adds only padding/wrapping in the ordinary relocated string pool. Engine code,
the glyph grid and its reserved metadata/VRAM allocations remain unchanged.
"""
import hashlib
import struct

from formats import script_chunks

SOURCE_SHA256='825752962edd1fab4cd485e756aad157327b596c5bc05476b7f68ac68f0d5c5c'
SPACING=(
    (0x1F0,0x20E,(0x202,),'Remove the empty separator between the recipient and body on acceptance page1.'),
    (0xD5A,0xD96,(0xD6C,0xD8A),'Remove two empty separators before the signature on rejection page2; prevent native top-row scrolling.'),
)


def lines(source,program,literal,function,text):
    """Clear the signature ornament without changing English targets."""
    if program=='FER_KOKU' and literal.offset==0x76F:
        from textout_pairs import SOURCE_SHA256 as FER_SOURCE
        assert hashlib.sha256(source).hexdigest()==FER_SOURCE
        assert function=='textout' and text=='    Dear '
        return ['Dear ']  # native5 +12 runtime glyphs +comma =18 cells
    if program!='NK_YOU' or function!='textout':
        return None
    if literal.offset in (0x725,0xDAD):
        # Existing seven-space signature padding is retained, with three more
        # cells to clear the lower-left ornament observed in native captures.
        assert text.startswith('       ') and len(text)+3<=18
        return ['   '+text]
    return None  # Body/address lines retain all18 native cells.


def edits(source,program):
    if program=='FER_KOKU':
        from textout_pairs import SOURCE_SHA256 as FER_SOURCE
        assert hashlib.sha256(source).hexdigest()==FER_SOURCE
        base=next(script_chunks(source))[1]+6;result=[]
        for start in (0x7C9,0x9E0,0xE73):
            expected=(b'\x10\x01\0\0\x22\0'+struct.pack('<I',start+3-base)
                      +bytes.fromhex('2800290100000080000000002a00310f04000000'))
            assert source[start:start+30]==expected
            result.append(dict(offset=start,before=source[start:start+5],
                               after=b'\x11'+struct.pack('<I',start+30-base),target=start+30-base,
                               skipped_calls=(start+18,),reason='Skip one empty letter layout statement; retain every language/voice/page call.'))
        return result
    if program!='NK_YOU':
        return []
    if hashlib.sha256(source).hexdigest()!=SOURCE_SHA256:
        raise ValueError('unrecognized original NK_YOU; refuse letter layout changes')
    _,position,size=next(script_chunks(source));base=position+6
    result=[]
    for start,end,calls,reason in SPACING:
        assert end-start==30*len(calls)
        for index,call in enumerate(calls):
            block=start+30*index
            expected=(b'\x10\x01\0\0\x22\0'+struct.pack('<I',block+3-base)
                      +bytes.fromhex('2800290100000080000000002a00310f04000000'))
            assert source[block:block+30]==expected,'empty textout statement differs'
            assert call==block+18
        after=b'\x11'+struct.pack('<I',end-base)
        result.append(dict(offset=start,before=source[start:start+5],after=after,
                           target=end-base,skipped_calls=calls,reason=reason))
    return result


def apply(source,compiled,program):
    result=bytearray(compiled)
    for edit in edits(source,program):
        start=edit['offset']
        assert result[start:start+5]==edit['before'],'layout target already changed'
        result[start:start+5]=edit['after']
    assert len(result)==len(compiled)
    return bytes(result)
