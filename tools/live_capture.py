"""Capture native VRAM through the muted project emulator's GDB connection.

Default is a read-only preflight. --write temporarily uses the proven unused
1792 bytes after the2304-byte native payload, calls native StoreImage/DrawSync, then
restores scratch RAM and the CPU registers. No disc image or existing code is
modified. Use only with the project's patched game and portable emulator.
"""

import argparse
import hashlib
import json
import os
import struct
import time
from pathlib import Path

from debug import PAD_RETURN, PC, Remote
from dsstate import write_png
from vwf import RESERVED, STORE, FONT_SIZE, LETTER_ORIGIN_CACHE, DIALOGUE_PAGE_BRANCH, DIALOGUE_PAGE_WAIT, BASE, MESSAGE_COPY_BOUND, MESSAGE_COPY_CALL, _asm, patched_exe
from textout_pairs import UPLOAD_CALL

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = STORE + FONT_SIZE
SCRATCH_SIZE = RESERVED - FONT_SIZE
RECT = SCRATCH
STUB = SCRATCH + 0x20
STACK_TOP = SCRATCH + 0x300
PIXELS = STACK_TOP
PIXEL_BYTES = STORE + RESERVED - PIXELS
STORE_IMAGE = 0x80033F58
DRAW_SYNC = 0x80033C30


def preflight(remote):
    executable = patched_exe((ROOT / 'work/source/d1/SLPS_008.44').read_bytes())
    expected = executable[-FONT_SIZE:]
    actual = bytearray(remote.read(STORE, FONT_SIZE))
    origin_offset = LETTER_ORIGIN_CACHE - STORE
    origin, = struct.unpack_from('<I',actual,origin_offset)
    if origin not in (7,13,14):
        raise ValueError('unexpected runtime letter-origin cache')
    actual[origin_offset:origin_offset+4] = expected[origin_offset:origin_offset+4]
    if actual != expected:
        raise ValueError('live font payload differs from this project build')
    if remote.read(DIALOGUE_PAGE_BRANCH,4) != DIALOGUE_PAGE_WAIT:
        raise ValueError('live dialogue paging differs; use a fresh boot of the current image')
    for address in (MESSAGE_COPY_BOUND, MESSAGE_COPY_CALL, UPLOAD_CALL):
        if remote.read(address,4) != executable[address-BASE:address-BASE+4]:
            raise ValueError('live native text hooks differ; boot the current image')
    remote.breakpoint(PAD_RETURN)
    registers = remote.run()
    before = remote.read(SCRATCH, SCRATCH_SIZE)
    if any(before):
        raise ValueError('reserved scratch is not empty; refusing to overwrite it')
    for _ in range(16):
        registers = remote.run()
        if registers[PC] != PAD_RETURN:
            raise ValueError('unexpected stop while checking scratch ownership')
    if remote.read(SCRATCH, SCRATCH_SIZE) != before:
        raise ValueError('reserved scratch changed during sixteen input polls')
    print('Preflight passed: font payload matches; reserved scratch empty and unchanged for 16 polls.', flush=True)
    return registers, before


def capture(remote, rect):
    registers, backup = preflight(remote)
    remote.unbreak(PAD_RETURN)
    stub = _asm(f'''
        lui $a0, {RECT >> 16:#x}
        ori $a0, $a0, {RECT & 0xffff:#x}
        lui $a1, {PIXELS >> 16:#x}
        ori $a1, $a1, {PIXELS & 0xffff:#x}
        jal {STORE_IMAGE:#x}
        nop
        jal {DRAW_SYNC:#x}
        move $a0, $zero
    ''', STUB)
    stop = STUB + len(stub)
    assert stop < STACK_TOP - 0x200
    remote.breakpoint(stop)
    pixels = bytearray(rect[2]*rect[3]*2)
    x, y, width, height = rect
    tile_width = min(width, PIXEL_BYTES//2)
    rows_per_read = PIXEL_BYTES // (tile_width * 2)
    assert rows_per_read >= 1 and tile_width % 2 == 0
    try:
        remote.write(STUB, stub)
        for row in range(0, height, rows_per_read):
            count = min(rows_per_read, height - row)
            for column in range(0,width,tile_width):
                span=min(tile_width,width-column)
                remote.write(RECT, struct.pack('<4h', x+column, y+row, span, count))
                remote.setreg(29, STACK_TOP)
                remote.setreg(PC, STUB)
                current = remote.run()
                if current[PC] != stop:
                    raise ValueError('VRAM copy did not return to the scratch breakpoint')
                if remote.read(STUB, len(stub)) != stub:
                    raise ValueError('temporary native stack overlapped the capture stub')
                block=remote.read(PIXELS,span*count*2)
                for part in range(count):
                    offset=((row+part)*width+column)*2
                    pixels[offset:offset+span*2]=block[part*span*2:(part+1)*span*2]
            if row % 64 == 0:
                print(f'Captured {row + count}/{height} rows', flush=True)
    finally:
        if remote.running:
            remote.interrupt()
        remote.write(SCRATCH, backup)
        for index in range(1, 35):  # GPRs, SR, LO and HI. No geometry registers are used.
            remote.setreg(index, registers[index])
        remote.setreg(PC, registers[PC])
        remote.unbreak(stop)
        restored = remote.regs()
        if restored[1:35] != registers[1:35] or restored[PC] != registers[PC]:
            raise ValueError('CPU register restoration did not verify')
        if remote.read(SCRATCH, SCRATCH_SIZE) != backup:
            raise ValueError('scratch restoration did not verify')
    return bytes(pixels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path)
    parser.add_argument('--rect', nargs=4, type=int, default=[0, 0, 1024, 512], metavar=('X', 'Y', 'W', 'H'))
    parser.add_argument('--port', type=int, default=int(os.environ.get('EBER_GDB_PORT', 24643)))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    x, y, width, height = args.rect
    if not (0 <= x < x + width <= 1024 and 0 <= y < y + height <= 512 and width % 2 == 0):
        parser.error('rectangle must be within 1024x512 VRAM with a positive even width')
    output = args.output or ROOT / 'work/ui/captures' / f'live-{time.time_ns()}' / 'vram.png'
    if output.exists() or output.with_suffix('.json').exists():
        parser.error('output already exists; choose a new capture path')
    print('VRAM rectangle:', args.rect, 'output:', output, flush=True)
    with Remote(args.port) as remote:
        if not args.write:
            preflight(remote)
            print('Would call native StoreImage and DrawSync using reserved scratch, then restore RAM/registers.')
            return
        raw = capture(remote, args.rect)
    rows = []
    for row in range(height):
        values = struct.unpack_from('<' + 'H' * width, raw, row * width * 2)
        rgb = bytearray()
        for pixel in values:
            rgb.extend(((pixel & 31) << 3, ((pixel >> 5) & 31) << 3, ((pixel >> 10) & 31) << 3))
        rows.append(bytes(rgb))
    write_png(str(output), width, height, rows)
    output.with_suffix('.json').write_text(json.dumps({
        'method': 'Native StoreImage plus DrawSync via GDB; original scratch and CPU registers restored and verified.',
        'rectangle': args.rect, 'raw_sha256': hashlib.sha256(raw).hexdigest(),
        'scratch': f'{SCRATCH:#010x}', 'scratch_bytes': SCRATCH_SIZE,
        'source': 'Live VRAM, not a window screenshot or reconstructed asset.',
    }, indent=2) + '\n', encoding='utf-8')
    print(output.resolve())


if __name__ == '__main__':
    main()
