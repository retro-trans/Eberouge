"""Pinned Fusion Pixel proportional glyphs for English game text and UI."""
import functools,hashlib,json,struct
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'tools/fonts/fusion-pixel'

@functools.lru_cache(None)
def native(size):
    assert size in (8,10,12)
    path=FOLDER/str(size)/f'fusion-pixel-{size}px-proportional-latin.ttf'
    receipt=json.loads((FOLDER/'upstream.json').read_text())
    row=next(r for r in receipt['assets'] if r['size']==size)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['font_sha256']
    return ImageFont.truetype(str(path),size)

@functools.lru_cache(None)
def font(size):
    # Integer pixel scales only. Preserve sharp pixel edges in native art.
    base,scale=min(((n,k) for n in (8,10,12) for k in (1,2,3,4)),
                   key=lambda item:(abs(item[0]*item[1]-size),item[1],item[0]))
    return ImageFont.truetype(native(base).path,base*scale)

def glyph(character,size):
    assert 32<=ord(character)<=126
    height=size;baseline={8:6,10:8,12:10}[size]
    image=Image.new('1',(16,height));ImageDraw.Draw(image).text((0,baseline),character,font=native(size),fill=1,anchor='ls')
    return image

def advance(character,size):
    return (4 if size==10 else 3) if character==' ' else round(native(size).getlength(character))

def width(text,size=10):return sum(advance(c,size) for c in text)

def banks():
    wide=bytearray();narrow=bytearray();metrics=bytearray()
    for code in range(32,127):
        char=chr(code);im=glyph(char,12)
        for y in range(12):
            row=0
            for x in range(16):
                if im.getpixel((x,y)):row|=1<<(7-x if x<8 else 23-x)
            wide+=struct.pack('<H',row)
        im=glyph(char,10);box=im.getbbox();assert not box or box[2]<=7
        for y in range(10):
            narrow.append(sum(0x80>>x for x in range(8) if im.getpixel((x,y))))
        metrics.append(advance(char,10))
    assert len(wide)==95*24 and len(narrow)==95*10
    return bytes(wide),bytes(narrow),bytes(metrics)

def preview():
    image=Image.new('RGB',(640,160),(20,23,35));draw=ImageDraw.Draw(image)
    for y,size in [(8,8),(44,10),(84,12)]:
        draw.text((8,y),f'Fusion Pixel {size}px: The crisp white light of a fluorescent lamp',font=native(size),fill='white')
    return image

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    wide,narrow,metrics=banks()
    print(json.dumps({'family':'Fusion Pixel Font','mode':'proportional Latin','native_sizes':[8,10,12],
        'game_glyph_bytes':len(wide)+len(narrow),'complete_ASCII_glyphs':95,'question_width_sample':width('Get annoyed by the noise and shoo them away')},indent=2))
    if a.write:
        out=ROOT/'work/ui/fusion-v0134';out.mkdir(parents=True,exist_ok=True);preview().resize((1280,320),Image.Resampling.NEAREST).save(out/'font-preview.png')
