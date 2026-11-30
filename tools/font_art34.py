"""Rebuild localized native art in Fusion; date panels are code-drawn UI."""
import json,types
from pathlib import Path
from PIL import Image,ImageDraw
import creation,profiles,title_refresh33,intro_layer
import fusion_font as fusion
from formats import members,unpack
from tim import parse,rgb,to_image
ROOT=Path(__file__).resolve().parents[1]

def scope(module):
    ns=dict(vars(module));ns['font']=fusion.font
    for key,value in vars(module).items():
        if isinstance(value,types.FunctionType) and value.__module__==module.__name__:
            ns[key]=types.FunctionType(value.__code__,ns,value.__name__,value.__defaults__,value.__closure__)
            ns[key].__kwdefaults__=value.__kwdefaults__
    return ns

def date_background(raw):
    ns=scope(creation)
    def edit(image):
        ns['_heading'](image,'Choose your birth month and day')
        d=ImageDraw.Draw(image);d.rectangle((210,149,301,168),fill=(16,20,48))
        d.text((248,152),'/',font=fusion.native(10),fill=(248,244,232),anchor='mt')
    return creation._background(raw,edit)

def date_card(raw):
    t=parse(raw,0);assert (t['w'],t['h'],t['bpp'])==(96,96,8)
    palette=t['clut'][0]
    def closest(color):
        return min((i for i,p in enumerate(palette) if p!=0),key=lambda i:sum((a-b)**2 for a,b in zip(rgb(palette[i]),color)))
    dark=closest((16,20,48));ink=closest((248,244,232))
    mask=Image.new('1',(96,96));d=ImageDraw.Draw(mask);d.text((40,40),'/',font=fusion.native(10),fill=1,anchor='mt')
    pixels=bytearray(t['data'])
    for y in range(37,57):
        for x in range(2,94):pixels[y*96+x]=ink if mask.getpixel((x,y)) else dark
    result=raw[:t['data_off']]+bytes(pixels)+raw[t['end']:]
    assert len(result)==len(raw) and result[:t['data_off']]==raw[:t['data_off']]
    for y in range(96):
        for x in range(96):
            if not (2<=x<94 and 37<=y<57):assert result[t['data_off']+y*96+x]==raw[t['data_off']+y*96+x]
    return result

def background_edits(original):
    ns=scope(creation);edits=ns['background_edits']();edits['OPBIRTH._TI']=date_background
    ps=scope(profiles);edits.update(ps['background_edits'](original))
    ts=scope(title_refresh33);edits['T_DES._TI']=lambda raw:ts['background'](raw,'0.1.34')
    return edits

def caption(raw,text):
    t=parse(raw,0);assert (t['w'],t['h'],t['bpp'])==(168,224,8)
    # Reuse the verified transparent caption's exact palette and geometry.
    oldplan=intro_layer.cues();assert any(r['english']==text for r in oldplan)
    f=fusion.native(12);measure=ImageDraw.Draw(Image.new('L',(1,1)));lines=[]
    for word in text.split(' '):
        trial=lines[-1]+' '+word if lines else word
        if lines and measure.textbbox((0,0),trial,font=f)[2]<=152:lines[-1]=trial
        else:lines.append(word)
    assert ' '.join(lines)==text and len(lines)<=4
    top=224-(len(lines)*15+10);pixels=bytearray(168*224)
    pixels[top*168:]=bytes([1])*((224-top)*168);pixels[top*168:(top+1)*168]=bytes([18])*168
    mask=Image.new('1',(168,224));d=ImageDraw.Draw(mask)
    for n,line in enumerate(lines):d.text((84,top+4+n*15),line,font=f,fill=1,anchor='mt')
    for y in range(top+1,224):
        for x in range(168):
            if mask.getpixel((x,y)):pixels[y*168+x]=17
    return raw[:t['data_off']]+bytes(pixels)+raw[t['end']:]

def window_edits():
    ns=scope(creation);edits={'ISELNAME._TI':ns['active_tabs']}
    for m in members((ROOT/'work/source/d1/PICWI.ARC').read_bytes()):
        if m.name.startswith('IZOD'):edits[m.name]=date_card
    assert len(edits)==13
    return edits

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    b=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();edits=background_edits(b)
    from title import patch_archives_members
    results={}
    for m in members(b):
        if m.name in edits:results[m.name]=edits[m.name](unpack(b[m.offset:m.offset+m.size]))
    wi=(ROOT/'work/source/d1/PICWI.ARC').read_bytes();windows={}
    for m in members(wi):
        if m.name in window_edits():windows[m.name]=window_edits()[m.name](unpack(wi[m.offset:m.offset+m.size]))
    print(json.dumps({'backgrounds':sorted(results),'window_members':sorted(windows),'date_display':'Month / Day, with the final day marker blank','font':'Fusion Pixel proportional, native integer pixel sizes'},indent=2),flush=True)
    if a.write:
        out=ROOT/'work/ui/fusion-v0134-v2';out.mkdir(parents=True,exist_ok=True)
        for name,raw in {**results,**windows}.items():to_image(parse(raw,0)).resize((parse(raw,0)['w']*3,parse(raw,0)['h']*3),Image.Resampling.NEAREST).save(out/(name+'.png'))
