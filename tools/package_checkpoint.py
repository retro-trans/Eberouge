"""Preview or package a locally verified checkpoint as reconstructing VCDIFF patches."""
import argparse
import hashlib
import json
import mmap
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from build import VERSION
from vcdiff import apply, make

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'work/output'

def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()

class CompareSink:
    def __init__(self, expected):
        self.expected = expected
        self.position = 0

    def write(self, data):
        end = self.position + len(data)
        if data != self.expected[self.position:end]:
            raise ValueError('patch reconstruction differs from the image')
        self.position = end
        return len(data)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default=VERSION)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--image-dir', type=Path, default=OUTPUT)
    args = parser.parse_args()
    if not re.fullmatch(r'0\.\d+\.\d+', args.version):
        parser.error('expected a0.x.y version')
    current = args.version == VERSION
    destination = OUTPUT if current else ROOT / 'work/source/patches' / ('v' + args.version.replace('.', ''))
    bundle = destination / ('Eberouge_v' + args.version + '.zip')
    images = [args.image_dir / f'Eberouge (En) v{args.version} (Disc {disc}).bin' for disc in (1, 2)]
    assert all(path.exists() and path.with_suffix('.cue').exists() for path in images)
    print('Bundle', bundle)
    print('Compare every reconstructed byte for both discs before saving the bundle.')
    if current:
        print('After both comparisons pass, record reconstruction in review and current pending packaging notes.')
    if not args.write:
        return
    assert not bundle.exists(), 'preserve existing checkpoint bundles'
    destination.mkdir(parents=True, exist_ok=True)
    temporary = bundle.with_suffix('.zip.part')
    checks = []
    with ZipFile(temporary, 'w', ZIP_DEFLATED, compresslevel=7) as archive:
        for disc, image in enumerate(images, 1):
            original = ROOT / f'Eberouge (Japan) (Disc {disc}).bin'
            with original.open('rb') as source_file, image.open('rb') as target_file:
                with mmap.mmap(source_file.fileno(), 0, access=mmap.ACCESS_READ) as source:
                    with mmap.mmap(target_file.fileno(), 0, access=mmap.ACCESS_READ) as target:
                        patch = make(source, target)
                        sink = CompareSink(target)
                        assert apply(source, patch, sink) == len(target) == sink.position
            archive.writestr(f'patches/Eberouge-v{args.version}-disc{disc}.xdelta', patch)
            archive.write(image.with_suffix('.cue'), 'patches/' + image.with_suffix('.cue').name)
            checks.append(dict(disc=disc, original_sha256=digest(original), patched_sha256=digest(image),
                               patch_sha256=hashlib.sha256(patch).hexdigest()))
            print('Disc', disc, 'exact reconstruction passed', flush=True)
        archive.writestr('patches/checksums.json', json.dumps(checks, indent=2) + '\n')
        if current:
            review_path = ROOT / f'docs/reviews/v{VERSION}.json'
            review = json.loads(review_path.read_text(encoding='utf-8'))
            review.setdefault('validation', {}).update(
                vcdiff_reconstruction='Both patches reconstruct every byte of the final images.', image_checksums=checks)
            review['status'] = 'Reviewed local checkpoint; both images and reconstruction verified. Remaining gameplay checks are recorded below.'
            review_path.write_text(json.dumps(review, indent=2) + '\n', encoding='utf-8')
            for name in ('CHANGELOG.md','docs/translation_goal.md'):
                path=ROOT/name
                prose=path.read_text(encoding='utf-8')
                heading='## '+VERSION
                start=prose.index(heading)
                end=prose.find('\n## ',start+len(heading))
                if end<0:end=len(prose)
                section=prose[start:end].replace('Packaging is pending.',
                    'Both packaged patches reconstruct every byte of the verified images.')
                path.write_text(prose[:start]+section+prose[end:],encoding='utf-8')
            files = [ROOT / name for name in ('README.md', 'CHANGELOG.md', 'requirements.txt', 'AGENTS.md', 'BASE_RULES.md', 'debug_tools_guide.md')]
            files += [path for folder in ('docs', 'tools', 'work/glossary') for path in (ROOT / folder).rglob('*')
                      if path.is_file() and path.suffix in ('.py', '.ps1', '.ini', '.md', '.json', '.txt')]
            files += list((ROOT / 'work/translation/en').glob('*.en.json'))
            files += list((ROOT / 'work/translation/en/ui').glob('*.json'))
            files += list((ROOT / 'work/ui').glob('*.json'))
            capture_prefix = 'v' + VERSION.replace('.', '') + '-*/*'
            files += [path for path in (ROOT / 'work/ui/captures').glob(capture_prefix) if path.suffix in ('.png', '.json')]
            for path in sorted(set(files)):
                assert not path.name.endswith('.working.json')
                archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(temporary) as archive:
        assert archive.testzip() is None
    temporary.replace(bundle)
    print('Verified', bundle, bundle.stat().st_size, flush=True)

if __name__ == '__main__':
    main()
