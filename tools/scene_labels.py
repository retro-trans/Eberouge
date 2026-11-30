"""Localize fixed captions assigned to the native scene window."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from build import ARCHIVE_SHA256, GENERATED_LABEL_MAPS, is_scene_caption, load_english, named_refs
from extract_text import JAPANESE, literals, write_json
from formats import members, script_chunks, unpack


def collect(archive, glossary, reviewed):
    if hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('unrecognized SCRIPT.ARC revision')
    for label in glossary.values():
        if not (1 <= len(label) <= 14) or any(not 32 <= ord(ch) < 127 for ch in label):
            raise ValueError(f'invalid scene caption length or glyphs: {label!r}')

    labels = {}
    uncovered = Counter()
    conflicts = []
    for member in members(archive):
        stem = Path(member.name).stem
        data = unpack(archive[member.offset:member.offset + member.size])
        shared = named_refs(data, script_chunks(data), b'SVAR')
        for slot in literals(data):
            if not JAPANESE.search(slot.text) or not is_scene_caption(data, slot, shared):
                continue
            source = slot.text.strip()
            if source not in glossary:
                uncovered[source] += 1
                continue
            label = glossary[source]
            key = f'{stem}:{slot.offset:05X}'
            current = reviewed.get(stem, {}).get(key)
            if current is None:
                labels[key] = label.center(14).rstrip()
            elif current.strip() != label:
                conflicts.append({'id': key, 'reviewed': current, 'glossary': label})
    return labels, uncovered, conflicts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=Path('work/source/d1/SCRIPT.ARC'))
    parser.add_argument('--glossary', type=Path, default=Path('work/glossary/scene-captions.json'))
    parser.add_argument('--directory', type=Path, default=Path('work/translation/en'))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    output = args.directory / 'scene-labels.en.json'
    glossary = json.loads(args.glossary.read_text(encoding='utf-8'))
    labels, uncovered, conflicts = collect(args.archive.read_bytes(), glossary,
                                           load_english(args.directory, exclude_names=GENERATED_LABEL_MAPS))
    print(json.dumps({'labels': len(labels), 'sample': dict(list(labels.items())[:12]),
                      'uncovered': uncovered, 'reviewed_conflicts': conflicts}, ensure_ascii=False, indent=2))
    if args.write:
        if conflicts:
            raise SystemExit('resolve the reported glossary conflicts before generating labels')
        write_json(output, labels)
