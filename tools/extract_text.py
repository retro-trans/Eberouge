"""Extract Eberouge script string operands and inventory other text carriers."""

import argparse
import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from formats import members, script_chunks, unpack

JAPANESE = re.compile(r'[\u3000-\u30ff\u3400-\u9fff\uff01-\uff9f]')


@dataclass(frozen=True)
class Literal:
    offset: int
    text_offset: int
    length: int
    fixup: int
    text: str


def literals(data):
    """Read length-tagged strings followed by their typed CODE reference."""
    tag, header, code_size = next(script_chunks(data))
    if tag != b'CODE' or code_size < 6:
        raise ValueError('missing CODE header')
    base = header + 6
    end = header + code_size
    for match in re.finditer(b'\x10', data[base:end]):
        offset = base + match.start()
        text_offset = offset + 3
        size = int.from_bytes(data[offset + 1:text_offset], 'little')
        fixup = text_offset + size
        if size < 1 or fixup + 6 > end or data[fixup - 1:fixup + 1] != b'\0\x22':
            continue
        if int.from_bytes(data[fixup + 2:fixup + 6], 'little') != text_offset - base:
            continue
        encoded = data[text_offset:fixup - 1]
        if b'\0' in encoded:
            continue
        try:
            decoded = encoded.decode('cp932')
        except UnicodeDecodeError as error:
            raise ValueError(f'invalid CP932 at CODE offset {offset:#x}') from error
        yield Literal(offset, text_offset, size - 1, fixup + 2, decoded)


def rows(data, name):
    for literal in literals(data):
        if JAPANESE.search(literal.text):
            yield dict(id=f'{name}:{literal.offset:05X}', offset=literal.offset,
                       bytes=literal.length, jp=literal.text, en='')


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def extract(source, output, write):
    archive = (source / 'd1/SCRIPT.ARC').read_bytes()
    if archive != (source / 'd2/SCRIPT.ARC').read_bytes():
        raise ValueError('disc script archives differ')
    counts = {}
    sections = Counter()
    kinds = Counter()
    unique = set()
    for member in members(archive):
        compressed = archive[member.offset:member.offset + member.size]
        raw = unpack(compressed)
        sections.update(tag.decode('ascii') for tag, _, _ in script_chunks(raw))
        stem = Path(member.name).stem
        entries = list(rows(raw, stem))
        counts[member.name] = len(entries)
        unique.update(entry['jp'] for entry in entries)
        if write and entries:
            target = output / f'{stem}.working.json'
            if target.exists():
                old = json.loads(target.read_text(encoding='utf-8'))
                prior = {row['id']: row for row in old}
                if {row['id']: row['jp'] for row in old} != {row['id']: row['jp'] for row in entries}:
                    raise ValueError(f'working copy does not match current sources: {target}')
                for row in entries:
                    row['en'] = prior[row['id']]['en']
            write_json(target, entries)
    for path in sorted((source / 'd1').glob('*.ARC')):
        data = path.read_bytes()
        for member in members(data):
            kinds[f'{path.name}/{Path(member.name).suffix}'] += 1
    summary = dict(archive_sha256=hashlib.sha256(archive).hexdigest(), scripts=len(counts),
                   scripts_with_text=sum(bool(n) for n in counts.values()), literals=sum(counts.values()),
                   exact_unique_literals=len(unique), sections=dict(sections),
                   archive_member_types=dict(kinds), per_script=counts)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('work/source'))
    parser.add_argument('--output', type=Path, default=Path('work/translation/en'))
    parser.add_argument('--write', action='store_true', help='create corpus files from the source archives')
    args = parser.parse_args()
    print(json.dumps(extract(args.source, args.output, args.write), indent=2))
