"""Inventory Mode 2 Eberouge discs and extract their Form 1 files."""

import argparse
import hashlib
import json
import struct
from pathlib import Path

SECTOR = 2352
PAYLOAD = 2048


def read_form1(stream, lba, size):
    stream.seek(lba * SECTOR)
    count = (size + PAYLOAD - 1) // PAYLOAD
    raw = stream.read(count * SECTOR)
    if len(raw) != count * SECTOR:
        raise ValueError(f'truncated extent at sector {lba}')
    parts = []
    for offset in range(0, len(raw), SECTOR):
        if raw[offset + 15] != 2 or raw[offset + 18] & 32:
            raise ValueError(f'expected Form 1 at sector {lba + offset // SECTOR}')
        parts.append(raw[offset + 24:offset + 24 + PAYLOAD])
    return b''.join(parts)[:size]


def file_table(stream):
    pvd = read_form1(stream, 16, PAYLOAD)
    if pvd[:7] != b'\x01CD001\x01':
        raise ValueError('missing ISO 9660 primary volume descriptor')

    def walk(lba, size, parent):
        directory = read_form1(stream, lba, size)
        offset = 0
        while offset < size:
            length = directory[offset]
            if not length:
                offset = (offset // PAYLOAD + 1) * PAYLOAD
                continue
            row = directory[offset:offset + length]
            offset += length
            name = row[33:33 + row[32]]
            if name in (b'\0', b'\1'):
                continue
            name = name.decode('ascii').split(';', 1)[0]
            if '/' in name or '\\' in name or name in ('', '.', '..'):
                raise ValueError(f'invalid ISO filename {name!r}')
            path = parent + name
            extent, extent_size = struct.unpack_from('<I4xI', row, 2)
            if row[25] & 2:
                yield from walk(extent, extent_size, path + '/')
            else:
                stream.seek(extent * SECTOR + 18)
                form = 2 if stream.read(1)[0] & 32 else 1
                record_sector = lba + (offset - length) // PAYLOAD
                record_offset = (offset - length) % PAYLOAD
                yield dict(path=path, lba=extent, size=extent_size, first_sector_form=form,
                           record_sector=record_sector, record_offset=record_offset)

    return list(walk(*struct.unpack_from('<I4xI', pvd, 158), ''))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bin', type=Path, nargs=2)
    parser.add_argument('--source', type=Path, default=Path('work/source'))
    parser.add_argument('--extract', action='store_true')
    args = parser.parse_args()
    inventory = []
    for number, path in enumerate(args.bin, 1):
        with path.open('rb') as stream:
            rows = file_table(stream)
            for row in rows:
                if row['path'].endswith(('.STR', '.XAM')):
                    continue
                data = read_form1(stream, row['lba'], row['size'])
                row['sha256'] = hashlib.sha256(data).hexdigest()
                if args.extract:
                    target = args.source / f'd{number}' / row['path']
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
            inventory.append(dict(disc=number, image=path.name, files=rows))
    print(json.dumps(inventory, indent=2))


if __name__ == '__main__':
    main()
