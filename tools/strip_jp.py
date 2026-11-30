"""Export edited working rows to an English-only stable-ID JSON map."""

import argparse
import json
from pathlib import Path

from extract_text import write_json


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if not args.output.name.endswith('.en.json'):
        parser.error('output filename must end in .en.json')
    rows = json.loads(args.input.read_text(encoding='utf-8'))
    english = {row['id']: row['en'] for row in rows if row['en']}
    if any(not text.isascii() for text in english.values()):
        parser.error('translations must use the current build’s printable ASCII encoding')
    print(f'{len(english)} of {len(rows)} rows have English text')
    for key, text in list(english.items())[:3]:
        print(key, text)
    if args.write:
        write_json(args.output, english)
