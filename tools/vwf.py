"""Build and measure the Eberouge dialogue renderer's proportional advances."""

import hashlib
import struct
from textout_pairs import renderer as pair_renderer, UPLOAD_CALL, WIDE_UPLOAD

BASE = 0x8000F800  # subtract from a load address to obtain its PS-X EXE offset
ORIGINAL_SHA256 = 'db274371c852e3bf'  # complete digest checked against the inventory by build.py
BOOT = 0x8006B000
HEAP_ORIGINAL = 0x801E9ABC
RESERVED = 0x1000
FONT_SIZE = 0x900
STORE = HEAP_ORIGINAL
MIXED_ASCII = STORE + 0x70
DRAW = STORE + 0x100
ADVANCE_TABLE = STORE + 0x140
SCROLL_STORE = STORE + 0x340
SCROLL_DRAW = STORE + 0x38C
SCROLL_ADVANCE = STORE + 0x3CC
FONT_ABI_MARKER = STORE + 0x3FC
LETTER_ORIGIN_SET = STORE + 0x400
LETTER_ORIGIN_DRAW = STORE + 0x600
LETTER_ORIGIN_CACHE = STORE + 0x4F8
PAIR_UPLOAD = STORE + 0x500
SCENE_CAPTION_CALL = 0x80023F6C
SCENE_CAPTION_NARROW = 0x8001C384
DIALOGUE_PAGE_BRANCH = 0x8001DBBC
DIALOGUE_PAGE_WAIT = bytes.fromhex('06000010')
MESSAGE_COPY_BOUND = 0x80024D9C
MESSAGE_COPY_CALL = 0x80024DA4


def dialogue_pair(character):
    """Encode Latin with the native two-byte dialogue glyph set."""
    if character == ' ':
        return b'\x81\x40'
    substitutions = {'"': '\u201d', "'": '\u2019', '-': '\u2212', '~': '\u301c'}
    if '!' <= character <= '~':
        return substitutions.get(character, chr(ord(character) + 0xFEE0)).encode('cp932')
    return character.encode('cp932')


def _width(character):
    if character in " !'.,:;`|iIl":
        return 6
    if character in '()[]{}jftsr':
        return 8
    if character in 'MWmw@%&':
        return 13
    return 10


WIDTHS = {int.from_bytes(dialogue_pair(chr(value)), 'big'): _width(chr(value))
          for value in range(32, 127)}


def width(text):
    return sum(WIDTHS.get(int.from_bytes(dialogue_pair(ch), 'big'), 16) for ch in text)


def _asm(source, address):
    from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32, KS_MODE_LITTLE_ENDIAN

    assembler = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 | KS_MODE_LITTLE_ENDIAN)
    return bytes(assembler.asm('.set noreorder\n' + source, addr=address)[0])


def patched_exe(data):
    """Load the proportional glyph hooks and use narrow ASCII for scene captions."""
    if not hashlib.sha256(data).hexdigest().startswith(ORIGINAL_SHA256):
        raise ValueError('unexpected Eberouge executable')
    result = bytearray(data)
    original_entry, = struct.unpack_from('<I', data, 0x10)
    if len(data) + BASE != BOOT or original_entry != 0x8003EAD8:
        raise ValueError('unexpected executable load range')
    image = bytearray(4096)
    boot_size = len(image) - FONT_SIZE
    boot = _asm(f'''
        lui $t0, {(BOOT + boot_size) >> 16:#x}
        ori $t0, $t0, {(BOOT + boot_size) & 0xffff:#x}
        lui $t1, 0x801e
        ori $t1, $t1, 0x9abc
        addiu $t2, $t0, {len(image) - boot_size}
    copy:
        lw $t3, 0($t0)
        addiu $t0, $t0, 4
        sw $t3, 0($t1)
        bne $t0, $t2, copy
        addiu $t1, $t1, 4
        j {original_entry:#x}
        nop
    ''', BOOT)
    image[:len(boot)] = boot

    # Each renderer stores RGB in the low three bytes of a glyph slot.
    # Use the spare byte for Latin advance metadata.
    def glyph_store(address, register, queue_offset, resume):
        mixed = ''
        if register == '$s0':
            mixed = f'''
                addiu $t2, $s0, -0x20
                sltiu $t3, $t2, 95
                beqz $t3, native_pair
                nop
                j {MIXED_ASCII:#x}
                nop
            native_pair:
            '''
        return _asm(mixed + f'''
        lui $at, 0x8009
        addu $t2, $at, $a2
        lbu $t3, {queue_offset}($t2)
        addiu $t2, {register}, -0x81
        sll $v1, $v1, 8
        sltiu $t4, $t2, 2
        beqz $t4, write
        srl $v1, $v1, 8
        sll $t2, $t2, 8
        addu $t2, $t2, $t3
        lui $t3, {ADVANCE_TABLE >> 16:#x}
        ori $t3, $t3, {ADVANCE_TABLE & 0xffff:#x}
        addu $t2, $t2, $t3
        lbu $t3, 0($t2)
        nop
        sll $t3, $t3, 24
        or $v1, $v1, $t3
    write:
        j {resume:#x}
        sw $v1, 0($v0)
    ''', address)

    store = glyph_store(STORE, '$s0', '-0xee4', 0x8001DC78)
    scroll_store = glyph_store(SCROLL_STORE, '$s1', '0x6c4', 0x8002C72C)
    ascii_glyph = _asm(f'''
        # Use the game's mixed-text font map for printable single-byte data.
        lui $t5, 0x8005
        ori $t5, $t5, 0x21f4
        srl $t3, $t2, 5
        sll $t3, $t3, 2
        addu $t3, $t3, $t5
        lw $t3, 0($t3)
        andi $t2, $t2, 0x1f
        sll $t2, $t2, 1
        addu $t3, $t3, $t2
        lbu $t2, 0($t3)
        lbu $t4, 1($t3)
        addiu $t3, $t2, -0x81
        sll $s0, $t2, 8
        sll $v1, $v1, 8
        sltiu $t2, $t3, 2
        beqz $t2, save_metadata
        srl $v1, $v1, 8
        sll $t3, $t3, 8
        lui $t5, {ADVANCE_TABLE >> 16:#x}
        ori $t5, $t5, {ADVANCE_TABLE & 0xffff:#x}
        addu $t3, $t3, $t4
        addu $t3, $t3, $t5
        lbu $t3, 0($t3)
        nop
        sll $t3, $t3, 24
        or $v1, $v1, $t3
    save_metadata:
        sw $v1, 0($v0)
        or $s0, $s0, $t4
        addiu $a0, $a0, 0x280
        move $s1, $zero
        j 0x8001dca0
        move $v0, $a2
    ''', MIXED_ASCII)
    # The high byte is initially zero for unfilled cells and defaults to 16.
    draw = _asm('''
        srl $t4, $a3, 24
        bnez $t4, advance
        nop
        addiu $t4, $zero, 16
    advance:
        addu $s2, $s2, $t4
        srl $a3, $a3, 9
        j 0x8001d4c0
        andi $a3, $a3, 0x7f80
    ''', DRAW)
    if (len(store) > MIXED_ASCII - STORE or len(ascii_glyph) > DRAW - MIXED_ASCII
            or len(draw) > ADVANCE_TABLE - DRAW):
        raise ValueError('font hooks overlap')
    image[boot_size:boot_size + len(store)] = store
    start = boot_size + MIXED_ASCII - STORE
    image[start:start + len(ascii_glyph)] = ascii_glyph
    start = boot_size + DRAW - STORE
    image[start:start + len(draw)] = draw
    start = boot_size + ADVANCE_TABLE - STORE
    table = bytearray(512)
    for code, advance in WIDTHS.items():
        if 0x8100 <= code <= 0x82FF:
            table[code - 0x8100] = advance
    image[start:start + len(table)] = table

    # The ending renderer normally advances 17 pixels and draws from its own
    # 18-column glyph atlas. Save the advance across its GPU primitive calls.
    scroll_draw = _asm('''
        srl $t3, $t0, 24
        bnez $t3, have_width
        addiu $s2, $s2, 4
        addiu $t3, $zero, 17
    have_width:
        andi $t4, $t3, 0x80
        beqz $t4, no_pair_inset
        nop
        addiu $s3, $s3, 32
    no_pair_inset:
        andi $t3, $t3, 0x7f
        beqz $t0, skip_empty
        sw $t3, 0x34($sp)
        j 0x8002c88c
        nop
    skip_empty:
        j 0x8002c92c
        nop
    ''', SCROLL_DRAW)
    scroll_advance = _asm('''
        lw $t3, 0x34($sp)
        addiu $s1, $s1, 4
        addu $s3, $s3, $t3
        j 0x8002c934
        addiu $s4, $s4, 1
    ''', SCROLL_ADVANCE)
    for address, code, limit in [(SCROLL_STORE, scroll_store, SCROLL_DRAW),
                                 (SCROLL_DRAW, scroll_draw, SCROLL_ADVANCE),
                                 (SCROLL_ADVANCE, scroll_advance, FONT_ABI_MARKER)]:
        if address + len(code) > limit:
            raise ValueError('ending font hooks overlap')
        start = boot_size + address - STORE
        image[start:start + len(code)] = code
    # Make older capture helpers reject this larger live code payload before
    # using their former+0x400 scratch region, now occupied by origin code.
    marker = boot_size + FONT_ABI_MARKER - STORE
    image[marker:marker+4] = b'FWV8'

    # TextOut records the origin for the page it queues. Draw-time VM context
    # can belong to a waiting parent, so do not infer the page there. The full
    # Euross letter4 and Ferdene's unique original fer402d marker use aligned,
    # case-folded loads. Other programs keep x7. Cache13 selects Euross60/85;
    # cache14 selects Ferdene7/53 before its packed32px inset and16px screen pitch.
    # Neither mode consumes atlas cells for paper insets.
    cache_high = (LETTER_ORIGIN_CACHE + 0x8000) >> 16
    cache_low = LETTER_ORIGIN_CACHE - (cache_high << 16)
    origin_set = _asm(f'''
        addiu $sp, $sp, -0x18
        sw $s0, 0x10($sp)
        ori $t0, $zero, 7
        lui $t1, 0x8018
        lw $t1, -0x4778($t1)
        nop
        beqz $t1, origin_store
        nop
        lw $t2, 0x20($t1)
        nop
        sltiu $t2, $t2, 0x140
        bnez $t2, origin_store
        nop
        lw $t1, 0x28($t1)
        lui $t2, 0x8000
        sltu $t3, $t1, $t2
        bnez $t3, origin_store
        nop
        lui $t2, 0x8020
        addiu $t2, $t2, -0x140
        sltu $t3, $t1, $t2
        beqz $t3, origin_store
        nop
        lhu $t2, 0x82($t1)
        lui $t3, 0xdfdf
        ori $t3, $t3, 0xdfdf
        and $t2, $t2, $t3
        ori $t4, $zero, 0x454c
        bne $t2, $t4, fer_check
        nop
        lw $t2, 0x84($t1)
        lui $t4, 0x5245
        ori $t4, $t4, 0x5454
        and $t2, $t2, $t3
        bne $t2, $t4, origin_store
        nop
        lhu $t2, 0x88($t1)
        ori $t4, $zero, 0x34
        bne $t2, $t4, origin_store
        nop
        ori $t0, $zero, 13
        b origin_store
        nop
    fer_check:
        lw $t2, 0x134($t1)
        lui $t4, 0x1452
        ori $t4, $t4, 0x4546
        and $t2, $t2, $t3
        bne $t2, $t4, origin_store
        nop
        lw $t2, 0x138($t1)
        lui $t4, 0x44
        ori $t4, $t4, 0x1210
        and $t2, $t2, $t3
        bne $t2, $t4, origin_store
        nop
        ori $t0, $zero, 14
    origin_store:
        lui $t3, {cache_high:#x}
        sw $t0, {cache_low}($t3)
        j 0x80025d74
        nop
    ''', LETTER_ORIGIN_SET)
    origin_draw = _asm(f'''
        lui $t3, {cache_high:#x}
        lw $s3, {cache_low}($t3)
        ori $t4, $zero, 13
        beq $s3, $t4, you_origin
        ori $t4, $zero, 14
        bne $s3, $t4, origin_done
        nop
        sll $fp, $s7, 4
        addiu $fp, $fp, 1
        sltiu $t4, $s7, 3
        bnez $t4, fer_ornament_row
        ori $s3, $zero, 7
        sltiu $t4, $s7, 10
        bnez $t4, origin_done
        nop
    fer_ornament_row:
        b origin_done
        ori $s3, $zero, 53
    you_origin:
        sltiu $t4, $s7, 3
        bnez $t4, ornament_row
        ori $s3, $zero, 60
        sltiu $t4, $s7, 10
        bnez $t4, origin_done
        nop
    ornament_row:
        ori $s3, $zero, 85
    origin_done:
        jr $ra
        nop
    ''', LETTER_ORIGIN_DRAW)
    assert LETTER_ORIGIN_SET + len(origin_set) <= LETTER_ORIGIN_CACHE
    assert LETTER_ORIGIN_DRAW + len(origin_draw) <= STORE+0x680
    assert LETTER_ORIGIN_CACHE + 4 <= STORE + FONT_SIZE < STORE + RESERVED
    for address, code in [(LETTER_ORIGIN_SET, origin_set),(LETTER_ORIGIN_DRAW, origin_draw)]:
        start = boot_size + address - STORE
        image[start:start+len(code)] = code
    struct.pack_into('<I',image,boot_size+LETTER_ORIGIN_CACHE-STORE,7)
    paired = pair_renderer(PAIR_UPLOAD, _asm)
    assert PAIR_UPLOAD + len(paired) <= STORE + FONT_SIZE
    start = boot_size + PAIR_UPLOAD - STORE
    image[start:start+len(paired)] = paired

    def poke(address, source, expected):
        offset = address - BASE
        old = bytes.fromhex(expected)
        new = _asm(source, address)
        if len(old) != len(new) or result[offset:offset + len(old)] != old:
            raise ValueError(f'executable patch site changed at {address:#x}')
        result[offset:offset + len(new)] = new

    poke(0x8001DC70, f'j {STORE:#x}\nnop', '000043ac0980013c')
    poke(0x8001D4B8, f'j {DRAW:#x}\nnop', '423a0700807fe730')
    poke(0x8001D4C8, 'nop', '10005226')
    poke(0x8002C724, f'j {SCROLL_STORE:#x}\nnop', '000043ac0980013c')
    poke(0x8002C884, f'j {SCROLL_DRAW:#x}\nnop', '2900001104005226')
    poke(0x8002C92C, f'j {SCROLL_ADVANCE:#x}\nnop', '0400312601009426')
    poke(0x8002C93C, 'nop', '11007326')
    poke(UPLOAD_CALL, f'jal {PAIR_UPLOAD:#x}', _asm(f'jal {WIDE_UPLOAD:#x}',UPLOAD_CALL).hex())
    # Only voice-prefix inspection uses this temporary40-byte buffer.
    # The printed body continues to use its complete original argument.
    poke(MESSAGE_COPY_BOUND, 'ori $a2, $zero, 40', '00000000')
    poke(MESSAGE_COPY_CALL, 'jal 0x80050128', '68bd000c')
    # Voiced overflow originally scrolls the third row while the audio handle
    # is active. Reuse the existing unvoiced page-wait path instead: requeue
    # the undrawn character and issue the original native modal command9.
    # Same branch target/delay slot, glyph cells, queue and allocations.
    page_offset = DIALOGUE_PAGE_BRANCH - BASE
    if result[page_offset:page_offset+4] != bytes.fromhex('06006010'):
        raise ValueError('native voiced-overflow branch differs')
    result[page_offset:page_offset+4] = DIALOGUE_PAGE_WAIT
    poke(0x80025D6C, f'j {LETTER_ORIGIN_SET:#x}\nnop', 'e8ffbd271000b0af')
    poke(0x8002C870, f'jal {LETTER_ORIGIN_DRAW:#x}', '07001334')
    # The narrow native copy draws ASCII in 8 pixels and leaves double-byte
    # glyphs at 16 pixels. The scene caption uses a 112-pixel VRAM strip.
    poke(SCENE_CAPTION_CALL, f'jal {SCENE_CAPTION_NARROW:#x}', 'ac70000c')
    poke(0x8003EB18, 'addiu $a0, $a0, -0x5544', 'bc9a8424')
    from choice_layout import patch_executable
    patch_executable(result, image, boot_size, BASE, STORE, _asm)
    struct.pack_into('<I', result, 0x10, BOOT)
    struct.pack_into('<I', result, 0x1C, len(data) - 2048 + len(image))
    return bytes(result + image)
