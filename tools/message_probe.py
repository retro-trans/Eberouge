"""Run the native message callback in isolation to inspect argument boundaries.

This reads an extracted PS-X EXE and captures its enqueue calls under Unicorn.
It never changes a disc, translation map, or running emulator. Glyph rendering,
voice timing, and in-game fit still need separate checks.
"""

import argparse
import json
import struct
from pathlib import Path

MESSAGE = 0x80024CBC
RETURN = 0x80012300
LOOKUP = 0x80050960
INITIALIZE = 0x8001E244
ENQUEUE = 0x8001E250
VOICE = 0x8002D580


def probe(exe, bodies, *, speaker='Tester', voice=None):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_LITTLE_ENDIAN, UC_MODE_MIPS32
    from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_GP,
                                    UC_MIPS_REG_PC, UC_MIPS_REG_RA, UC_MIPS_REG_SP,
                                    UC_MIPS_REG_V0, UC_MIPS_REG_S0)

    if exe[:8] != b'PS-X EXE':
        raise ValueError('expected an extracted PS-X EXE')
    load_address, length = struct.unpack_from('<II', exe, 0x18)
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_write(load_address & 0x1FFFFF, exe[2048:2048 + length])
    arguments = [speaker, *([voice] if voice is not None else []), *bodies]
    pointers = []
    cursor = 0x80111000
    for argument in arguments:
        data = (argument if isinstance(argument, bytes) else argument.encode('ascii')) + b'\0'
        if cursor + len(data) >= 0x80120000:
            raise ValueError('probe argument storage exceeded')
        cpu.mem_write(cursor & 0x1FFFFF, data)
        pointers.append(cursor)
        cursor += len(data)
    cpu.mem_write(0x110000, struct.pack('<' + 'I' * len(pointers), *pointers))
    enqueued = []

    def capture(emu, address, size, context):
        if address == ENQUEUE:
            pointer = emu.reg_read(UC_MIPS_REG_A0) & 0x1FFFFF
            count = emu.reg_read(UC_MIPS_REG_A1)
            if count > 0x10000:
                raise ValueError('unexpected enqueue size')
            enqueued.append(bytes(emu.mem_read(pointer, count)))
        elif address == LOOKUP:
            emu.reg_write(UC_MIPS_REG_V0, 0x80110000)
        emu.reg_write(UC_MIPS_REG_PC, emu.reg_read(UC_MIPS_REG_RA))

    for address in (LOOKUP, INITIALIZE, ENQUEUE, VOICE):
        cpu.hook_add(UC_HOOK_CODE, capture, begin=address, end=address)
    cpu.reg_write(UC_MIPS_REG_GP, 0x80080000)
    cpu.reg_write(UC_MIPS_REG_SP, 0x801FFF00)
    cpu.reg_write(UC_MIPS_REG_A0, len(arguments))
    cpu.reg_write(UC_MIPS_REG_A1, 0x80110000)
    cpu.reg_write(UC_MIPS_REG_RA, RETURN)
    preserved = [0x33440000 + index for index in range(8)]
    for index, value in enumerate(preserved):
        cpu.reg_write(UC_MIPS_REG_S0 + index, value)
    cpu.emu_start(MESSAGE, RETURN, count=20000)
    if cpu.reg_read(UC_MIPS_REG_PC) != RETURN:
        raise ValueError('native callback did not return within the instruction limit')
    if [cpu.reg_read(UC_MIPS_REG_S0 + index) for index in range(8)] != preserved:
        raise ValueError('native message callback changed a callee-saved register')
    if cpu.reg_read(UC_MIPS_REG_SP) != 0x801FFF00:
        raise ValueError('native message callback changed its caller stack pointer')
    return enqueued


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=Path('work/source/d1/SLPS_008.44'))
    parser.add_argument('--body', action='append', required=True)
    parser.add_argument('--speaker', default='Tester')
    parser.add_argument('--voice', help='optional native voice tag, e.g. %%v:ABC001')
    args = parser.parse_args()
    chunks = probe(args.exe.read_bytes(), args.body, speaker=args.speaker, voice=args.voice)
    print(json.dumps({'chunks': [data.decode('ascii', errors='backslashreplace') for data in chunks],
                      'hex': b''.join(chunks).hex(' ')}, indent=2))
