"""Localize the loading, character-creation, and status screen textures."""

from tim import parse, to_image
from title import font

NAME_HEADINGS = {
    'OPNAMEA._TI': 'Enter your surname',
    'OPNAMEB._TI': 'Enter your given name',
    'OPNAMEC._TI': 'Enter your nickname',
}
TABS = ('Hira', 'Kata', 'Kanji', 'ABC', 'Done')
STATUS_LABELS = ('Condition', 'Stamina', 'Humanities', 'Sciences', 'Sensitivity',
                 'Skill', 'Heal Magic', 'Mart. Magic', 'Create Magic')


def _background(raw, edit):
    tim = parse(raw, 0)
    if not tim or (tim['w'], tim['h'], tim['bpp']) != (320, 224, 16):
        raise ValueError('unexpected localized background format')
    image = to_image(tim)
    initial = image.copy()
    edit(image)
    result = bytearray(raw)
    start = tim['data_off']
    for y in range(224):
        for x in range(320):
            color = image.getpixel((x, y))
            if color == initial.getpixel((x, y)):
                continue
            pos = start + 2 * (y * 320 + x)
            flags = result[pos + 1] & 0x80
            packed = sum(((value * 31 + 127) // 255) << (5 * i)
                         for i, value in enumerate(color))
            result[pos:pos + 2] = (packed | (flags << 8)).to_bytes(2, 'little')
    return bytes(result)


def _label(draw, label, pos, size=12, fill=(246, 241, 225), anchor='mm'):
    draw.text(pos, label, font=font(size), fill=fill, anchor=anchor,
              stroke_width=1, stroke_fill=(15, 19, 31))


def _clean_light_pixels(image, rectangle):
    """Replace bright text pixels and their outline with nearby background pixels."""
    from PIL import Image, ImageFilter

    x1, y1, x2, y2 = rectangle
    region = image.crop(rectangle)
    mask = Image.new('L', region.size)
    for y in range(region.height):
        for x in range(region.width):
            r, g, b = region.getpixel((x, y))
            if min(r, g, b) > 101:
                mask.putpixel((x, y), 255)
    mask = mask.filter(ImageFilter.MaxFilter(3))
    snapshot = image.copy()
    for y in range(y1, y2):
        for x in range(x1, x2):
            if not mask.getpixel((x - x1, y - y1)):
                continue
            for distance in range(1, 13):
                points = [(x, y - distance), (x - distance, y), (x + distance, y), (x, y + distance)]
                usable = [snapshot.getpixel((xx, yy)) for xx, yy in points
                          if 0 <= xx < image.width and 0 <= yy < image.height
                          and (not (x1 <= xx < x2 and y1 <= yy < y2)
                               or not mask.getpixel((xx - x1, yy - y1)))]
                if usable:
                    image.putpixel((x, y), tuple(sum(values) // len(usable) for values in zip(*usable)))
                    break


def _heading(image, text):
    from PIL import ImageDraw

    # Sample the original sky immediately above the old heading for a continuous
    # background. Both the glyphs and their dark outline occupy these scanlines.
    strip = image.crop((0, 3, 320, 10)).resize((320, 25))
    image.paste(strip, (0, 8))
    _label(ImageDraw.Draw(image), text, (160, 19), 18)


def name_screen(raw, heading):
    from PIL import ImageDraw

    def edit(image):
        _heading(image, heading)
        draw = ImageDraw.Draw(image)
        for index, tab in enumerate(TABS):
            x = 59 + index * 40
            _clean_light_pixels(image, (x, 59, x + 34, 77))
            _label(draw, tab, (x + 16, 67), 11, (168, 166, 155))

    return _background(raw, edit)


def birthday_screen(raw):
    from PIL import ImageDraw

    def edit(image):
        _heading(image, 'Choose your birth month and day')
        draw = ImageDraw.Draw(image)
        for x, text in ((248, 'M'), (296, 'D')):
            _clean_light_pixels(image, (x - 8, 152, x + 8, 170))
            _label(draw, text, (x, 161), 12)

    return _background(raw, edit)


def loading_card(raw):
    from PIL import ImageDraw

    def edit(image):
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((14, 173, 305, 218), radius=5, fill=(55, 32, 48),
                               outline=(241, 137, 153), width=2)
        _label(draw, 'Just a moment!', (160, 196), 24, (255, 206, 214))

    return _background(raw, edit)


def status_screen(raw):
    from PIL import ImageDraw

    def edit(image):
        draw = ImageDraw.Draw(image)
        for index, label in enumerate(STATUS_LABELS):
            y = 28 + 19 * index
            for row in range(14):
                highlights = min(row, 13 - row) * 2
                gold = tuple(channel + highlights for channel in (185, 166, 113))
                draw.line((16, y + row, 71, y + row), fill=gold)
            draw.text((44, y + 7), label, font=font(9 if index < 6 else 8),
                      fill=(35, 23, 14), anchor='mm')

    return _background(raw, edit)


def confirm_screen(raw):
    from PIL import ImageDraw

    def edit(image):
        draw = ImageDraw.Draw(image)
        for bounds in [(30, 31, 50, 50), (155, 31, 179, 50), (85, 54, 122, 76),
                       (117, 80, 137, 99), (166, 80, 236, 99), (81, 140, 239, 159)]:
            _clean_light_pixels(image, bounds)
        for label, pos in [('Surname', (30, 27)), ('Given name', (156, 27)),
                           ('Nickname', (85, 51)), ('Birthday', (31, 89))]:
            _label(draw, label, pos, 9, anchor='lm')
        _label(draw, '/', (128, 89), 14)
        _label(draw, 'Is this correct?', (160, 148), 14)

    return _background(raw, edit)


def active_tabs(raw):
    from PIL import Image, ImageDraw

    tim = parse(raw, 0)
    if not tim or (tim['w'], tim['h'], tim['bpp']) != (32, 80, 8):
        raise ValueError('unexpected name-tab highlight texture format')
    palette = tim['clut'][0]
    source = to_image(tim)
    indices = bytearray(tim['data'])
    ink = max(range(1, len(palette)), key=lambda i: (palette[i] & 31)
              + (palette[i] >> 5 & 31) + (palette[i] >> 10 & 31))
    glyphs = Image.new('1', (32, 80))
    draw = ImageDraw.Draw(glyphs)
    for index, tab in enumerate(TABS):
        y = index * 16
        draw.text((16, y + 8), tab, font=font(11), fill=1, anchor='mm')
        for yy in range(y, y + 16):
            left = indices[yy * 32]
            right = indices[yy * 32 + 31]
            for x in range(32):
                px = yy * 32 + x
                if min(source.getpixel((x, yy))) >= 120:
                    indices[px] = left if x < 16 else right
                if glyphs.getpixel((x, yy)):
                    indices[px] = ink
    return raw[:tim['data_off']] + indices + raw[tim['end']:]


def background_edits():
    edits = {name: (lambda raw, heading=heading: name_screen(raw, heading))
             for name, heading in NAME_HEADINGS.items()}
    edits['OPBIRTH._TI'] = birthday_screen
    edits['OPDECIDE._TI'] = confirm_screen
    edits['DRANOI._TI'] = loading_card
    edits['BGSTAT._TI'] = status_screen
    return edits
