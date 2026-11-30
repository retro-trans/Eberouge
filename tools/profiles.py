"""Localize baked attract-mode profiles without changing native texture geometry."""

import argparse
import json
from pathlib import Path

from creation import _background
from formats import members, unpack
from tim import parse, to_image
from title import font

ROOT = Path(__file__).resolve().parent.parent
TRANSLATION = ROOT / 'work/translation/en/ui/profile-cards.json'
BASES = ('FLOUWER', 'TENNIS4', 'MAGIC9', 'STAGE1', 'FIGHT2', 'CORRIDO2',
         'EV062', 'ZOO', 'FORAWAY1', 'DIC', 'EV012', 'AQUA', 'GENERAL',
         'SCHOOL', 'SHOP', 'EV036')
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December')
BODY_SIZE = 13
LINE_HEIGHT = 15


def bounds(number):
    left = 14 if number == 11 else 168 if number == 14 else 8 if number % 2 else 152
    return (left, 8, 168 if number % 2 else 312, 216)


def load_cards(path=TRANSLATION):
    cards = json.loads(Path(path).read_text(encoding='utf-8'))['cards']
    if [c['id'] for c in cards] != ['LDBG%02d._TI' % n for n in range(1, 17)]:
        raise ValueError('profile IDs/order must match the sixteen original cards')
    for card in cards:
        for value in [card['name'], card['dream'], card['trait']] + card['interests_skills']:
            if not value or not value.isascii() or any(ord(c) < 32 for c in value):
                raise ValueError('invalid profile text: ' + card['id'])
    return cards


def _wrap(draw, text, available, *, prefix=''):
    """Word-wrap full wording; reject a word that cannot fit instead of clipping."""
    lines = []
    line = prefix
    for word in text.split():
        candidate = line + ('' if line == prefix else ' ') + word
        if draw.textbbox((0, 0), candidate, font=font(BODY_SIZE), stroke_width=1)[2] <= available:
            line = candidate
            continue
        if line == prefix:
            raise ValueError('profile word exceeds panel: ' + word)
        lines.append(line)
        line = ('  ' if prefix else '') + word
        if draw.textbbox((0, 0), line, font=font(BODY_SIZE), stroke_width=1)[2] > available:
            raise ValueError('profile word exceeds panel: ' + word)
    lines.append(line)
    return lines


def layout(card, number):
    from PIL import Image, ImageDraw
    draw = ImageDraw.Draw(Image.new('RGB', (320, 224)))
    x1, y1, x2, y2 = bounds(number)
    available = x2 - x1 - 16
    center = (x1 + x2) // 2
    date = card['birthday']
    birthday = '%s %d' % (MONTHS[date['month'] - 1], date['day'])
    labels = [dict(text=card['name'], x=center, y=12, size=18, anchor='mt', kind='name'),
              dict(text=birthday, x=center, y=34, size=12, anchor='mt', kind='birthday')]
    activities = []
    for item in card['interests_skills']:
        activities.extend(_wrap(draw, item, available, prefix='- '))
    sections = [('Interests / Skills', activities),
                ('Dream', _wrap(draw, card['dream'], available)),
                ('Trait', _wrap(draw, card['trait'], available))]
    y = 51
    for heading, lines in sections:
        heading_x = x1+8
        if number == 14 and heading == 'Trait':
            heading_x += 16  # Clear Heiderr's sleeve at this native screen height.
        labels.append(dict(text=heading, x=heading_x, y=y, size=BODY_SIZE, anchor='lt', kind='heading'))
        y += 16
        for line_index, line in enumerate(lines):
            body_x = x1+8
            if number == 14 and heading == 'Dream' and line_index:
                body_x += 16  # The short continuation meets the same sleeve edge.
            labels.append(dict(text=line, x=body_x, y=y, size=BODY_SIZE, anchor='lt', kind='body'))
            y += LINE_HEIGHT
        y += 3
    for label in labels:
        box = draw.textbbox((label['x'], label['y']), label['text'],
                            font=font(label['size']), anchor=label['anchor'], stroke_width=1)
        if box[0] < x1+3 or box[2] > x2-3 or box[1] < y1 or box[3] > y2-3:
            raise ValueError('%s profile text outside safe panel: %r %r' % (card['id'], label['text'], box))
        label['bbox'] = list(box)
    return labels


def profile_card(raw, background, card, number):
    """Restore scenery from its exact base and recreate the blue overlay/text."""
    from PIL import Image, ImageDraw
    original = parse(raw, 0)
    base = parse(background, 0)
    if (not original or not base or len(raw) != len(background)
            or raw[:original['data_off']] != background[:base['data_off']]):
        raise ValueError('profile/base native texture headers differ: ' + card['id'])
    x1, y1, x2, y2 = bounds(number)
    # Establish the matched base in the actual archive, not a guessed similar scene.
    for y in range(224):
        for x in range(320):
            if x1 <= x < x2 and y1 <= y < y2:
                continue
            pos = original['data_off'] + 2 * (y * 320 + x)
            if raw[pos:pos+2] != background[pos:pos+2]:
                raise ValueError('profile differs from base outside text panel: ' + card['id'])
    labels = layout(card, number)

    def edit(image):
        scenery = to_image(base).crop((x1, y1, x2, y2))
        overlay = Image.new('RGB', scenery.size, (0, 16, 88))
        image.paste(Image.blend(scenery, overlay, 0.70), (x1, y1))
        draw = ImageDraw.Draw(image)
        for label in labels:
            fill = (255, 142, 164) if label['kind'] == 'heading' else (250, 246, 236)
            draw.text((label['x'], label['y']), label['text'], font=font(label['size']),
                      fill=fill, anchor=label['anchor'], stroke_width=1, stroke_fill=(8, 13, 34))

    return _background(raw, edit)


def background_edits(archive, path=TRANSLATION):
    directory = {m.name: m for m in members(archive)}
    edits = {}
    for n, card in enumerate(load_cards(path), 1):
        m = directory[BASES[n-1] + '._TI']
        raw = archive[m.offset:m.offset + m.size]
        base = unpack(raw) if raw.startswith(b'YKLZ') else raw
        edits[card['id']] = lambda raw, base=base, card=card, n=n: profile_card(raw, base, card, n)
    return edits


def verify_archive(original, built, path=TRANSLATION):
    old = {m.name: m for m in members(original)}
    new = {m.name: m for m in members(built)}
    assert list(old) == list(new), 'background member order/names changed'
    other_localized = {'T_DES._TI', 'OPNAMEA._TI', 'OPNAMEB._TI', 'OPNAMEC._TI',
                       'OPBIRTH._TI', 'OPDECIDE._TI', 'DRANOI._TI', 'BGSTAT._TI'}
    allowed = other_localized | {c['id'] for c in load_cards(path)}
    for name in old.keys() - allowed:
        a, b = old[name], new[name]
        assert original[a.offset:a.offset+a.size] == built[b.offset:b.offset+b.size], ('unrelated background changed', name)
    for number, card in enumerate(load_cards(path), 1):
        def raw(archive, m):
            data = archive[m.offset:m.offset+m.size]
            return unpack(data) if data.startswith(b'YKLZ') else data
        a, b = raw(original, old[card['id']]), raw(built, new[card['id']])
        t = parse(a, 0)
        assert len(a) == len(b) and a[:t['data_off']] == b[:t['data_off']], card['id']
        x1, y1, x2, y2 = bounds(number)
        changed = 0
        for y in range(224):
            for x in range(320):
                pos = t['data_off'] + 2*(y*320+x)
                assert a[pos+1] & 0x80 == b[pos+1] & 0x80, (card['id'], 'STP flag', x, y)
                if a[pos:pos+2] != b[pos:pos+2]:
                    assert x1 <= x < x2 and y1 <= y < y2, (card['id'], 'outside panel', x, y)
                    changed += 1
        assert changed and a[t['end']:] == b[t['end']:], card['id']
        layout(card, number)
    print('All 16 profile textures preserve dimensions, headers, STP flags, and every pixel outside the panel; unrelated backgrounds unchanged')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=ROOT / 'work/source/d1/PICBG.ARC')
    parser.add_argument('--translation', type=Path, default=TRANSLATION)
    parser.add_argument('--output', type=Path, default=ROOT / 'work/ui/preview/v017-profiles')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    archive = args.archive.read_bytes()
    directory = {m.name: m for m in members(archive)}
    edits = background_edits(archive, args.translation)
    records = []
    for n, card in enumerate(load_cards(args.translation), 1):
        labels = layout(card, n)
        records.append(dict(id=card['id'], panel=list(bounds(n)), base=BASES[n-1]+'._TI', labels=labels))
        print(card['id'], card['name'], 'lines:', len(labels), 'bottom:', max(l['bbox'][3] for l in labels))
        if n in (1, 3, 14):
            print('  ' + ' | '.join(l['text'] for l in labels))
        if args.write:
            args.output.mkdir(parents=True, exist_ok=True)
            m = directory[card['id']]
            raw = archive[m.offset:m.offset+m.size]
            if raw.startswith(b'YKLZ'): raw = unpack(raw)
            to_image(parse(edits[card['id']](raw), 0)).save(args.output / (card['id'][:-4]+'.png'))
    if args.write:
        (args.output / 'layout.json').write_text(json.dumps(records, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
