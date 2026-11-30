"""Preview removal of older full test images after validating their patch archives."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from retain_builds import ARCHIVE, OUTPUT, VERSION, bounded, digest, version


def checked_bundle(path, number, verify_images, folder=OUTPUT):
    with ZipFile(path) as bundle:
        assert bundle.testzip() is None
        checks = json.loads(bundle.read('patches/checksums.json'))
        assert {row['disc'] for row in checks} == {1, 2}
        for row in checks:
            disc = row['disc']
            patch = bundle.read(f'patches/Eberouge-v{number}-disc{disc}.xdelta')
            assert hashlib.sha256(patch).hexdigest() == row['patch_sha256']
            image = bounded(folder / f'Eberouge (En) v{number} (Disc {disc}).bin')
            cue = bounded(image.with_suffix('.cue'))
            assert image.is_file()
            assert cue.read_bytes() == bundle.read('patches/' + cue.name), cue
            if verify_images:
                assert digest(image) == row['patched_sha256'], image


def plan(verify_images=True):
    latest = bounded(OUTPUT / f'Eberouge_v{VERSION}.zip')
    checked_bundle(latest, VERSION, verify_images)
    locations = {}
    prefix = 'Eberouge (En) v'
    for image in OUTPUT.rglob(prefix + '*.bin'):
        image = bounded(image)
        number = image.name[len(prefix):].split(' (Disc ')[0]
        assert version(number) <= version(VERSION)
        if number != VERSION:
            assert number not in locations or locations[number] == image.parent, 'duplicate full version folders'
            locations[number] = image.parent
        else:
            assert image.parent == OUTPUT.resolve(), 'latest images must be in output root'
    moves, removals = [], []
    for number in sorted(locations, key=version):
        folder = locations[number]
        loose = bounded(OUTPUT / f'Eberouge_v{number}.zip')
        saved = bounded(ARCHIVE / ('v' + number.replace('.', '')) / loose.name)
        assert loose.exists() != saved.exists(), 'need exactly one older archive'
        checked_bundle(loose if loose.exists() else saved, number, verify_images, folder)
        if loose.exists():
            moves.append((loose, saved))
        for disc in (1, 2):
            image = bounded(folder / f'Eberouge (En) v{number} (Disc {disc}).bin')
            removals.extend((image, bounded(image.with_suffix('.cue'))))
    return moves, removals


def main():
    global VERSION
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default=VERSION, help='explicit latest local checkpoint; default main compiler version')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if len(args.version.split('.')) != 3 or version(args.version)[0] != 0:
        parser.error('expected a0.x.y version')
    VERSION=args.version
    moves, removals = plan(verify_images=args.write)
    if not args.write:
        print('Preview validates archives, patch hashes and CUEs. Image hashes are checked before any --write removal.')
    for source, target in moves:
        print('Archive', source, '->', target)
    for path in removals:
        print('Remove verified older full image/CUE:', path)
    if args.write:
        for source, target in moves:
            assert bounded(source) == source and bounded(target) == target
            assert not target.exists()
            target.parent.mkdir(parents=True, exist_ok=True)
            source.replace(target)
        for path in removals:
            assert bounded(path) == path
            path.unlink()
        print('Latest full images and original discs preserved.')


if __name__ == '__main__':
    main()
