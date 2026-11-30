"""Match glossary names used as the speaker argument of voiced dialogue."""

import argparse
import hashlib
import json
import re
import struct
from bisect import bisect_right
from collections import Counter
from pathlib import Path

from build import ARCHIVE_SHA256, GENERATED_LABEL_MAPS, function_refs, load_english
from extract_text import literals, write_json
from formats import members, script_chunks, unpack

VOICE_FIELD = re.compile(r'%[vV]:[a-zA-Z0-9]+(?:,[a-zA-Z0-9_]+)?\Z')
PUSH = b'\x28\x00'


def glossary_labels(path):
    glossary = json.loads(path.read_text(encoding='utf-8'))
    names = {}
    for row in glossary['characters']:
        given = row['jp'].split('・', 1)[0]
        label = row['label']
        if given in names or not (1 <= len(label) <= 12) or any(not 32 <= ord(ch) < 127 for ch in label):
            raise ValueError(f'invalid or duplicate speaker label for {label!r}')
        names[given] = label
    return names


def collect(archive, names, reviewed):
    if hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('unrecognized SCRIPT.ARC revision')

    translations = {}
    prior = 0
    conflicts = []
    by_label = Counter()
    for member in members(archive):
        stem = Path(member.name).stem
        data = unpack(archive[member.offset:member.offset + member.size])
        functions = function_refs(data, script_chunks(data))
        call_offsets = sorted(functions)
        slots = list(literals(data))
        for speaker, voice in zip(slots, slots[1:]):
            label = names.get(speaker.text)
            if not label or not VOICE_FIELD.fullmatch(voice.text):
                continue

            speaker_push = speaker.fixup + 4
            voice_push = voice.fixup + 4
            if (voice.offset != speaker_push + 2 or data[speaker_push:voice.offset] != PUSH
                    or data[voice_push:voice_push + 2] != PUSH):
                continue

            index = bisect_right(call_offsets, speaker.offset)
            if index == len(call_offsets):
                continue
            call = call_offsets[index]
            if functions[call] != 'message' or voice_push + 2 > call - 6:
                continue
            if (data[call - 6] != 0x29 or data[call - 1] != 0x80
                    or struct.unpack_from('<I', data, call - 5)[0] < 3):
                continue

            key = f'{stem}:{speaker.offset:05X}'
            current = reviewed.get(stem, {}).get(key)
            if current is not None:
                prior += 1
                if current != label:
                    conflicts.append({'id': key, 'reviewed': current, 'glossary': label})
                continue
            translations[key] = label
            by_label[label] += 1
    return translations, prior, conflicts, by_label


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=Path('work/source/d1/SCRIPT.ARC'))
    parser.add_argument('--glossary', type=Path, default=Path('work/glossary/english.json'))
    parser.add_argument('--directory', type=Path, default=Path('work/translation/en'))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    output = args.directory / 'speaker-labels.en.json'
    corpus, covered, conflicts, counts = collect(args.archive.read_bytes(), glossary_labels(args.glossary),
                                                 load_english(args.directory, exclude_names=GENERATED_LABEL_MAPS))
    print(json.dumps({'labels': len(corpus), 'individually_reviewed': covered,
                      'sample': dict(list(corpus.items())[:12]), 'counts_by_label': counts,
                      'reviewed_name_conflicts': conflicts}, indent=2))
    if args.write:
        if conflicts:
            raise SystemExit('resolve the reported glossary conflicts before generating labels')
        write_json(output, corpus)
