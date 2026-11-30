"""Preview or apply reviewed, exact-match fixes to English-only translation maps.

Plans contain a list of {id, before, after, reason} records. This utility never
edits working source files or generated glossary maps. Without --write it only
prints the proposed changes, including their exact boundary spaces.
"""

import argparse
import json
from pathlib import Path

GENERATED = {'speaker-labels.en.json', 'scene-labels.en.json'}


def review(directory, plan, write=False):
    maps = {}
    owners = {}
    for path in sorted(directory.glob('*.en.json')):
        if path.name in GENERATED:
            continue
        rows = json.loads(path.read_text(encoding='utf-8'))
        maps[path] = rows
        for key in rows:
            if key in owners:
                raise ValueError(f'duplicate manual ID: {key}')
            owners[key] = path
    seen = set()
    changed = set()
    for fix in plan:
        key = fix['id']
        if key in seen:
            raise ValueError(f'duplicate planned fix: {key}')
        seen.add(key)
        path = owners.get(key)
        if path is None:
            raise ValueError(f'no manual English entry for {key}')
        current = maps[path][key]
        if current == fix['after']:
            print(key, 'already applied')
            continue
        if current != fix['before']:
            raise ValueError(f'stale review for {key}: {current!r}')
        if not fix['after'] or any(not 32 <= ord(ch) < 127 for ch in fix['after']):
            raise ValueError(f'invalid English text for {key}')
        print(f'{key}: {current!r} -> {fix["after"]!r}')
        print('  ' + fix['reason'])
        maps[path][key] = fix['after']
        changed.add(path)
    if write:
        # All planned fixes have been checked before any file is written.
        for path in sorted(changed):
            path.write_text(json.dumps(maps[path], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return len(seen), len(changed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--directory', type=Path, default=Path('work/translation/en'))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    fixes, files = review(args.directory, json.loads(args.plan.read_text(encoding='utf-8')), args.write)
    print(f'{fixes} reviewed IDs; {files} files ' + ('written' if args.write else 'would change'))
