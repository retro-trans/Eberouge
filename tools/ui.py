"""Extract named Eberouge UI textures or make an archive contact sheet."""

import argparse
from pathlib import Path

from extract_text import write_json
from formats import members, unpack
from tim import parse, to_image


def main():
    from PIL import Image, ImageDraw

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--select', nargs='+', help='member names to export individually')
    parser.add_argument('--sheet', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = args.archive.read_bytes()
    directory = {member.name: member for member in members(data)}
    names = args.select or list(directory)
    rows = []
    if args.write:
        args.output.mkdir(parents=True, exist_ok=True)
    if args.sheet:
        sheet = Image.new('RGB', (840, ((len(names) + 4) // 5) * 122), (28, 30, 34))
        draw = ImageDraw.Draw(sheet)
    for index, name in enumerate(names):
        member = directory[name]
        raw = data[member.offset:member.offset + member.size]
        if raw.startswith(b'YKLZ'):
            raw = unpack(raw)
        tim = parse(raw, 0) if raw[:4] == b'\x10\0\0\0' else None
        if not tim:
            rows.append(dict(member=name, kind='other'))
            continue
        rows.append(dict(member=name, kind='TIM', x=tim['x'], y=tim['y'],
                         width=tim['w'], height=tim['h'], bpp=tim['bpp']))
        if not args.write:
            continue
        image = to_image(tim)
        if args.select:
            image.save(args.output / f'{Path(name).stem}.png')
        if args.sheet:
            x = (index % 5) * 168
            y = (index // 5) * 122
            image.thumbnail((160, 104))
            draw.text((x + 3, y + 1), name, fill='white')
            sheet.paste(image, (x + 3, y + 13))
    print(f'{len(rows)} entries in {args.archive.name}')
    for row in rows[:5]:
        print(row)
    if args.write:
        stem = args.archive.stem
        write_json(args.output / f'{stem}.json', rows)
        if args.sheet:
            sheet.save(args.output / f'{stem}.png')


if __name__ == '__main__':
    main()
