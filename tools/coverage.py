"""Measure exact build coverage against the local extracted script rows."""

import argparse
import json
from pathlib import Path

from build import VERSION, load_english
from extract_text import write_json
from preserved_operands import ROOT, for_source, records


def count_coverage(directory, source_directory=None):
    english = load_english(directory)
    totals = {'source': 0, 'english': 0, 'remaining': 0, 'preserved_technical': 0, 'unresolved': 0}
    unaccounted = set(records())
    scripts = {}
    for path in sorted((source_directory or directory).glob('*.working.json')):
        name = path.name.split('.')[0]
        rows = json.loads(path.read_text(encoding='utf-8'))
        source = {row['id'] for row in rows}
        known = set(english.pop(name, {}))
        if len(source) != len(rows) or known - source:
            raise ValueError(f'ID mismatch in {name}: {sorted(known - source)[:5]}')
        technical = {key for key in records() if key.split(':')[0] == name}
        if technical:
            raw_path = ROOT / 'work/source/scripts' / (name + '._SP')
            if raw_path.exists():
                raw = raw_path.read_bytes()
            else:
                # A fresh documented extraction has SCRIPT.ARC and working
                # rows, without the private per-program diagnostic files.
                from formats import members, unpack
                archive = (ROOT / 'work/source/d1/SCRIPT.ARC').read_bytes()
                member = next(item for item in members(archive) if item.name == name + '._SP')
                raw = unpack(archive[member.offset:member.offset + member.size])
            for_source(raw, name)
            if technical - source or technical & known:
                raise ValueError('preserved-data coverage conflict in ' + name)
            unaccounted -= technical
        stats = {'source': len(source), 'english': len(known), 'remaining': len(source - known),
                 'preserved_technical': len(technical), 'unresolved': len(source - known - technical)}
        scripts[name] = stats
        for field, value in stats.items():
            totals[field] += value
    if english:
        raise ValueError(f'English scripts without extracted sources: {sorted(english)}')
    if unaccounted:
        raise ValueError('preserved technical data has no source inventory: ' + str(sorted(unaccounted)))
    return {'build': VERSION, 'totals': totals,
            'completed_scripts': sum(not data['remaining'] for data in scripts.values()),
            'resolved_scripts': sum(not data['unresolved'] for data in scripts.values()),
            'scripts_with_english': sum(bool(data['english']) for data in scripts.values()),
            'scripts': scripts}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=Path('work/translation/en'))
    parser.add_argument('--source-directory', type=Path,
                        help='source working rows when validating an isolated English candidate')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    coverage = count_coverage(args.directory, args.source_directory)
    print(json.dumps({key: val for key, val in coverage.items() if key != 'scripts'}, indent=2))
    if args.output:
        write_json(args.output, coverage)
