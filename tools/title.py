"""Update Eberouge title art with English labels and the project version."""

import os
from pathlib import Path

from formats import members, pack, replace_members, unpack
from tim import parse, to_image


def font(size):
    from PIL import ImageFont

    windows = Path(os.environ.get('WINDIR', r'C:\Windows'))
    candidates = [str(windows / 'Fonts/arialbd.ttf'), 'DejaVuSans-Bold.ttf']
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    raise RuntimeError('install Arial Bold or DejaVu Sans Bold to build title art')


def title_background(raw, version):
    from PIL import Image, ImageDraw, ImageFilter

    tim = parse(raw, 0)
    if not tim or (tim['w'], tim['h'], tim['bpp']) != (320, 224, 16):
        raise ValueError('unexpected title background format')
    image = to_image(tim)
    draw = ImageDraw.Draw(image)
    ink = (250, 240, 227)
    # Replace the bright lettering with neighboring texture colors. Keep the
    # existing scenery and border on both sides of each original caption.
    edit_rects = [(133, 53, 207, 63), (49, 124, 274, 137), (57, 176, 144, 192),
                  (175, 176, 274, 192), (124, 200, 197, 215)]
    for x1, y1, x2, y2 in edit_rects:
        mask = Image.new('L', image.size)
        for y in range(y1, y2):
            for x in range(x1, x2):
                r, g, b = image.getpixel((x, y))
                bright = g >= 124 and b >= 98 and r - b <= 75
                dark_logo_caption = y1 == 53 and (r < 155 or r - g < 23)
                if bright or dark_logo_caption:
                    mask.putpixel((x, y), 255)
        mask = mask.filter(ImageFilter.MaxFilter(3))
        for y in range(y1, y2):
            for x in range(x1, x2):
                if not mask.getpixel((x, y)):
                    continue
                for radius in range(1, 13):
                    boundary = ((x - radius, y), (x + radius, y), (x, y - radius), (x, y + radius))
                    samples = [image.getpixel(p) for p in boundary
                               if not mask.getpixel(p) and (y1 != 53 or p[1] < y2)]
                    if samples:
                        image.putpixel((x, y), tuple(sum(values) // len(samples) for values in zip(*samples)))
                        break
    for text, x, y, size in [('WORLAND SERIES', 160, 124, 11), ('New Game', 100, 175, 14),
                              ('Continue', 220, 175, 14), ('Memories', 160, 199, 14)]:
        draw.text((x, y), text, fill=ink, font=font(size), anchor='mt', stroke_width=1, stroke_fill=(40, 24, 15))
    draw.text((316, 204), 'github.com/retro-trans', fill=ink, font=font(9), anchor='rt',
              stroke_width=1, stroke_fill=(21, 15, 12))
    draw.text((316, 214), version, fill=ink, font=font(9), anchor='rt',
              stroke_width=1, stroke_fill=(21, 15, 12))
    result = bytearray(raw)
    start = tim['data_off']
    for y in range(53, 224):
        for x in range(320):
            offset = start + (y * 320 + x) * 2
            r, g, b = image.getpixel((x, y))
            old = int.from_bytes(result[offset:offset + 2], 'little')
            color = (r * 31 + 127) // 255 | ((g * 31 + 127) // 255 << 5) | ((b * 31 + 127) // 255 << 10)
            result[offset:offset + 2] = (color | (old & 0x8000)).to_bytes(2, 'little')
    return bytes(result)


def title_buttons(raw):
    from PIL import Image, ImageDraw

    tim = parse(raw, 0)
    if not tim or (tim['w'], tim['h'], tim['bpp']) != (104, 48, 8):
        raise ValueError('unexpected title buttons format')
    indices = bytearray(tim['data'])
    mask = Image.new('1', (104, 48), 0)
    draw = ImageDraw.Draw(mask)
    light = min(range(1, 256), key=lambda i: abs((tim['clut'][0][i] & 0x7FFF) - 0x7FFF))
    for row, label in enumerate(('New Game', 'Continue', 'Memories')):
        top = row * 16
        draw.text((54, top + 1), label, fill=1, font=font(13), anchor='mt')
        for y in range(top, top + 16):
            background = indices[y * 104 + 103]
            for x in range(16, 104):
                indices[y * 104 + x] = light if mask.getpixel((x, y)) else background
    start = tim['data_off']
    return raw[:start] + bytes(indices) + raw[tim['end']:]


def patch_archives_members(data, edits):
    index = {member.name: member for member in members(data)}
    replacements = {}
    for name, edit in edits.items():
        member = index[name]
        blob = data[member.offset:member.offset + member.size]
        replacement = edit(unpack(blob))
        compressed = pack(replacement, blob[4:8])
        if unpack(compressed) != replacement:
            raise ValueError(f'compression round trip failed for {name}')
        replacements[name] = compressed
    return replace_members(data, replacements)
