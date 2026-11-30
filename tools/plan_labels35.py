"""Translate original plan/action tooltip TIM cells and native confirmation."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw
from formats import members,unpack
from tim import parse,to_image,rgb
import fusion_font as fusion
import font_capture34
from vwf import BASE,_asm
ROOT=Path(__file__).resolve().parents[1]
LITERAL=0x80010C8C;CALL=0x8002EE00
PROMPT='Is this correct?'

def digest(b):return hashlib.sha256(b).hexdigest()
def rows():
    old=json.loads((ROOT/'work/translation/en/ui/plan-action-labels.json').read_text(encoding='utf-8'))
    assert len(old['rows'])==14
    return old['rows']

def texture(raw,name):
    t=parse(raw,0);labels=[r for r in rows() if r['id'].split(':')[0]==name]
    assert digest(raw)==labels[0]['source_sha256']
    assert (t['w'],t['h'],t['bpp'])==(72,len(labels)*24,8)
    source=to_image(t);indices=bytearray(t['data']);palette=t['clut'][0]
    def nearest(color):return min(range(1,256),key=lambda i:sum((a-b)**2 for a,b in zip(rgb(palette[i]),color)))
    ink=nearest((20,20,20));plan=[]
    for i,r in enumerate(labels):
        text=r['en'];size=10;lines=[text]
        if fusion.native(size).getlength(text)>62:size=8
        if fusion.native(size).getlength(text)>62:
            lines=r['proposed_full_word_lines']
        assert ' '.join(lines)==text and len(lines)<=2
        f=fusion.native(size)
        assert all(f.getlength(line)<=62 for line in lines)
        mask=Image.new('1',(72,24));draw=ImageDraw.Draw(mask)
        step=9 if len(lines)==2 else size
        top=(24-len(lines)*step)//2
        for j,line in enumerate(lines):draw.text((36,top+j*step),line,font=f,fill=1,anchor='mt')
        box=mask.getbbox();assert box and 5<=box[0]<box[2]<=67 and 3<=box[1]<box[3]<=21,(text,box)
        for y in range(3,21):
            # Use original blank inset pixels on each side for the grey backing.
            colors=[source.getpixel((x,i*24+y)) for x in (5,6,65,66)]
            color=tuple(sorted(v[k] for v in colors)[2] for k in range(3));back=nearest(color)
            for x in range(4,68):indices[(i*24+y)*72+x]=ink if mask.getpixel((x,y)) else back
        plan.append({'id':r['id'],'en':text,'lines':lines,'size':size,'glyph_bbox':list(box),'cell':r['cell_rectangle']})
    out=raw[:t['data_off']]+bytes(indices)+raw[t['end']:]
    assert len(out)==len(raw) and out[:t['data_off']]==raw[:t['data_off']]
    for y in range(t['h']):
        for x in range(72):
            if not (4<=x<68 and 3<=y%24<21):assert indices[y*72+x]==t['data'][y*72+x]
    return out,plan

def patched_exe(base):
    expected=font_capture34.configure()['executable'];assert base==expected
    result=bytearray(base);old='よろしいですか？'.encode('cp932')+b'\0';new=PROMPT.encode()+b'\0'
    assert len(old)==len(new)==17
    at=LITERAL-BASE;assert result[at:at+17]==old;result[at:at+17]=new
    at=CALL-BASE;before=_asm('jal 0x8001c2b0',CALL);after=_asm('jal 0x8001c384',CALL)
    assert result[at:at+4]==before;result[at:at+4]=after
    return bytes(result),{'literal_address':hex(LITERAL),'text':PROMPT,'bytes_including_NUL':17,
        'call_address':hex(CALL),'before':before.hex(),'after':after.hex(),
        'baseline34_sha256':digest(base),'executable_sha256':digest(result),
        'hardware':'Same17-byte literal slot and pointer; original narrow string renderer occupies the original128x16 texture. No added code, RAM, stack or VRAM allocation.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    arc=(ROOT/'work/source/d1/PICWI.ARC').read_bytes();assets={};plans=[]
    for m in members(arc):
        if m.name in ('IPLNF._TI','ISELACTF._TI'):
            assets[m.name],plan=texture(unpack(arc[m.offset:m.offset+m.size]),m.name);plans.extend(plan)
    exe,engine=patched_exe(font_capture34.configure()['executable'])
    report={'version':'0.1.35','labels':plans,'confirmation':engine,
        'review':{'accuracy':{'examined':15,'result':'Source order/meanings preserved; Martial Arts, Arts and Martial Magic remain distinct. Confirmation asks whether the selected plan is correct.'},
            'editorial':{'examined':15,'result':'Retain existing natural menu draft: Look, Schedule, Actions, Talk. Full category names and Club Activities parentheses retained. No wording shortened for fit.'},
            'proofreading':{'examined':15,'result':'Spelling, capitalization, parentheses and question mark checked. All labels use complete words.'},
            'reviewer':'Primary agent; no independent second reviewer or sub-agent used.'}}
    print(json.dumps(report,indent=2),flush=True)
    if a.write:
        dest=ROOT/'work/ui/plan-labels35-v1';assert not dest.exists();dest.mkdir(parents=True)
        for name,raw in assets.items():
            (dest/name).write_bytes(raw);to_image(parse(raw,0)).resize((288,parse(raw,0)['h']*4),Image.Resampling.NEAREST).save(dest/(name+'.png'))
        (dest/'plan.json').write_text(json.dumps(report,indent=2)+'\n')
        target=ROOT/'work/translation/en/ui/plan-labels35.en.json';assert not target.exists()
        target.write_text(json.dumps({'version':'0.1.35','rows':[{'id':r['id'],'en':r['en']} for r in plans]+[{'id':'EXE:80010C8C','en':PROMPT}],'review':report['review']},indent=2)+'\n')
