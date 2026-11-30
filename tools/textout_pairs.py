"""Pack selected English letter bodies into two narrow letters per native cell.

The original18x13 metadata grid and288x208 font atlas stay unchanged. Each pair
uses the game's existing8-pixel glyph upload twice inside one16-pixel cell.
Other characters use the original wide upload. No voice/page statement changes.
"""
import hashlib
import textwrap

SOURCE_SHA256 = 'ceb466e200a89293a5f60b32455b0afb6c4e7339ccbb9f8f44dd4d2f666cc3c5'
BODY_OFFSETS = frozenset((0x7E7,0x825,0x859,0x88B,0x8C9,0x905,
                        0xA3A,0xA6E,0xAA8,0xADE,0xB1C,0xB4C,0xB84,0xBC0,
                        0xCCC,0xD04,0xD3C,0xDC1,0xDF9,0xE35))
PAGES = ((3,(0x7E7,0x825,0x859,0x88B,0x8C9,0x905)),
         (2,(0xA3A,0xA6E,0xAA8,0xADE,0xB1C,0xB4C,0xB84,0xBC0)),
         (2,(0xCCC,0xD04,0xD3C,0xDC1,0xDF9,0xE35)))
UPLOAD_CALL = 0x8002C768
WIDE_UPLOAD = 0x8001BE8C
NARROW_UPLOAD = 0x8001C0F8
METADATA = 0x80090AC4


def layout(english):
    """Wrap full approved fields around observed edge ornaments, within13 rows."""
    result={}
    for page,(row,offsets) in enumerate(PAGES,1):
        for offset in offsets:
            if offset==0xDC1:row+=1  # original dynamic-name textout, at most17 cells
            text=english[f'FER_KOKU:{offset:05X}'];remaining=text;lines=[]
            assert text==text.strip() and all(32<=ord(c)<127 for c in text)
            while remaining:
                capacity=20 if row<3 or row>=10 else 30
                wrapped=textwrap.wrap(remaining,width=capacity,break_long_words=False,break_on_hyphens=False)
                line=wrapped[0]
                assert len(line)<=capacity and row<13,(page,hex(offset),row,line)
                lines.append(line);remaining=remaining[len(line):].lstrip(' ');row+=1
            assert ' '.join(lines)==text
            result[offset]=lines
        assert row+(1 if page==3 else 0)<=13,(page,row)
    return result


def encode(source, program, literal, function, text, english=None):
    if program != 'FER_KOKU' or literal.offset not in BODY_OFFSETS:
        return None
    assert hashlib.sha256(source).hexdigest() == SOURCE_SHA256
    assert function == 'textout'
    assert source[literal.fixup+4:literal.fixup+6] == b'\x28\x00'
    assert text and text == text.strip() and all(32 <= ord(c) < 127 for c in text)
    if '\\' in text or '~' in text:
        raise ValueError('native narrow font aliases backslash/tilde differently; explicit glyph review required')
    lines = layout(english)[literal.offset]
    # A final space pads the unused half-cell, never a word or punctuation mark.
    encoded = b'\n'.join((line + ' '*(len(line)%2)).encode('ascii') for line in lines)
    return encoded, lines


def renderer(address, assemble):
    """Return an ABI-preserving shim for the original TextOut glyph-upload call."""
    code = assemble(f'''
        srl $t0, $a2, 8
        addiu $t0, $t0, -32
        sltiu $t1, $t0, 95
        beqz $t1, native
        nop
        andi $t1, $a2, 0xff
        addiu $t1, $t1, -32
        sltiu $t2, $t1, 95
        beqz $t2, native
        nop
        addiu $sp, $sp, -0x28
        sw $ra, 0x24($sp)
        sw $s0, 0x18($sp)
        sw $a1, 0x14($sp)
        sw $s2, 0x10($sp)
        move $s0, $a0
        move $s2, $a2
        sll $t2, $a1, 2
        srl $t3, $a1, 1
        addu $t2, $t2, $t3
        addiu $t3, $a0, -944
        addu $t2, $t2, $t3
        lui $t3, 0x8009
        ori $t3, $t3, 0x0ac7
        addu $t2, $t2, $t3
        xori $t3, $a0, 944
        sltiu $t3, $t3, 1
        sll $t3, $t3, 7
        ori $t3, $t3, 16
        sb $t3, 0($t2)
        srl $a0, $s2, 8
        bgezal $zero, map_ascii
        lw $a1, 0x14($sp)
        move $a2, $v0
        jal {NARROW_UPLOAD:#x}
        move $a0, $s0
        andi $a0, $s2, 0xff
        bgezal $zero, map_ascii
        lw $a1, 0x14($sp)
        move $a2, $v0
        jal {NARROW_UPLOAD:#x}
        addiu $a0, $s0, 2
        lw $s2, 0x10($sp)
        lw $ra, 0x24($sp)
        lw $s0, 0x18($sp)
        jr $ra
        addiu $sp, $sp, 0x28
    native:
        j {WIDE_UPLOAD:#x}
        nop
    map_ascii:
        addiu $a0, $a0, -32
        srl $t0, $a0, 5
        sll $t0, $t0, 2
        lui $t1, 0x8005
        addiu $t1, $t1, 0x21f4
        addu $t0, $t0, $t1
        lw $t0, 0($t0)
        andi $a0, $a0, 31
        sll $a0, $a0, 1
        addu $t0, $t0, $a0
        lbu $v0, 0($t0)
        lbu $t0, 1($t0)
        sll $v0, $v0, 8
        jr $ra
        or $v0, $v0, $t0
    ''', address)
    assert len(code) <= 0x100, len(code)
    return code
