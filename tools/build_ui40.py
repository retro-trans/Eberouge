"""Larger antialiased birthday caption and English save-year art; dry-run first."""
import argparse, hashlib, json, math, struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from build_ui33 import get, digest
from build import update_disc
from build_readability38 import compact
from formats import members, unpack, pack
from disc import file_table
from tim import parse, to_image, rgb
import creation, fusion_font, font_art34, title_refresh33
ROOT=Path(__file__).resolve().parents[1]
VERSION='0.1.40'
OUT=ROOT/'work/source/ui40-candidate-v1'
PREVIEW=ROOT/'work/ui/ui40-v1'
YEAR_RECTS={'BGSAVE._TI':[(178,86+32*i,206,105+32*i) for i in range(3)],'B_SAVE._TI':[(140,3+32*i,168,22+32*i) for i in range(3)]}

def birth(raw):
    def edit(im):
        d=ImageDraw.Draw(im);d.rectangle((0,0,319,35),fill=(14,18,37));d.line((0,35,319,35),fill=(105,88,118))
        f=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),14)
        text='Please select your birth month and day.';assert f.getlength(text)==276
        d.text((160,3),'Birthday',font=fusion_font.native(12),fill=(239,181,211),anchor='mt')
        d.text((160,18),text,font=f,fill=(255,249,234),anchor='mt',stroke_width=1,stroke_fill=(0,0,0))
    return creation._background(raw,edit),[(0,0,320,36)]

def year_image(im,rects):
    font=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),10)
    assert font.getlength('Year')<28
    for x1,y1,x2,y2 in rects:
        # Adjacent unprinted parchment at identical y retains the original texture.
        tile=im.crop((x1-32,y1,x2-32,y2));im.paste(tile,(x1,y1))
        ImageDraw.Draw(im).text(((x1+x2)//2,y1+3),'Year',font=font,fill=(36,31,8),anchor='mt')

def years(raw,name):
    rects=YEAR_RECTS[name];t=parse(raw,0)
    if t['bpp']==16:return creation._background(raw,lambda im:year_image(im,rects)),rects
    assert (t['w'],t['h'],t['bpp'])==(248,96,8)
    im=to_image(t);year_image(im,rects);pal=t['clut'][0];pixels=bytearray(t['data']);cache={}
    for x1,y1,x2,y2 in rects:
        for y in range(y1,y2):
            for x in range(x1,x2):
                at=y*t['w']+x;color=im.getpixel((x,y));stp=pal[pixels[at]]&0x8000;key=(color,stp)
                if key not in cache:cache[key]=min((i for i,v in enumerate(pal) if v and v&0x8000==stp),key=lambda i:sum((a-b)**2 for a,b in zip(rgb(pal[i]),color)))
                pixels[at]=cache[key]
    return raw[:t['data_off']]+pixels+raw[t['end']:],rects

def audit(old,new,rects):
    a=parse(old,0);b=parse(new,0);assert len(old)==len(new) and old[:a['data_off']]==new[:b['data_off']]
    changed=0
    for y in range(a['h']):
        for x in range(a['w']):
            at=y*a['w']+x
            if a['bpp']==16:
                o=struct.unpack_from('<H',a['data'],at*2)[0];n=struct.unpack_from('<H',b['data'],at*2)[0]
            else:o=a['clut'][0][a['data'][at]];n=b['clut'][0][b['data'][at]]
            assert o&0x8000==n&0x8000
            if o!=n:assert any(l<=x<r and top<=y<bottom for l,top,r,bottom in rects);changed+=1
    return changed

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    images={d:ROOT/f'work/output/Eberouge (En) v0.1.39 (Disc {d}).bin' for d in (1,2)}
    for r in json.loads((ROOT/'docs/reviews/v0.1.39.json').read_text())['validation']['image_checksums']:assert digest(images[r['disc']])==r['patched_sha256']
    updates={};layout=[];previews=[]
    for arcname,names in [('PICBG.ARC',['OPBIRTH._TI','BGSAVE._TI','T_DES._TI']),('PICWI.ARC',['B_SAVE._TI'])]:
        arc=get(images[1],arcname);edits={}
        for m in members(arc):
            if m.name not in names:continue
            raw=unpack(arc[m.offset:m.offset+m.size])
            if m.name=='OPBIRTH._TI':new,rects=birth(raw)
            elif m.name=='T_DES._TI':new=font_art34.scope(title_refresh33)['background'](title_refresh33.source('PICBG.ARC',m.name),VERSION);rects=[(260,200,320,224)]
            else:new,rects=years(raw,m.name)
            changed=audit(raw,new,rects);edits[m.name]=pack(new,arc[m.offset+4:m.offset+8]);previews.append((m.name,new));layout.append({'archive':arcname,'member':m.name,'rectangles':rects,'changed_pixels':changed,'geometry_header_palette_STP_and_other_pixels_exact':True})
        assert len(edits)==len(names);updates[arcname]=compact(arc,edits)
        newrows={m.name:m for m in members(updates[arcname])}
        for m in members(arc):
            n=newrows[m.name];assert updates[arcname][n.offset:n.offset+n.size]==edits.get(m.name,arc[m.offset:m.offset+m.size])
    plan={'version':VERSION,'output':str(OUT),'art':layout,'birthday_caption_font':'Noto Sans SemiBold14,276px plus outline','save_marker_translation':'Year (six instances in two graphics; original record bytes untouched)','scope':'Four bitmap members only; executable, scripts, voice, movies, input timing and allocations remain exact39.'}
    print(json.dumps(plan,indent=2),flush=True)
    if not a.write:return
    assert not OUT.exists() and not PREVIEW.exists();OUT.mkdir(parents=True);PREVIEW.mkdir(parents=True)
    for name,raw in previews:
        im=to_image(parse(raw,0));im.resize((im.width*3,im.height*3),Image.NEAREST).save(PREVIEW/(name+'.png'))
    (PREVIEW/'layout.json').write_text(json.dumps(plan,indent=2)+'\n');report={**plan,'discs':[]}
    for d,src in images.items():
        for arc in updates:assert get(src,arc)==get(images[1],arc)
        dest=OUT/f'Eberouge (En) v{VERSION} (Disc {d}).bin';update_disc(src,dest,updates)
        with src.open('rb') as before,dest.open('rb') as after:
            bt=file_table(before);assert bt==file_table(after);regions=[(r['lba']*2352,(r['lba']+math.ceil(r['size']/2048))*2352) for r in bt if r['path'] in updates]
            before.seek(0);after.seek(0);offset=0;changed=[]
            while True:
                old=before.read(2352);new=after.read(2352)
                if not old:assert not new;break
                if old!=new:assert any(lo<=offset<hi for lo,hi in regions);changed.append(offset//2352)
                offset+=2352
        assert src.stat().st_size==dest.stat().st_size
        for name,data in updates.items():assert get(dest,name)==data
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':d,'sha256':digest(dest),'bytes':dest.stat().st_size,'changed_sectors':changed,'all_other_raw_sectors_exact':True,'ISO_table_unchanged':True});print('Disc',d,'readback/raw bounds PASS',flush=True)
    (OUT/'ui-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
