"""Rebuild original title regions with ImageGen restoration and transparent selection.

Default is a read-only plan; --write saves review assets, never a disc image.
"""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw
from creation import _background
from formats import members, unpack
from tim import parse, rgb, to_image
from title import font

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/ui/title-refresh-v0133'
GENERATED = OUT / 'imagegen-restoration.png'
ORIGIN = Path(r'C:\Users\Binh\.codex\generated_images\01a21aeb-c884-7572-881c-63f9a525a8f9\exec-b145ab70-d208-491f-a25b-9310002aebb8.png')
REGIONS = [(132, 52, 209, 64), (45, 122, 277, 141), (0, 172, 320, 224)]
POSITIONS = [(40, 176), (160, 176), (104, 200)]


def source(archive, name):
    blob = (ROOT / 'work/source/d1' / archive).read_bytes()
    member = next(m for m in members(blob) if m.name == name)
    return unpack(blob[member.offset:member.offset + member.size])


def background(raw, version='0.1.33'):
    generated = Image.open(GENERATED if GENERATED.exists() else ORIGIN).convert('RGB').resize((320, 224), Image.Resampling.LANCZOS)

    def edit(image):
        for rect in REGIONS:
            # Feather the restored scenery into original artwork. No logo,
            # ornament, border, or copyright pixels outside these boxes change.
            x1, y1, x2, y2 = rect
            mask = Image.new('L', (x2-x1, y2-y1))
            for y in range(y1, y2):
                for x in range(x1, x2):
                    d = min(x-x1+1 if x1 else 4, x2-x if x2 != 320 else 4,
                            y-y1+1, y2-y if y2 != 224 else 4)
                    mask.putpixel((x-x1, y-y1), min(255, d*85))
            image.paste(generated.crop(rect), (x1, y1), mask)
        draw = ImageDraw.Draw(image)
        for text, x, y, size in [('WORLAND SERIES', 160, 124, 11),
                                  ('New Game', 100, 175, 14),
                                  ('Continue', 220, 175, 14),
                                  ('Memories', 160, 199, 14)]:
            draw.text((x, y), text, fill=(250,240,227), font=font(size), anchor='mt',
                      stroke_width=1, stroke_fill=(40,24,15))
        for text, y in [('github.com/retro-trans', 204), (version, 214)]:
            draw.text((316,y), text, fill=(250,240,227), font=font(9), anchor='rt',
                      stroke_width=1, stroke_fill=(21,15,12))
    return _background(raw, edit)


def buttons(raw):
    t = parse(raw, 0)
    assert (t['w'], t['h'], t['bpp']) == (104,48,8)
    assert t['clut'][0][255] == 0 and 255 not in t['data']
    indices = bytearray([255] * (104*48))
    # Keep original red blossom/green leaves only, in all three original slots.
    # Every scenery pixel and obsolete active label becomes true GPU transparency.
    for row in range(3):
        for y in range(16):
            for x in range(16):
                i = t['data'][(row*16+y)*104+x]
                r,g,b = rgb(t['clut'][0][i])
                red = r-g >= 35 and r-b >= 25 and y <= 10
                green = g-r >= 7 and g-b >= 7
                if red or green:
                    indices[(row*16+y)*104+x] = i
    return raw[:t['data_off']] + bytes(indices) + raw[t['end']:]


def main():
    p = argparse.ArgumentParser(); p.add_argument('--write', action='store_true'); a=p.parse_args()
    bg, btn = source('PICBG.ARC','T_DES._TI'), source('PICWI.ARC','T_BTN._TI')
    newbg, newbtn = background(bg), buttons(btn)
    bt, nt = parse(bg,0), parse(newbg,0)
    assert bg[:bt['data_off']] == newbg[:nt['data_off']] and len(bg)==len(newbg)
    for y in range(224):
        for x in range(320):
            off=bt['data_off']+2*(y*320+x)
            assert (bg[off+1] & 128) == (newbg[off+1] & 128)
            allowed = any(x1<=x<x2 and y1<=y<y2 for x1,y1,x2,y2 in REGIONS)
            if not allowed: assert bg[off:off+2] == newbg[off:off+2]
    plan={'version':'0.1.33','mode':'edit','generator':'Built-in ImageGen',
          'prompt':'work/ui/title-refresh-v0133/imagegen-prompt.txt',
          'generated_asset':str(GENERATED.relative_to(ROOT)),
          'generated_sha256':hashlib.sha256((GENERATED if GENERATED.exists() else ORIGIN).read_bytes()).hexdigest(),
          'restoration_regions':REGIONS,'selector_xy':POSITIONS,
          'selector':'Original flower only; native transparent CLUT index255; no opaque scenery or second text overlay.',
          'unchanged':'Original geometry, palette, VRAM coordinates, STP bits, outside-region pixels and native selector code.',
          'T_DES_sha256':hashlib.sha256(newbg).hexdigest(),'T_BTN_sha256':hashlib.sha256(newbtn).hexdigest()}
    print(json.dumps(plan,indent=2))
    if not a.write:return
    OUT.mkdir(parents=True,exist_ok=True)
    if not GENERATED.exists():GENERATED.write_bytes(ORIGIN.read_bytes())
    (OUT/'title-plan.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    (OUT/'T_DES._TI').write_bytes(newbg);(OUT/'T_BTN._TI').write_bytes(newbtn)
    image=to_image(parse(newbg,0));image.save(OUT/'title-background.png')
    t=parse(newbtn,0);flower=to_image(t)
    for row,(x,y) in enumerate(POSITIONS):
        preview=image.copy();alpha=Image.new('L',(104,16));sprite=flower.crop((0,row*16,104,(row+1)*16))
        for yy in range(16):
            for xx in range(104):
                if t['data'][(row*16+yy)*104+xx]!=255:alpha.putpixel((xx,yy),255)
        preview.paste(sprite,(x,y),alpha);preview.resize((960,672),Image.Resampling.NEAREST).save(OUT/('selection-%d.png'%row))

if __name__=='__main__':main()
