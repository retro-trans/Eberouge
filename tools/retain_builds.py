"""Preview pruning obsolete verified patch versions; --write removes only planned files.

Run after the newest bundle has passed reconstruction and packaging. Original
images and the latest full test images are never candidates for removal.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from build import VERSION

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/'work/output'
ARCHIVE = ROOT/'work/source/patches'
PATTERN = re.compile(r'Eberouge_v(0\.\d+\.\d+)\.zip')


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024), b''):
            value.update(chunk)
    return value.hexdigest()


def version(value):
    return tuple(map(int, value.split('.')))


def bounded(path):
    resolved = path.resolve()
    for parent in (OUTPUT.resolve(), ARCHIVE.resolve()):
        try:
            resolved.relative_to(parent)
            return resolved
        except ValueError:
            pass
    raise ValueError('retention target outside output/archive: '+str(path))


def plan(keep, verify_images=True):
    bundles = list(OUTPUT.glob('Eberouge_v*.zip'))+list(ARCHIVE.rglob('Eberouge_v*.zip'))
    inventory = {}
    for path in bundles:
        match = PATTERN.fullmatch(path.name)
        if not match:
            raise ValueError('unrecognized version bundle: '+str(path))
        number = match.group(1)
        if number in inventory:
            raise ValueError('duplicate retained version: '+number)
        inventory[number] = bounded(path)
    numbers = sorted(inventory, key=version)
    if not numbers or numbers[-1] != VERSION:
        raise ValueError('newest packaged version must match build.VERSION')
    latest = OUTPUT/('Eberouge_v'+VERSION+'.zip')
    if inventory[VERSION] != latest.resolve():
        raise ValueError('latest bundle is not in output')
    obsolete = numbers[:-keep]
    if not obsolete:
        return numbers, []
    # A newly produced bundle must be valid before any historical version is pruned.
    with ZipFile(latest) as bundle:
        assert bundle.testzip() is None
        review = json.loads(bundle.read('docs/reviews/v'+VERSION+'.json'))
        assert review['validation']['vcdiff_reconstruction'] != 'Pending.'
        checks = json.loads(bundle.read('patches/checksums.json'))
        assert {r['disc'] for r in checks} == {1,2}
        for row in checks:
            image = OUTPUT/('Eberouge (En) v%s (Disc %d).bin'%(VERSION,row['disc']))
            assert image.is_file(), image
            if verify_images:
                assert digest(image) == row['patched_sha256'], image
            data = bundle.read('patches/Eberouge-v%s-disc%d.xdelta'%(VERSION,row['disc']))
            assert hashlib.sha256(data).hexdigest() == row['patch_sha256']
    removals = []
    for number in obsolete:
        old = inventory[number]
        # Validate the old archive and any loose duplicates before deleting either.
        with ZipFile(old) as bundle:
            assert bundle.testzip() is None
            for disc in (1,2):
                for name in ('Eberouge-v%s-disc%d.xdelta'%(number,disc),
                             'Eberouge (En) v%s (Disc %d).cue'%(number,disc)):
                    loose = old.parent/name
                    bundled = bundle.read('patches/'+name)
                    if loose.exists():
                        assert loose.read_bytes() == bundled, loose
                        removals.append(bounded(loose))
            checksum = old.parent/'checksums.json'
            if checksum.exists() and checksum.read_bytes() == bundle.read('patches/checksums.json'):
                removals.append(bounded(checksum))
        removals.append(old)
    assert len(removals) == len(set(removals))
    return numbers[ len(obsolete): ], removals


def main():
    global VERSION
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default=VERSION, help='explicit latest local test checkpoint; default main compiler version')
    parser.add_argument('--keep', type=int, default=10, choices=range(1,11))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if not PATTERN.fullmatch('Eberouge_v'+args.version+'.zip'):
        parser.error('expected a0.x.y version')
    VERSION=args.version
    retained, removals = plan(args.keep, verify_images=args.write)
    if not args.write:
        print('Preview validates archives and patch hashes. Current image hashes are checked before any --write removal.')
    print('Retain versions:', ', '.join(retained))
    print('Planned removals:', len(removals))
    for path in removals:
        print(' ', path)
    if args.write:
        for path in removals:
            assert bounded(path) == path
            path.unlink()
        print('Removed only the listed obsolete patch artifacts; original and current images preserved.')


if __name__ == '__main__':
    main()
