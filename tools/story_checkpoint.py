"""Preview/prepare frozen reviewed story maps, then integrate a checked candidate.

Every mutation requires --write. Existing manual approvals keep their own files;
generated labels are removed only when replaced by the same reviewed value.
"""
import argparse
import hashlib
import json
from pathlib import Path

from build import GENERATED_LABEL_MAPS, load_english
from extract_text import literals
from preserved_operands import POLICY, for_source as preserved_for_source, review_paths

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / 'work/translation/en'
STAGING = ROOT / 'work/source'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bounded(path):
    path = path.resolve()
    path.relative_to(STAGING.resolve())
    return path


def main_hashes():
    return {path.name: sha(path) for path in MAIN.glob('*.en.json')}


def prepare(args):
    author, peer, candidate = map(bounded, (args.author, args.peer, args.candidate))
    inventory = read(author / 'inventory.json')
    programs = list(inventory['programs'])
    missing = [name for name in programs if not (author / (name + '-READY.json')).exists()
               or not (peer / (name + '-peer-review.json')).exists()]
    if missing:
        raise SystemExit('Awaiting complete frozen author/peer review: ' + ', '.join(missing))
    files, flat, evidence, preserved = {}, {}, {}, {}
    for program in programs:
        ready_path = author / (program + '-READY.json')
        review_path = author / (program + '-review.json')
        peer_path = peer / (program + '-peer-review.json')
        ready, review = read(ready_path), read(peer_path)
        raw_path = ROOT / 'work/source/scripts' / (program + '._SP')
        assert sha(ready_path) == review['author_READY_sha256'], program
        assert sha(review_path) == ready['review_sha256'], program
        assert sha(author / 'approved-baseline.json') == ready['baseline_sha256']
        assert sha(raw_path) == ready['source_sha256'] == review['source_sha256'], program
        assert ready['english_map_sha256'] == review['frozen_map_sha256'], program
        rows = read(MAIN / (program + '.working.json'))
        raw = raw_path.read_bytes()
        technical = preserved_for_source(raw, program)
        if technical:
            assert ready.get('preserved_technical_ids') == sorted(technical), program
            assert review.get('preserved_technical_ids') == sorted(technical), program
            preserved.update(technical)
        slots = {slot.offset: slot for slot in literals(raw)}
        for row in rows:
            assert slots[row['offset']].text == row['jp']
            assert slots[row['offset']].length == row['bytes']
        positions = {row['id']: index for index, row in enumerate(rows)}
        ids = set()
        for name, digest in ready['english_map_sha256'].items():
            assert sha(author / name) == digest, name
            values = read(author / name)
            assert 1 <= len(values) <= 80
            assert all(v and all(32 <= ord(c) < 127 for c in v) for v in values.values())
            order = [positions[key] for key in values]
            assert order[-1] - order[0] < 80, name
            expected_order = [index for index in range(order[0], order[-1] + 1)
                              if rows[index]['id'] not in technical]
            assert order == expected_order, name
            assert not flat.keys() & values.keys()
            assert name not in files
            files[name] = values
            flat.update(values)
            ids.update(values)
        assert ids == set(positions) - technical.keys(), program
        for path in (ready_path, review_path, peer_path, raw_path):
            evidence[str(path.relative_to(ROOT))] = sha(path)
    assert len(flat) + len(preserved) == args.source_rows
    if preserved:
        evidence[str(POLICY.relative_to(ROOT))] = sha(POLICY)
        for source_review in review_paths():
            evidence[str(source_review.relative_to(ROOT))] = sha(source_review)
    fixes_path = peer / args.fixes
    fixes = read(fixes_path)
    evidence[str(fixes_path.relative_to(ROOT))] = sha(fixes_path)
    approvals, approval_files = {}, {}
    for path in author.glob('*author-peer-approval*.json'):
        items = read(path)['decisions']
        decisions = {item['id']: item for item in items}
        assert len(decisions) == len(items), 'duplicate author decision within approval file'
        assert not approvals.keys() & decisions.keys(), 'duplicate author decision'
        approvals.update(decisions)
        approval_files.update({key: path for key in decisions})
        evidence[str(path.relative_to(ROOT))] = sha(path)
    owners = {key: name for name, values in files.items() for key in values}
    for fix in fixes:
        decision = approvals[fix['id']]
        assert decision['decision'] == 'Approved'
        if 'author_approval_sha256' in fix:
            assert sha(approval_files[fix['id']]) == fix['author_approval_sha256']
        raw_path = ROOT / 'work/source/scripts' / (fix['id'].split(':')[0] + '._SP')
        for record in (fix, decision):
            if 'source_sha256' in record:
                assert sha(raw_path) == record['source_sha256']
        assert all(decision[key] == fix[key] for key in ('before', 'after'))
        assert flat[fix['id']] == fix['before']
        assert fix['after'] and all(32 <= ord(c) < 127 for c in fix['after'])
        flat[fix['id']] = files[owners[fix['id']]][fix['id']] = fix['after']
    current = load_english(MAIN)
    manual = load_english(MAIN, exclude_names=GENERATED_LABEL_MAPS)
    assert sum(map(len, current.values())) == args.baseline
    retained = 0
    manual_retained = {}
    for program in programs:
        for key, value in current.get(program, {}).items():
            assert flat[key] == value, 'Changed retained approval: ' + key
            retained += 1
        for key, value in manual.get(program, {}).items():
            assert flat[key] == value
            manual_retained[key] = value
            del files[owners[key]][key]
    assert len(flat) - retained == args.new_rows
    files = {name: values for name, values in files.items() if values}
    receipt = dict(programs=programs, source_rows=len(flat) + len(preserved),
                   translated_rows=len(flat), preserved_technical=preserved, retained_rows=retained,
                   new_rows=args.new_rows, baseline=args.baseline,
                   expected_total=args.baseline + args.new_rows,
                   generated_labels_to_remove=retained - len(manual_retained),
                   preserved_manual=manual_retained, applied_fixes=fixes,
                   evidence_hashes=evidence, main_hashes=main_hashes())
    print(f'{len(programs)} programs;{len(flat) + len(preserved)} source;{len(preserved)} preserved technical;{retained} retained;{args.new_rows} new.')
    for fix in fixes:
        print(fix['id'], repr(fix['before']), '->', repr(fix['after']))
    for name, values in list(files.items())[:2]:
        print(name, list(values.items())[:2])
    if args.write:
        assert not candidate.exists(), 'preserve existing candidate snapshots'
        candidate.mkdir(parents=True)
        for name, values in files.items():
            (candidate / name).write_text(json.dumps(values, indent=2) + '\n', encoding='utf-8')
        receipt['candidate_hashes'] = {name: sha(candidate / name) for name in files}
        (candidate / 'preparation.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')


def integrate(args):
    candidate = bounded(args.candidate)
    receipt = read(candidate / 'preparation.json')
    assert main_hashes() == receipt['main_hashes'], 'main changed; reconcile before integration'
    for name, digest in receipt['evidence_hashes'].items():
        assert sha(ROOT / name) == digest, name
    changes, flat = {}, {}
    for name, digest in receipt['candidate_hashes'].items():
        path = candidate / name
        assert sha(path) == digest
        assert not (MAIN / name).exists()
        values = read(path)
        assert not flat.keys() & values.keys()
        flat.update(values)
        changes[MAIN / name] = path.read_bytes()
    removed = 0
    for name in GENERATED_LABEL_MAPS:
        path = MAIN / name
        values = read(path)
        for key in list(values):
            if key in flat:
                assert flat[key] == values[key]
                del values[key]
                removed += 1
        changes[path] = (json.dumps(values, indent=2) + '\n').encode('utf-8')
    assert removed == receipt['generated_labels_to_remove']
    print(f'Import {len(receipt["programs"])} programs; remove {removed} identical generated labels.')
    print('Expected English total:', receipt['expected_total'])
    if args.write:
        original = {path: path.read_bytes() if path.exists() else None for path in changes}
        try:
            for path, data in changes.items():
                path.write_bytes(data)
            current = load_english(MAIN)
            assert sum(map(len, current.values())) == receipt['expected_total']
            for key, value in receipt['preserved_manual'].items():
                assert current[key.split(':')[0]][key] == value
        except BaseException:
            for path, data in original.items():
                if data is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(data)
            raise
        (candidate / 'integration.json').write_text(json.dumps(dict(
            status='Integrated; build and rendered verification pending.',
            english=receipt['expected_total'], new_rows=receipt['new_rows'],
            source_rows=receipt['source_rows'], programs=receipt['programs']
        ), indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('prepare')
    create.add_argument('--author', type=Path, required=True)
    create.add_argument('--peer', type=Path, required=True)
    create.add_argument('--candidate', type=Path, required=True)
    create.add_argument('--baseline', type=int, required=True)
    create.add_argument('--source-rows', type=int, required=True)
    create.add_argument('--new-rows', type=int, required=True)
    create.add_argument('--fixes', default='peer-ferdene-fixes.json')
    create.add_argument('--write', action='store_true')
    apply = commands.add_parser('integrate')
    apply.add_argument('--candidate', type=Path, required=True)
    apply.add_argument('--write', action='store_true')
    args = parser.parse_args()
    (prepare if args.command == 'prepare' else integrate)(args)


if __name__ == '__main__':
    main()
