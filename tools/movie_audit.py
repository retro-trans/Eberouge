"""Sample both discs' native STR movies for the burned-in text audit."""

import argparse
import json
import subprocess
from pathlib import Path

from disc import PAYLOAD, SECTOR, file_table
from extract_text import write_json


def copy_extent(image, row, destination):
    remaining = ((row['size'] + PAYLOAD - 1) // PAYLOAD) * SECTOR
    image.seek(row['lba'] * SECTOR)
    with destination.open('wb') as stream:
        while remaining:
            chunk = image.read(min(remaining, 1024 * 1024))
            if not chunk:
                raise ValueError(f'movie extent is truncated: {row["path"]}')
            stream.write(chunk)
            remaining -= len(chunk)


def sample(movie, directory, period):
    from PIL import Image, ImageDraw

    frames = directory / movie.stem
    frames.mkdir()
    process = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-f', 'psxstr',
                              '-i', str(movie), '-map', '0:v:0', '-an', '-vf',
                              f'fps=1/{period},scale=160:-2', str(frames / '%04d.png')],
                             capture_output=True)
    images = sorted(frames.glob('*.png'))
    if not images:
        raise ValueError(f'could not decode any movie frames in {movie.name}')
    width = 170 * 6
    sheet = Image.new('RGB', (width, 132 * ((len(images) + 5) // 6)), (26, 26, 30))
    draw = ImageDraw.Draw(sheet)
    for index, image in enumerate(images):
        x, y = index % 6 * 170, index // 6 * 132
        with Image.open(image) as frame:
            sheet.paste(frame, (x + 3, y + 15))
        draw.text((x + 3, y + 2), f'{index * period}s', fill='white')
    sheet.save(directory / f'{movie.stem}-contact.png')
    return len(images), process.returncode


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bin', type=Path, nargs=2)
    parser.add_argument('--period', type=int, default=5)
    parser.add_argument('--scratch', type=Path, default=Path('work/source/movies'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.period < 1:
        parser.error('--period must be at least one second')
    if args.output:
        args.output.mkdir(parents=True)
        args.scratch.mkdir(parents=True, exist_ok=True)
    results = []
    for disc, path in enumerate(args.bin, 1):
        with path.open('rb') as image:
            for row in file_table(image):
                if not row['path'].endswith('.STR'):
                    continue
                record = {'disc': disc, 'file': row['path'], 'sample_interval_seconds': args.period}
                if args.output:
                    movie = args.scratch / Path(row['path']).name
                    copy_extent(image, row, movie)
                    count, exit_code = sample(movie, args.output, args.period)
                    record.update(frames_sampled=count, decoder_exit_code=exit_code)
                results.append(record)
                print(json.dumps(record), flush=True)
    if args.output:
        write_json(args.output / 'movies.json', results)
