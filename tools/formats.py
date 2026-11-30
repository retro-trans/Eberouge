"""Eberouge PlayStation archive and YKLZ codecs."""

import struct
from dataclasses import dataclass


@dataclass(frozen=True)
class Member:
    name: str
    offset: int
    size: int
    table_offset: int


def members(data):
    if data[:4] != b'ARCH':
        raise ValueError('not an ARCH archive')
    alignment, count = struct.unpack_from('<HH', data, 4)
    if alignment != 2048 or 8 + 28 * count > len(data):
        raise ValueError('invalid ARCH directory')
    for index in range(count):
        table_offset = 8 + 28 * index
        name, size, _, offset = struct.unpack_from('<16sIII', data, table_offset)
        if offset % alignment or offset + size > len(data):
            raise ValueError(f'invalid ARCH extent in row {index}')
        yield Member(name.split(b'\0', 1)[0].decode('ascii'), offset, size, table_offset)


def replace_members(data, replacements):
    """Retain current extents where possible, and append texture or script overflows."""
    directory = list(members(data))
    replacements = dict(replacements)
    by_address = sorted(directory, key=lambda row: row.offset)
    limits = {current.name: following.offset for current, following in zip(by_address, by_address[1:])}
    limits[by_address[-1].name] = len(data)
    result = bytearray(data)
    for member in directory:
        if member.name not in replacements:
            continue
        replacement = replacements.pop(member.name)
        start = member.offset
        if len(replacement) > limits[member.name] - start:
            start = (len(result) + 2047) & ~2047
            result.extend(b'\0' * (start - len(result)))
        result[start:start + len(replacement)] = replacement
        struct.pack_into('<I', result, member.table_offset + 16, len(replacement))
        struct.pack_into('<I', result, member.table_offset + 24, start)
    if replacements:
        raise ValueError(f'unknown archive members {sorted(replacements)}')
    result.extend(b'\0' * (-len(result) % 2048))
    return bytes(result)


def unpack(data):
    if len(data) < 16 or data[:4] != b'YKLZ':
        raise ValueError('invalid YKLZ header')
    size, = struct.unpack_from('<I', data, 8)
    encoding = data[12:16]
    if encoding == bytes(4):
        if size != len(data) - 16:
            raise ValueError('uncompressed YKLZ size differs from its payload')
        return data[16:]
    if encoding != b'LZ00':
        raise ValueError(f'unsupported YKLZ encoding {encoding!r}')
    ring = bytearray(4096)
    ring_pos = 0xFEE
    source = 16
    output = bytearray()
    while len(output) < size:
        flags = data[source]
        source += 1
        for bit in range(8):
            if len(output) >= size:
                break
            if flags & (1 << bit):
                low, high = data[source:source + 2]
                source += 2
                address = low | ((high & 0xF0) << 4)
                length = (high & 15) + 3
                for index in range(length):
                    value = ring[(address + index) & 4095]
                    output.append(value)
                    ring[ring_pos] = value
                    ring_pos = (ring_pos + 1) & 4095
            else:
                value = data[source]
                source += 1
                output.append(value)
                ring[ring_pos] = value
                ring_pos = (ring_pos + 1) & 4095
    if len(output) != size:
        raise ValueError('YKLZ match overruns the declared size')
    return bytes(output)


def pack(data, kind):
    """Encode YKLZ using a greedy search in the 4 KiB lookback window."""
    if len(kind) != 4:
        raise ValueError('YKLZ kind must be four bytes')
    output = bytearray(b'YKLZ' + kind + struct.pack('<I', len(data)) + b'LZ00')
    positions = {}
    pos = 0
    while pos < len(data):
        flags_offset = len(output)
        output.append(0)
        for bit in range(8):
            if pos == len(data):
                break
            match_length = 0
            best = 0
            limit = min(18, len(data) - pos)
            if limit >= 3:
                candidates = positions.get(data[pos:pos + 3], ())
                for start in reversed(candidates):
                    if pos - start > 4096:
                        break
                    length = 3
                    while length < limit and data[start + length] == data[pos + length]:
                        length += 1
                    if length > match_length:
                        match_length, best = length, start
                    if length == limit:
                        break
            if match_length:
                address = (best + 0xFEE) & 4095
                output[flags_offset] |= 1 << bit
                output.extend((address & 255, (address >> 4 & 0xF0) | (match_length - 3)))
            else:
                match_length = 1
                output.append(data[pos])
            for index in range(pos, min(pos + match_length, len(data) - 2)):
                positions.setdefault(data[index:index + 3], []).append(index)
            pos += match_length
    return bytes(output)


def script_chunks(data):
    """Return (tag, payload offset, size) for SCRP container sections."""
    if data[:4] != b'SCRP' or int.from_bytes(data[4:8], 'little') != len(data) - 8:
        raise ValueError('invalid SCRP header')
    offset = 8
    while offset < len(data):
        tag = data[offset:offset + 4]
        if tag == b'TERM' and offset + 4 == len(data):
            return
        if tag not in (b'CODE', b'NVAR', b'SVAR', b'FUNC'):
            raise ValueError(f'unknown SCRP section {tag!r} at {offset:#x}')
        size, = struct.unpack_from('<I', data, offset + 4)
        if tag == b'NVAR':
            size -= 8  # Unlike the other sections, NVAR counts its header.
        offset += 8
        if size < 0 or offset + size > len(data):
            raise ValueError(f'{tag!r} overruns SCRP')
        yield tag, offset, size
        offset += size
    raise ValueError('missing SCRP terminator')
