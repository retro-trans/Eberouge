"""Inspect or drive the project DuckStation over its local GDB stub."""

import argparse
import os
import socket
import struct
from pathlib import Path

PAD_RETURN = 0x80021D0C  # Immediately after the active-high PadRead return.
VM_DISPATCH = 0x8004E9F0
VM_CALL_ENTRY = 0x8004E7C0
VM_CALL_RETURN = 0x8004E7C8
VM_PREFETCH = 0x8004E9B0
VM_CONTEXT_PTR = 0x8017B888
DIALOGUE_GLYPH_STORE = 0x8001DC70
DIALOGUE_GP = 0x80069E68  # Native startup at0x8003EB54 sets gp with lui/addiu.
DIALOGUE_COLUMN = DIALOGUE_GP + 0xC1C
DIALOGUE_ROW = DIALOGUE_GP + 0xC20
DIALOGUE_QUEUE_COUNT = DIALOGUE_GP + 0xC40
DIALOGUE_QUEUE_WRITE = DIALOGUE_GP + 0xC44
DIALOGUE_QUEUE_READ = DIALOGUE_GP + 0xC48
DIALOGUE_ENQUEUE = 0x8001E250  # a0 points to a1 bytes appended to the native FIFO.
DIALOGUE_QUEUE_RESET = 0x8001E210
DIALOGUE_STATE = DIALOGUE_GP + 0xC4C
DIALOGUE_VOICE = DIALOGUE_GP + 0xC58
VM_NUMERIC_COUNT = 0x8017B88C
VM_NUMERIC_RECORDS = 0x8017B890
MENU_RESULT_DESCRIPTOR = 0x8006A4F8
PROFILE_TIMER = 0x800254C4
MESSAGE = 0x80024CBC
MONOLOGUE = 0x80024FA8
SELECT = 0x800256A0
SELECT2 = 0x800260DC
TEXT_OUT = 0x80025D6C
TITLE_SELECT = 0x80026244
NAME_INPUT = 0x80026420
DECIDE_INPUT = 0x80026494
PSYCMESS = 0x800264C0
PSYCSEL = 0x800264F0
PC = 37
BUTTONS = dict(l2=1, r2=2, l1=4, r1=8, triangle=0x10, circle=0x20, cross=0x40,
               square=0x80, select=0x100, start=0x800, up=0x1000, right=0x2000,
               down=0x4000, left=0x8000)


def integer(value):
    return int(value, 0)


class Remote:
    def __init__(self, port):
        self.socket = socket.create_connection(('127.0.0.1', port), timeout=12)
        self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.buffer = bytearray()
        self.breakpoints = set()
        self.running = False  # DuckStation pauses the core when a client connects.

    def __enter__(self):
        return self

    def __exit__(self, kind, error, traceback):
        try:
            if self.running:
                self.interrupt()
            for address in sorted(self.breakpoints):
                self.unbreak(address)
        finally:
            try:
                self.resume()
            finally:
                self.socket.close()

    def send(self, command):
        payload = command.encode('ascii')
        self.socket.sendall(b'$' + payload + b'#%02x' % (sum(payload) & 255))

    def receive(self):
        while True:
            start = self.buffer.find(b'$')
            end = self.buffer.find(b'#', start + 1) if start != -1 else -1
            if end != -1 and len(self.buffer) >= end + 3:
                payload = bytes(self.buffer[start + 1:end])
                checksum = int(self.buffer[end + 1:end + 3], 16)
                del self.buffer[:end + 3]
                if checksum != sum(payload) & 255:
                    self.socket.sendall(b'-')
                    continue
                self.socket.sendall(b'+')
                return payload.decode('ascii')
            block = self.socket.recv(4096)
            if not block:
                raise ConnectionError('DuckStation closed the GDB socket')
            self.buffer.extend(block)

    def command(self, command):
        self.send(command)
        reply = self.receive()
        if reply.startswith(('S', 'T')):
            reply = self.receive()
        return reply

    def read(self, address, size):
        data = bytearray()
        for offset in range(0, size, 0x400):
            length = min(0x400, size - offset)
            payload = self.command(f'm{address + offset:x},{length:x}')
            if len(payload) != length * 2:
                raise IOError(f'RAM read failed at {address + offset:#x}: {payload}')
            data.extend(bytes.fromhex(payload))
        return bytes(data)

    def write(self, address, data):
        for offset in range(0, len(data), 0x400):
            part = data[offset:offset + 0x400]
            reply = self.command(f'M{address + offset:x},{len(part):x}:{part.hex()}')
            if reply != 'OK':
                raise IOError(f'RAM write failed at {address + offset:#x}: {reply}')

    def regs(self):
        values = bytes.fromhex(self.command('g').replace('x', '0'))
        if len(values) < (PC + 1) * 4 or len(values) % 4:
            raise IOError('unexpected register packet')
        return struct.unpack('<' + 'I' * (len(values) // 4), values)

    def setreg(self, register, value):
        reply = self.command(f'P{register:x}={struct.pack("<I", value).hex()}')
        if reply != 'OK':
            raise IOError(f'register write failed: {reply}')

    def breakpoint(self, address):
        if self.command(f'Z0,{address:x},4') != 'OK':
            raise IOError(f'cannot set breakpoint at {address:#x}')
        self.breakpoints.add(address)

    def unbreak(self, address):
        self.command(f'z0,{address:x},4')
        self.breakpoints.discard(address)

    def run(self):
        self.running = True
        self.send('c')
        reply = self.receive()
        if not reply.startswith(('S', 'T')):
            raise IOError(f'unexpected execution reply: {reply}')
        self.running = False
        return self.regs()

    def interrupt(self):
        """Stop a continued core before restoring temporary debug state."""
        if not self.running:
            return self.regs()
        self.socket.sendall(b'\x03')
        reply = self.receive()
        if not reply.startswith(('S', 'T')):
            raise IOError(f'unexpected interrupt reply: {reply}')
        self.running = False
        return self.regs()

    def step(self):
        self.running = True
        self.send('s')
        reply = self.receive()
        if not reply.startswith(('S', 'T')):
            raise IOError(f'unexpected step reply: {reply}')
        self.running = False
        return self.regs()

    def resume(self):
        """Wait for the continue acknowledgement before closing the socket."""
        self.send('c')
        while True:
            if self.buffer:
                first = self.buffer[0]
                if first in (ord('+'), ord('-')):
                    del self.buffer[0]
                    if first == ord('-'):
                        raise IOError('continue packet was rejected')
                    self.running = True
                    return
                # Preserve a pending stop packet while consuming its framed reply.
                self.receive()
            else:
                block = self.socket.recv(4096)
                if not block:
                    raise ConnectionError('DuckStation closed before acknowledging continue')
                self.buffer.extend(block)


def press(remote, buttons, frames):
    mask = 0
    for name in buttons:
        mask |= BUTTONS[name]
    remote.breakpoint(PAD_RETURN)
    for index in range(frames + 4):
        registers = remote.run()
        if registers[PC] != PAD_RETURN:
            raise IOError(f'expected pad breakpoint, got {registers[PC]:08X}')
        if index < frames:
            remote.setreg(2, registers[2] | mask)


def trace(remote, addresses, hits):
    for address in addresses:
        remote.breakpoint(address)
    for _ in range(hits):
        regs = remote.run()
        address = regs[4]
        sample = remote.read(address, 32).hex(' ') if 0x80000000 <= address < 0x801FFFE0 else '-'
        args = ' '.join(f'{value:08X}' for value in regs[4:8])
        print(f'pc={regs[PC]:08X} ra={regs[31]:08X} args={args} data={sample}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=int(os.environ.get('EBER_GDB_PORT', 24643)))
    commands = parser.add_subparsers(dest='command', required=True)
    read = commands.add_parser('read')
    read.add_argument('address', type=integer)
    read.add_argument('size', type=integer)
    read.add_argument('output', type=Path, nargs='?')
    write = commands.add_parser('write')
    write.add_argument('address', type=integer)
    write.add_argument('data', type=bytes.fromhex)
    commands.add_parser('regs')
    commands.add_parser('vm')
    commands.add_parser('reset')
    pad = commands.add_parser('press')
    pad.add_argument('buttons', nargs='+', choices=sorted(BUTTONS))
    pad.add_argument('--frames', type=int, default=4)
    hit = commands.add_parser('trace')
    hit.add_argument('addresses', nargs='+', type=integer)
    hit.add_argument('--hits', type=int, default=8)
    args = parser.parse_args()
    with Remote(args.port) as remote:
        if args.command == 'read':
            data = remote.read(args.address, args.size)
            if args.output:
                args.output.write_bytes(data)
            else:
                print(data.hex(' '))
        elif args.command == 'write':
            remote.write(args.address, args.data)
        elif args.command == 'regs':
            print(' '.join(f'r{i}={val:08X}' for i, val in enumerate(remote.regs())))
        elif args.command == 'vm':
            address, = struct.unpack('<I', remote.read(VM_CONTEXT_PTR, 4))
            if address == 0:
                print('No current script VM context')
                return
            context = remote.read(address, 0xA4)
            for name, offset in [('code_size', 0x20), ('code', 0x28), ('pc', 0x3C), ('stack_offset', 0x7C)]:
                value, = struct.unpack_from('<I', context, offset)
                print(f'{name}={value:#010x}')
        elif args.command == 'reset':
            for address in (PAD_RETURN, VM_DISPATCH, VM_PREFETCH, VM_CALL_ENTRY, PROFILE_TIMER, MESSAGE, MONOLOGUE, SELECT, SELECT2, TEXT_OUT, TITLE_SELECT, NAME_INPUT,
                            DECIDE_INPUT, PSYCMESS, PSYCSEL):
                remote.unbreak(address)
        elif args.command == 'press':
            press(remote, args.buttons, args.frames)
        elif args.command == 'trace':
            trace(remote, args.addresses, args.hits)


if __name__ == '__main__':
    main()
