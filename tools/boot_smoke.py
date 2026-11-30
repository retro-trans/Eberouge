"""Drive a running muted project emulator to native title/name-entry callbacks.

Start the chosen patched CUE with tools/emu.ps1 first. Default only previews the
actions. --write skips attract scenes, captures all VRAM at the actual title
callback, and optionally chooses New Game and captures surname entry. No Windows
input, focus, or window screenshots are used. Existing runs are never replaced.
"""

import argparse
import json
import os
import struct
import time
from pathlib import Path

from build import VERSION
from debug import NAME_INPUT, PAD_RETURN, PC, TITLE_SELECT, Remote
from dsstate import vram16_png
from live_capture import capture

ROOT = Path(__file__).resolve().parents[1]


def reach(remote, target, mask, polls=7200):
    remote.breakpoint(target)
    remote.breakpoint(PAD_RETURN)
    for tick in range(polls):
        registers = remote.run()
        if registers[PC] == target:
            remote.unbreak(target)
            remote.unbreak(PAD_RETURN)
            print(f'Native callback reached: {target:#010x} after {tick} input polls', flush=True)
            return tick
        if registers[PC] != PAD_RETURN:
            raise ValueError(f'unexpected CPU stop: {registers[PC]:#010x}')
        # Four pressed polls followed by twelve released polls create fresh edges.
        if tick % 16 < 4:
            remote.setreg(2, registers[2] | mask)
        if tick % 600 == 0:
            print(f'Waiting for callback {target:#010x}; input poll {tick}', flush=True)
    raise TimeoutError(f'callback {target:#010x} not reached within {polls} input polls')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--port', type=int, default=int(os.environ.get('EBER_GDB_PORT', 24643)))
    parser.add_argument('--new-game', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    output = args.output or ROOT / 'work/ui/captures' / f'v{VERSION}-boot-{time.time_ns()}'
    if output.exists():
        parser.error('choose a new output directory; existing runs are retained')
    print(f'Would skip attract scenes to title callback {TITLE_SELECT:#010x}, then capture all VRAM.')
    if args.new_game:
        print(f'Would confirm default New Game and capture at name-input callback {NAME_INPUT:#010x}.')
    print('Output:', output, flush=True)
    if not args.write:
        return
    observations = {'build_label': VERSION, 'method': 'Native callbacks, GDB input, StoreImage/DrawSync VRAM capture.',
                    'rectangle': [0, 0, 1024, 512], 'stages': []}
    with Remote(args.port) as remote:
        output.mkdir(parents=True, exist_ok=False)
        remote.socket.settimeout(45)
        count = reach(remote, TITLE_SELECT, 0x800)
        raw = capture(remote, [0, 0, 1024, 512])
        vram16_png(raw, str(output / 'title-vram.png'))
        observations['stages'].append({'stage': 'title', 'callback': hex(TITLE_SELECT), 'polls': count})
        if args.new_game:
            count = reach(remote, NAME_INPUT, 0x20)
            raw = capture(remote, [0, 0, 1024, 512])
            vram16_png(raw, str(output / 'surname-vram.png'))
            observations['stages'].append({'stage': 'surname', 'callback': hex(NAME_INPUT), 'polls': count})
    observations['restoration'] = 'Scratch RAM and CPU registers verified by each capture; breakpoints cleared and CPU resumed.'
    (output / 'checks.json').write_text(json.dumps(observations, indent=2) + '\n', encoding='utf-8')
    print(output.resolve(), flush=True)


if __name__ == '__main__':
    main()
