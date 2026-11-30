"""Exercise the native name-open routine with canonical defaults and Latin candidates.

Read-only diagnostic. It runs the original MIPS string-length/copy code and stubs
only the UI process-creation call. It does not establish rendered fit or edit a
disc. Reports truncation and writes beyond the13-byte logical name field.
"""

import argparse
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_OPEN = 0x800213AC
NAME_CACHE = 0x8008FDFC
CACHE_BYTES = 13
CREATE_PROCESS = 0x8004AD68
RETURN = 0x80012300


def probe(exe, value):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_LITTLE_ENDIAN, UC_MODE_MIPS32
    from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_GP, UC_MIPS_REG_PC,
                                    UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0)
    if exe[:8] != b'PS-X EXE':
        raise ValueError('expected original PS-X executable')
    address, size = struct.unpack_from('<II', exe, 0x18)
    assert struct.unpack_from('<I', exe, 2048+0x10A84)[0] == 0x28A20006, 'native six-character input limit differs'
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_write(address & 0x1FFFFF, exe[2048:2048+size])
    cpu.mem_write(0x110000, value+b'\0')
    cpu.mem_write((NAME_CACHE & 0x1FFFFF)+CACHE_BYTES, b'\xA5'*32)
    def skip_process(emu, address, size, user):
        emu.reg_write(UC_MIPS_REG_V0, 1)
        emu.reg_write(UC_MIPS_REG_PC, emu.reg_read(UC_MIPS_REG_RA))
    cpu.hook_add(UC_HOOK_CODE, skip_process, begin=CREATE_PROCESS, end=CREATE_PROCESS)
    cpu.reg_write(UC_MIPS_REG_GP, 0x80080000)
    cpu.reg_write(UC_MIPS_REG_SP, 0x801FFF00)
    cpu.reg_write(UC_MIPS_REG_A0, 0x80110000)
    cpu.reg_write(UC_MIPS_REG_RA, RETURN)
    cpu.emu_start(NAME_OPEN, RETURN, count=50000)
    if cpu.reg_read(UC_MIPS_REG_PC) != RETURN:
        raise ValueError('name-open did not return within instruction limit')
    count, = struct.unpack('<h', cpu.mem_read(0x80CE8, 2))
    cache = bytes(cpu.mem_read(NAME_CACHE & 0x1FFFFF, CACHE_BYTES+32))
    copied = count*2
    assert cache[:copied] == value[:copied], 'native prefix copy differs'
    return dict(input_bytes=len(value), native_character_count=count, copied_bytes=copied,
                truncated_bytes=len(value)-copied,
                overwritten_guard_bytes=sum(v != 0xA5 for v in cache[CACHE_BYTES:]),
                cache_hex=cache[:CACHE_BYTES].hex(' '))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=ROOT/'work/source/d1/SLPS_008.44')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    player = json.loads((ROOT/'work/glossary/english.json').read_text(encoding='utf-8'))['characters'][0]
    given, surname = player['jp'].split(chr(0x30FB))
    latin_given, latin_surname = player['en'].split(' ', 1)
    cases = [('native_surname', surname.encode('cp932')), ('native_given', given.encode('cp932')),
             ('ascii_surname', latin_surname.encode('ascii')), ('ascii_given', latin_given.encode('ascii')),
             ('ascii_nickname', player['nickname'].encode('ascii')),
             ('fullwidth_surname', ''.join(chr(ord(c)+0xFEE0) for c in latin_surname).encode('cp932'))]
    results = {name:probe(args.exe.read_bytes(), value) for name, value in cases}
    assert results['native_surname']['truncated_bytes'] == 0
    assert results['native_given']['overwritten_guard_bytes'] == 0
    assert results['ascii_surname']['truncated_bytes'] == 1
    assert results['fullwidth_surname']['overwritten_guard_bytes'] == 5
    report = dict(method='Original NameOpen, strlen and copy routines under Unicorn; UI process creation stubbed. Canary placed after the initialized logical name field, not a proven allocation boundary.',
                  native_name_field_bytes=CACHE_BYTES, native_character_limit=6, limit_instruction='0x80020A84: slti v0,a1,6', cases=results,
                  conclusion='Do not export BEGIN defaults as plain ASCII or naive fullwidth Latin. The native name editor assumes two-byte characters and needs a bounded mixed-encoding implementation first.',
                  limits='No live rendering, editing/deletion, final name return, saving or loading tested. Physical allocation size beyond the logical13-byte field has not been established.')
    print(json.dumps(report, indent=2))
    if args.write:
        if not args.output:
            parser.error('--write requires --output')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
