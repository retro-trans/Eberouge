"""Enter the original profile demo through START's guarded debug branch.

For a fresh muted project boot only. Default previews without connecting. Debug
scene control changes one native menu result and redirects the subsequent exec
argument to START's existing l_demo2 literal. No script bytes or saves are edited.
"""

import argparse
import json
import os
import struct
from pathlib import Path

from boot_smoke import reach
from build import function_refs
from debug import (PAD_RETURN, PC, TITLE_SELECT, VM_CALL_ENTRY as CALL_ENTRY,
                   VM_CALL_RETURN as CALL_RETURN, VM_CONTEXT_PTR, Remote)
from extract_text import literals
from formats import members, script_chunks, unpack

ROOT = Path(__file__).resolve().parents[1]
DEBUG_CHOICE = 99
VM_PREFETCH = 0x8004E9B0


def group_parameters(group):
    archive = (ROOT/'work/source/d1/SCRIPT.ARC').read_bytes()
    member = next(m for m in members(archive) if m.name == 'L_DEMO2._SP')
    source = unpack(archive[member.offset:member.offset+member.size])
    chunks = list(script_chunks(source))
    base = chunks[0][1]+6
    table = b'\x15\0\x03'+struct.pack('<6I',0,0xB0,1,0xC8E,2,0x1AD6)
    if table not in source:
        raise ValueError('original profile group switch differs')
    playcd = next(o for o,f in function_refs(source,chunks).items() if f=='playcd')
    if source[playcd+4:playcd+12] != b'\x2a\0\x31\x0f\x0c\0\0\0':
        raise ValueError('post-music stack cleanup differs')
    marker = next(l for l in literals(source) if l.text=='ldbg16')
    return dict(group=group, source_pc=playcd+12-base,
                target_pc=(0xB0,0xC8E,0x1AD6)[group], code_size=chunks[0][2]-6,
                marker_offset=marker.text_offset-base)


def select_group(remote, group):
    """Choose an original switch case after music setup and stack cleanup."""
    spec = group_parameters(group)
    remote.breakpoint(VM_PREFETCH)
    for _ in range(2000):
        registers = remote.run()
        if registers[PC] != VM_PREFETCH:
            raise ValueError('unexpected stop while selecting demo group')
        context = registers[4]
        if not 0x80000000 <= context < 0x801FFF80:
            continue
        data = remote.read(context,0x80)
        size, = struct.unpack_from('<I',data,0x20)
        code, = struct.unpack_from('<I',data,0x28)
        pc, = struct.unpack_from('<I',data,0x3C)
        if size != spec['code_size'] or pc != spec['source_pc']:
            continue
        if (not 0x80000000 <= code < code+size <= 0x80200000
                or remote.read(code+spec['marker_offset'],7).lower()!=b'ldbg16\0'):
            raise ValueError('child-script marker/range guard failed')
        remote.write(context+0x3C,struct.pack('<I',spec['target_pc']))
        remote.unbreak(VM_PREFETCH)
        print('Selected original profile group%d at native VM prefetch.'%group,flush=True)
        return dict(method='VM PC moved from post-music cleanup to an original profile switch case before opcode fetch.',
                    group=group, source_pc=hex(pc), target_pc=hex(spec['target_pc']), context=hex(context),
                    limitation='Controlled scene preview; music setup retained, group-selection condition bypassed. No bytecode or save edits.')
    raise TimeoutError('initialized child-script entry not reached')


def enter_demo(remote, compiled_start=None):
    archive = (ROOT/'work/source/d1/SCRIPT.ARC').read_bytes()
    member = next(m for m in members(archive) if m.name == 'START._SP')
    source = unpack(archive[member.offset:member.offset+member.size])
    chunks = list(script_chunks(source))
    base = chunks[0][1]+6
    functions = function_refs(source, chunks)
    # Original switch table:1 New Game,2 Load,3 Memories,99 Debug.
    if b'\x15\x00\x04'+struct.pack('<8I',1,0x3D2,2,0x419,3,0x454,99,0x47D) not in source:
        raise ValueError('original title switch table differs; scene control refused')
    literal = next(l for l in literals(source) if l.text == 'l_demo2')
    marker_offset = literal.text_offset-base
    expected_size = 0x900
    if compiled_start is not None:
        compiled_chunks = list(script_chunks(compiled_start))
        assert compiled_chunks[0][1]+6 == base
        expected_size = compiled_chunks[0][2]-6
        marker_offset = struct.unpack_from('<I',compiled_start,literal.fixup)[0]
        assert compiled_start[base+marker_offset:base+marker_offset+8].lower() == b'l_demo2\0'
    def context():
        pointer, = struct.unpack('<I', remote.read(VM_CONTEXT_PTR, 4))
        data = remote.read(pointer, 0x80)
        size, stack_size, code = struct.unpack_from('<III', data, 0x20)
        pc, = struct.unpack_from('<I', data, 0x3C)
        stack, = struct.unpack_from('<I', data, 0x7C)
        if size != expected_size or remote.read(code+marker_offset, 8).lower() != b'l_demo2\0':
            raise ValueError('not the expected START context; scene control refused')
        return code, pc, stack, stack_size
    polls = reach(remote, TITLE_SELECT, 0x800)
    registers = remote.regs()
    code, pc, stack, stack_size = context()
    if (registers[4] != 1 or registers[31] != CALL_RETURN
            or functions.get(pc+base-4) != 'seltitle'
            or registers[6] != code+stack
            or not expected_size <= stack < expected_size+stack_size):
        raise ValueError('title callback ABI/stack guard failed; no writes: '+str(dict(
            a0=hex(registers[4]),a1=hex(registers[5]),a2=hex(registers[6]),ra=hex(registers[31]),
            code=hex(code),pc=hex(pc),function=functions.get(pc+base-4),stack=hex(stack),stack_size=hex(stack_size))))
    result_pointer = registers[6]
    previous, = struct.unpack('<I', remote.read(result_pointer, 4))
    # Emulate one selected integer result, preserving the native callback ABI.
    remote.write(result_pointer, struct.pack('<I', DEBUG_CHOICE))
    remote.setreg(2, 1)
    remote.setreg(PC, registers[31])
    remote.breakpoint(CALL_ENTRY)
    remote.breakpoint(PAD_RETURN)
    ticks = 0
    omitted_setup = []
    for _ in range(10000):
        registers = remote.run()
        if registers[PC] == PAD_RETURN:
            if ticks % 16 < 4:
                remote.setreg(2, registers[2] | 0x20)
            ticks += 1
            continue
        if registers[PC] != CALL_ENTRY:
            raise ValueError('unexpected stop while entering demo')
        code, pc, stack, stack_size = context()
        function = functions.get(pc+base-4)
        if function in ('messopen', 'monologue0'):
            # The debug menu owns a dialogue window which the normal attract
            # path never opens. Omit its setup/prompt so it cannot cover cards.
            result = registers[18]  # S2, the output slot passed by jalr's delay slot.
            if result != code+stack or not expected_size <= stack < expected_size+stack_size:
                raise ValueError('debug setup result slot outside native stack')
            remote.write(result, struct.pack('<I',0))
            remote.setreg(2,1)
            remote.setreg(PC,CALL_RETURN)
            omitted_setup.append(function)
            continue
        if function not in ('exec', 'chain'):
            continue
        if not 1 <= registers[4] <= 16 or not 0x80000000 <= registers[5] < 0x801FFFC0:
            raise ValueError('invalid exec argument vector')
        argument, = struct.unpack('<I', remote.read(registers[5], 4))
        name = remote.read(argument, 16).split(b'\0',1)[0]
        if function != 'exec' or name.lower() != b'debug':
            raise ValueError('debug choice reached unexpected %s %r' % (function,name))
        remote.write(registers[5], struct.pack('<I', code+marker_offset))
        remote.unbreak(CALL_ENTRY)
        remote.unbreak(PAD_RETURN)
        print('Original START debug exec redirected to l_demo2.', flush=True)
        return dict(method='Native title result99 from original switch table; debug exec redirected to existing l_demo2 literal.',
                    title_polls=polls, result_pointer=hex(result_pointer), prior_stack_word=previous,
                    omitted_debug_setup=omitted_setup,
                    exec_vector=hex(registers[5]), target=hex(code+marker_offset),
                    limitation='Debug scene preview, not an uninterrupted attract-loop test. Script bytes and save data unchanged.')
    raise TimeoutError('debug exec not reached')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=int(os.environ.get('EBER_GDB_PORT',24643)))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    print('Would reach native title, emulate original debug choice99, and redirect only its exec argument to l_demo2.')
    if args.write:
        with Remote(args.port) as remote:
            remote.socket.settimeout(45)
            print(json.dumps(enter_demo(remote),indent=2))


if __name__ == '__main__':
    main()
