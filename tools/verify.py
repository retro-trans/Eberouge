"""Verify both built discs, script relocations and the renderer CPU hooks."""

import argparse
import struct
from pathlib import Path

from build import VERSION, load_english, relocate
from cdsector import self_test
from disc import file_table, read_form1
from extract_text import literals, rows
from formats import members, script_chunks, unpack
from profiles import verify_archive as verify_profiles
from letter_layout import edits as letter_layout_edits
from save_slot_fields import encode as save_slot_field
from debug_record_fields import encode as debug_record_field
from message_probe import probe
from paging_probe import verify as verify_dialogue_paging
from vwf import (BOOT, SCENE_CAPTION_CALL, SCENE_CAPTION_NARROW, STORE, WIDTHS,
                 FONT_SIZE, LETTER_ORIGIN_CACHE, FONT_ABI_MARKER, patched_exe, dialogue_pair)


def verify_scripts(original, built, translation):
    first = list(members(original))
    second = list(members(built))
    if [m.name for m in first] != [m.name for m in second]:
        raise ValueError('archive member order changed')
    original_count = remaining = changed = fixed_records = 0
    for old, new in zip(first, second):
        a = unpack(original[old.offset:old.offset + old.size])
        b = unpack(built[new.offset:new.offset + new.size])
        stem = Path(old.name).stem
        original_count += sum(1 for _ in rows(a, stem))
        remaining += sum(1 for _ in rows(b, stem))
        if stem not in translation:
            assert a == b, stem
            continue
        assert relocate(a, stem, translation[stem])[0] == b, f'{stem} output differs from expected script'
        before = {f'{stem}:{literal.offset:05X}': literal for literal in literals(a)}
        _, code_start, code_size = next(script_chunks(a))
        assert (code_size - 6) % 4 == 0, f'{stem} original CODE alignment'
        assert (next(script_chunks(b))[2] - 6) % 4 == 0, f'{stem} relocated CODE misaligns the native VM stack'
        end = code_start + code_size
        new_end = sum(next(script_chunks(b))[1:])
        unchanged = bytearray(b[:end])
        unchanged[4:8] = a[4:8]
        unchanged[code_start - 4:code_start] = a[code_start - 4:code_start]
        for key in translation[stem]:
            slot = before[key]
            reference, = struct.unpack_from('<I', b, slot.fixup)
            target = reference + 22
            assert end <= target < new_end and b.index(0, target) < new_end, key
            fixed_record = save_slot_field(a, stem, slot, translation[stem][key])
            if fixed_record is None:
                fixed_record = debug_record_field(a, stem, slot, translation[stem][key])
            if fixed_record is not None:
                assert b[target:b.index(0, target)] == fixed_record, key
                # rows() inventories original typed literals, whose superseded
                # bytes are zeroed below; it does not scan the relocated pool.
                fixed_records += 1
            assert b[slot.text_offset:slot.text_offset + slot.length] == bytes(slot.length), key
            unchanged[slot.text_offset:slot.text_offset + slot.length] = a[slot.text_offset:slot.text_offset + slot.length]
            unchanged[slot.fixup:slot.fixup + 4] = a[slot.fixup:slot.fixup + 4]
            changed += 1
        for edit in letter_layout_edits(a,stem):
            start=edit['offset']
            assert b[start:start+5]==edit['after'], 'letter spacing jump differs'
            unchanged[start:start+5]=edit['before']
        assert unchanged == a[:end] and b[new_end:] == a[end:], f'{stem} changed unexpected control bytes'
    assert original_count - remaining == changed
    print(f'{fixed_records} source-locked typed records verified separately from remaining prose')
    return original_count, remaining, changed


def verify_vm_stack(exe, code_size):
    """Exercise the native stack layout and push/pop handlers for a built CODE."""
    from unicorn import (Uc, UcError, UC_ARCH_MIPS, UC_ERR_WRITE_UNALIGNED,
                         UC_MODE_LITTLE_ENDIAN, UC_MODE_MIPS32)
    from unicorn.mips_const import UC_MIPS_REG_RA, UC_MIPS_REG_S5

    assert code_size % 4 == 0, 'CODE must preserve the native word-stack alignment'
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_write(0x10000, exe[2048:])
    context, code, stack_bytes = 0x80100000, 0x80110000, 0x400
    value, return_pc = 0x12345678, 0x80012300
    cpu.mem_write(0x17B888, struct.pack('<I', context))
    cpu.mem_write(0x100020, struct.pack('<III', code_size, stack_bytes, code))
    # A numeric push, pop into register zero, and register-zero push.
    cpu.mem_write(0x110000, b'\x29' + struct.pack('<I', value) + b'\x2a\x00\x28\x00')
    cpu.mem_write(0x10003C, struct.pack('<I', 1))
    cpu.reg_write(UC_MIPS_REG_S5, context)
    # The actual initializer sets stack_offset = code_size + stack_size.
    cpu.emu_start(0x8004BAB4, 0x8004BADC, count=16)
    top = code_size + stack_bytes
    assert struct.unpack('<I', cpu.mem_read(0x10007C, 4))[0] == top
    cpu.reg_write(UC_MIPS_REG_RA, return_pc)
    cpu.emu_start(0x8004C5E0, return_pc, count=96)
    assert struct.unpack('<I', cpu.mem_read(0x110000 + top - 4, 4))[0] == value
    assert struct.unpack('<I', cpu.mem_read(0x10007C, 4))[0] == top - 4
    cpu.mem_write(0x10003C, struct.pack('<I', 6))
    cpu.emu_start(0x8004C660, return_pc, count=96)
    assert struct.unpack('<I', cpu.mem_read(0x100040, 4))[0] == value
    assert struct.unpack('<I', cpu.mem_read(0x10007C, 4))[0] == top
    cpu.mem_write(0x10003C, struct.pack('<I', 8))
    cpu.emu_start(0x8004C538, return_pc, count=96)
    assert struct.unpack('<I', cpu.mem_read(0x110000 + top - 4, 4))[0] == value
    # Reproduce the original failure through the real initializer/handler, so
    # relaxing the structural alignment guard cannot silently weaken this test.
    cpu.mem_write(0x100020, struct.pack('<I', code_size - 3))
    cpu.mem_write(0x10003C, struct.pack('<I', 1))
    cpu.reg_write(UC_MIPS_REG_S5, context)
    cpu.emu_start(0x8004BAB4, 0x8004BADC, count=16)
    try:
        cpu.emu_start(0x8004C5E0, return_pc, count=96)
    except UcError as error:
        assert error.errno == UC_ERR_WRITE_UNALIGNED, error
    else:
        raise AssertionError('unaligned native VM stack unexpectedly accepted a word push')
    print(f'Native VM stack initialization and push/pop passed for built START CODE ({code_size} bytes)')
    print('Native negative control reproduced the unaligned word-write fault')


def verify_mips(exe):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_LITTLE_ENDIAN, UC_MODE_MIPS32
    from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2,
                                    UC_MIPS_REG_A3, UC_MIPS_REG_GP, UC_MIPS_REG_PC,
                                    UC_MIPS_REG_RA, UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2,
                                    UC_MIPS_REG_S3, UC_MIPS_REG_S4, UC_MIPS_REG_SP,
                                    UC_MIPS_REG_T0, UC_MIPS_REG_V0, UC_MIPS_REG_V1)

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_write(0x10000, exe[2048:])
    cpu.emu_start(BOOT, 0x8003EAD8, count=(FONT_SIZE//4)*5+32)
    assert cpu.reg_read(UC_MIPS_REG_PC) == 0x8003EAD8
    assert bytes(cpu.mem_read(STORE & 0x1FFFFF, FONT_SIZE)) == exe[-FONT_SIZE:]
    cpu.emu_start(SCENE_CAPTION_CALL, SCENE_CAPTION_NARROW, count=8)
    assert cpu.reg_read(UC_MIPS_REG_PC) == SCENE_CAPTION_NARROW
    glyph_calls = []

    def capture_caption_glyph(emu, address, size, context):
        glyph_calls.append((address, emu.reg_read(UC_MIPS_REG_A0)))
        emu.reg_write(UC_MIPS_REG_PC, emu.reg_read(UC_MIPS_REG_RA))

    caption_hooks = [cpu.hook_add(UC_HOOK_CODE, capture_caption_glyph, begin=point, end=point)
                     for point in (0x8001BE8C, 0x8001C0F8)]
    cpu.mem_write(0x110000, bytes.fromhex('4182a06900'))  # A, hiragana a, i
    cpu.reg_write(UC_MIPS_REG_SP, 0x801FFF00)
    cpu.reg_write(UC_MIPS_REG_A0, 0x2D8)
    cpu.reg_write(UC_MIPS_REG_A1, 0x1F0)
    cpu.reg_write(UC_MIPS_REG_A2, 0x80110000)
    cpu.reg_write(UC_MIPS_REG_RA, 0x80012300)
    cpu.emu_start(SCENE_CAPTION_NARROW, 0x80012300, count=300)
    assert glyph_calls == [(0x8001C0F8, 0x2D8), (0x8001BE8C, 0x2DA), (0x8001C0F8, 0x2DE)]
    for handle in caption_hooks:
        cpu.hook_del(handle)
    cpu.reg_write(UC_MIPS_REG_GP, 0x80080000)
    cpu.reg_write(UC_MIPS_REG_A2, 0x3FF)
    cpu.reg_write(UC_MIPS_REG_S0, ord('W'))
    cpu.reg_write(UC_MIPS_REG_S1, 0xFFFFFFFF)
    cpu.reg_write(UC_MIPS_REG_V0, 0x8008F51C)
    cpu.reg_write(UC_MIPS_REG_V1, 0xABCDEF)
    cpu.mem_write(0x80C40, struct.pack('<H', 34))
    cpu.emu_start(0x8001DC70, 0x8001DCB8, count=96)
    assert cpu.reg_read(UC_MIPS_REG_S0) == 0x8276
    assert struct.unpack('<I', cpu.mem_read(0x8F51C, 4))[0] == (WIDTHS[0x8276] << 24) | 0xABCDEF
    assert struct.unpack('<H', cpu.mem_read(0x80C48, 2))[0] == 0x3FF
    assert struct.unpack('<H', cpu.mem_read(0x80C40, 2))[0] == 34
    for glyph in (0x8268, 0x8276, 0x82A0):  # I, W, and a Japanese kana
        rgb = 0x00ABCDEF
        cpu.mem_write(0x8F11C, bytes([glyph & 255]))
        cpu.reg_write(UC_MIPS_REG_A2, 0)
        cpu.reg_write(UC_MIPS_REG_S0, glyph >> 8)
        cpu.reg_write(UC_MIPS_REG_V0, 0x8008F51C)
        cpu.reg_write(UC_MIPS_REG_V1, rgb)
        cpu.emu_start(0x8001DC70, 0x8001DC78, count=80)
        metadata, = struct.unpack('<I', cpu.mem_read(0x8F51C, 4))
        advance = WIDTHS.get(glyph, 16)
        assert metadata & 0xFFFFFF == rgb
        assert (metadata >> 24 or 16) == advance
        cpu.reg_write(UC_MIPS_REG_S2, 32)
        cpu.reg_write(UC_MIPS_REG_A3, metadata)
        cpu.emu_start(0x8001D4B8, 0x8001D4C0, count=80)
        assert cpu.reg_read(UC_MIPS_REG_S2) == 32 + advance
        assert cpu.reg_read(UC_MIPS_REG_A3) == (rgb >> 9) & 0x7F80
        cpu.mem_write(0x906C4, bytes([glyph & 255]))
        cpu.reg_write(UC_MIPS_REG_A2, 0)
        cpu.reg_write(UC_MIPS_REG_S1, glyph >> 8)
        cpu.reg_write(UC_MIPS_REG_V0, 0x80090AC4)
        cpu.reg_write(UC_MIPS_REG_V1, rgb)
        cpu.emu_start(0x8002C724, 0x8002C72C, count=80)
        scroll, = struct.unpack('<I', cpu.mem_read(0x90AC4, 4))
        assert scroll == metadata
        cpu.reg_write(UC_MIPS_REG_T0, scroll)
        cpu.reg_write(UC_MIPS_REG_SP, 0x801FFF00)
        cpu.reg_write(UC_MIPS_REG_S2, 0x80090AC4)
        cpu.emu_start(0x8002C884, 0x8002C88C, count=80)
        assert cpu.reg_read(UC_MIPS_REG_S2) == 0x80090AC8
        cpu.reg_write(UC_MIPS_REG_S1, 0x3B0)
        cpu.reg_write(UC_MIPS_REG_S3, 7)
        cpu.reg_write(UC_MIPS_REG_S4, 0)
        cpu.emu_start(0x8002C92C, 0x8002C934, count=80)
        assert cpu.reg_read(UC_MIPS_REG_S3) == 7 + (metadata >> 24 or 17)
        assert cpu.reg_read(UC_MIPS_REG_S1) == 0x3B4
        assert cpu.reg_read(UC_MIPS_REG_S4) == 1
    # Packed letter cells retain a16-pixel advance. Only their first cell carries
    # the restored32-pixel source inset; this is not an extra glyph slot.
    for inset in (False,True):
        metadata=((16|(128 if inset else 0))<<24)|0xABCDEF
        cpu.reg_write(UC_MIPS_REG_T0,metadata)
        cpu.reg_write(UC_MIPS_REG_SP,0x801FFF00)
        cpu.reg_write(UC_MIPS_REG_S2,0x80090AC4)
        cpu.reg_write(UC_MIPS_REG_S3,7)
        cpu.emu_start(0x8002C884,0x8002C88C,count=80)
        assert cpu.reg_read(UC_MIPS_REG_S3)==7+(32 if inset else 0)
        assert struct.unpack('<I',cpu.mem_read(0x1FFF34,4))[0]==16
        cpu.reg_write(UC_MIPS_REG_S1,0x3B0);cpu.reg_write(UC_MIPS_REG_S4,0)
        cpu.emu_start(0x8002C92C,0x8002C934,count=80)
        assert cpu.reg_read(UC_MIPS_REG_S3)==23+(32 if inset else 0)
        assert cpu.reg_read(UC_MIPS_REG_S1)==0x3B4 and cpu.reg_read(UC_MIPS_REG_S4)==1
    # Execute the game's pointer opcode with an appended-pool descriptor.
    context = 0x80100000
    code = 0x80110000
    cpu.mem_write(0x17B888, struct.pack('<I', context))
    cpu.mem_write(0x100028, struct.pack('<I', code))
    cpu.mem_write(0x10003C, struct.pack('<I', 10))
    cpu.mem_write(0x11000A, b'\x00' + struct.pack('<I', 0x2000))
    cpu.reg_write(UC_MIPS_REG_RA, 0x80012300)
    cpu.emu_start(0x8004C464, 0x80012300, count=300)
    assert bytes(cpu.mem_read(0x100040, 4)) == struct.pack('<I', code + 0x2000)
    # Ordinary message arguments are separate native lines, even when one is a
    # runtime player name. Inline joins are already one argument. Execute the
    # original callback rather than guessing that argument boundaries are spaces.
    for voice in (None, '%v:TEST001', '%V:TEST001'):
        chunks = probe(exe, ['What is it,', 'Nack?'], voice=voice)
        first_body = chunks.index(b'What is it,')
        assert chunks[first_body:first_body + 4] == [b'What is it,', b'\n', b'Nack?', b'\n']
        if voice is not None:
            assert chunks[-1] == b'\x1f'
    assert probe(exe, ['Hey, Nack,'])[-2:] == [b'Hey, Nack,', b'\n']
    assert probe(exe, ['Wait...', '\x0c'])[-3:] == [b'Wait...', b'\n', b'\x0c']
    long_body = b''.join(dialogue_pair(ch) for ch in 'Is something worrying you?')
    for voice in (None, '%v:TEST001', '%V:TEST001'):
        chunks = probe(exe, [long_body], voice=voice)
        assert long_body in chunks, 'long dialogue was shortened during native inspection'
    probe(exe, [])
    print('MIPS checks passed for boot copy, dialogue/ending advances, scene captions, '
          'VM text pointers and native message argument boundaries')
    verify_letter_origin(exe)
    paging_cases = verify_dialogue_paging(exe)
    print(f'Native dialogue paging passed: {len(paging_cases)} voice/ring-wrap/boundary cases; original page-wait path and queue preservation')


def verify_letter_origin(exe):
    """Exercise letter/default origins and displaced native prologue/delay slot."""
    from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN
    from unicorn.mips_const import (UC_MIPS_REG_SP,UC_MIPS_REG_FP,UC_MIPS_REG_S0,UC_MIPS_REG_S2,
                                    UC_MIPS_REG_S3,UC_MIPS_REG_S7,UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2)
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x200000)
    cpu.mem_write(0x10000,exe[2048:])
    cpu.emu_start(BOOT,0x8003EAD8,count=4000)
    assert bytes(cpu.mem_read(STORE&0x1FFFFF,FONT_SIZE))==exe[-FONT_SIZE:]
    assert bytes(cpu.mem_read(FONT_ABI_MARKER&0x1FFFFF,4))==b'FWV8'
    cases=[(b'LETTER4\0',5664,0x80110000,13),(b'letter4\0',5664,0x80110000,13),
           (b'LeTtEr4\0',5664,0x80110000,13),(b'letter3\0',5664,0x80110000,7),
           (b'LETTER4\0',4,0x80110000,7),(b'LETTER4\0',5664,0,7),
           (b'LETTER4\0',5664,0x80200000,7)]
    for marker,size,code,origin in cases:
        cpu.mem_write(0x17B888,struct.pack('<I',0x80100000))
        cpu.mem_write(0x100020,struct.pack('<I',size))
        cpu.mem_write(0x100028,struct.pack('<I',code))
        cpu.mem_write(0x110082,marker)
        cpu.reg_write(UC_MIPS_REG_SP,0x801FFF00)
        cpu.reg_write(UC_MIPS_REG_S0,0x12345678)
        for register,value in [(UC_MIPS_REG_A0,1),(UC_MIPS_REG_A1,0x80118000),(UC_MIPS_REG_A2,0x80119000)]:
            cpu.reg_write(register,value)
        cpu.emu_start(0x80025D6C,0x80025D74,count=80)
        assert struct.unpack('<I',cpu.mem_read(LETTER_ORIGIN_CACHE&0x1FFFFF,4))[0]==origin
        assert cpu.reg_read(UC_MIPS_REG_SP)==0x801FFEE8
        assert struct.unpack('<I',cpu.mem_read(0x1FFEF8,4))[0]==0x12345678
        assert [cpu.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2)]==[1,0x80118000,0x80119000]
        for row in range(13):
            cpu.mem_write(0x1FFF30,struct.pack('<I',0x80090AC4))
            cpu.reg_write(UC_MIPS_REG_SP,0x801FFF00)
            cpu.reg_write(UC_MIPS_REG_S7,row)
            cpu.emu_start(0x8002C870,0x8002C878,count=24)
            expected=7 if origin==7 else (85 if row<3 or row>=10 else 60)
            assert cpu.reg_read(UC_MIPS_REG_S3)==expected and cpu.reg_read(UC_MIPS_REG_S2)==0x80090AC4
    cpu.mem_write(0x17B888,bytes(4))
    cpu.reg_write(UC_MIPS_REG_SP,0x801FFF00)
    cpu.emu_start(0x80025D6C,0x80025D74,count=80)
    assert struct.unpack('<I',cpu.mem_read(LETTER_ORIGIN_CACHE&0x1FFFFF,4))[0]==7
    for marker in (b'fer402d\0',b'FER402D\0',b'FeR402d\0',b'fer402e\0'):
        cpu.mem_write(0x17B888,struct.pack('<I',0x80100000))
        cpu.mem_write(0x100020,struct.pack('<I',12000))
        cpu.mem_write(0x100028,struct.pack('<I',0x80110000))
        cpu.mem_write(0x110082,b'XXXXXXXX')
        cpu.mem_write(0x110134,marker)
        cpu.reg_write(UC_MIPS_REG_SP,0x801FFF00)
        cpu.emu_start(0x80025D6C,0x80025D74,count=100)
        mode=14 if marker.lower()==b'fer402d\0' else 7
        assert struct.unpack('<I',cpu.mem_read(LETTER_ORIGIN_CACHE&0x1FFFFF,4))[0]==mode
        for row in range(13):
            cpu.mem_write(0x1FFF30,struct.pack('<I',0x80090AC4))
            cpu.reg_write(UC_MIPS_REG_SP,0x801FFF00)
            cpu.reg_write(UC_MIPS_REG_S7,row)
            cpu.reg_write(UC_MIPS_REG_FP,row*17+1)
            cpu.emu_start(0x8002C870,0x8002C878,count=40)
            assert cpu.reg_read(UC_MIPS_REG_S3)==(53 if mode==14 and (row<3 or row>=10) else 7)
            assert cpu.reg_read(UC_MIPS_REG_FP)==row*(16 if mode==14 else 17)+1
    print('Native letter-origin cases passed: all13 rows, Euross60/85, Ferdene7/53, default7, case-folding, pointer/size/NULL guards, ABI and delay-slot load')


def verify_disc(original_image, built_image, number, translation):
    with original_image.open('rb') as original, built_image.open('rb') as built:
        old = {row['path']: row for row in file_table(original)}
        new = {row['path']: row for row in file_table(built)}
        exe = f'SLPS_008.4{3 + number}'
        affected = {'SCRIPT.ARC', 'PICBG.ARC', 'PICWI.ARC', exe}
        assert old.keys() == new.keys()
        assert all(old[key] == new[key] for key in old.keys() - affected)

        def get(stream, files, name):
            return read_form1(stream, files[name]['lba'], files[name]['size'])

        built_scripts = get(built, new, 'SCRIPT.ARC')
        counts = verify_scripts(get(original, old, 'SCRIPT.ARC'), built_scripts, translation)
        verify_profiles(get(original, old, 'PICBG.ARC'), get(built, new, 'PICBG.ARC'))
        sectors = {16, *(new[name]['lba'] for name in affected), *(new[name]['record_sector'] for name in affected)}
        assert self_test(built_image, sorted(sectors)) == len(sectors)
        print(f'Disc {number}, {counts[2]} replaced VM literals, {counts[1]} of {counts[0]} source literals remain')
        executable = get(built, new, exe)
        assert executable == patched_exe(get(original,old,exe)), 'executable differs from guarded native patches'
        start = next(member for member in members(built_scripts) if member.name == 'START._SP')
        start_data = unpack(built_scripts[start.offset:start.offset + start.size])
        verify_vm_stack(executable, next(script_chunks(start_data))[2] - 6)
        return executable


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', nargs=2, type=Path)
    parser.add_argument('--output', type=Path, default=Path('work/output'))
    parser.add_argument('--translation', type=Path, default=Path('work/translation/en'))
    args = parser.parse_args()
    english = load_english(args.translation)
    for disc, path in enumerate(args.original, 1):
        exe = verify_disc(path, args.output / f'Eberouge (En) v{VERSION} (Disc {disc}).bin', disc, english)
        if disc == 1:
            verify_mips(exe)
            from choice_layout import verify_cpu,verify_layout
            verify_cpu(exe)
            verify_layout(exe)
