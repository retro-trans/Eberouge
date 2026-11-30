"""Add a temporary questionnaire-instruction caption before its original voice."""
import argparse, hashlib, json, math, struct
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from build_ui33 import get, digest
from build import function_refs, update_disc
from formats import members, unpack, pack, script_chunks
from build_readability38 import compact
from build_timed41 import raw
from tim import parse, to_image
import font_art34, title_refresh33
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/source/questionnaire42-candidate-v1';ART=ROOT/'work/ui/questionnaire42-v1'
def sha(b):return hashlib.sha256(b).hexdigest()

def caption(template,text):
    t=parse(template,0);assert (t['w'],t['h'],t['bpp'])==(168,224,8)
    lines=['Please answer the questions','to determine your personality.'];assert ' '.join(lines)==text
    font=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),12);assert max(font.getlength(s) for s in lines)<=232
    im=Image.new('RGB',(248,224));d=ImageDraw.Draw(im);rect=(4,28,244,70);d.rectangle((4,28,243,69),fill=(14,18,37))
    for i,line in enumerate(lines):d.text((124,34+i*16),line,font=font,fill=(255,249,234),anchor='mt',stroke_width=1,stroke_fill=(0,0,0))
    colors=[(14,18,37)]+[tuple((a*(15-i)+b*i)//15 for a,b in zip((14,18,37),(255,249,234))) for i in range(16)]+[(0,0,0)];palette=[0]*256
    for i,c in enumerate(colors,1):palette[i]=sum(((v*31+127)//255)<<(5*k) for k,v in enumerate(c)) or 0x8000
    pixels=bytearray(248*224);cache={}
    for y in range(rect[1],rect[3]):
        for x in range(rect[0],rect[2]):
            c=im.getpixel((x,y))
            if c not in cache:cache[c]=1+min(range(len(colors)),key=lambda i:sum((a-b)**2 for a,b in zip(c,colors[i])))
            pixels[y*248+x]=cache[c]
    result=bytearray(template[:t['data_off']]);struct.pack_into('<256H',result,20,*palette);struct.pack_into('<I',result,532,12+len(pixels));struct.pack_into('<H',result,540,124);result+=pixels
    assert (parse(result,0)['w'],parse(result,0)['h'])==(248,224)
    return bytes(result),im,{'text':text,'lines':lines,'font':'Noto Sans SemiBold12','line_widths':[font.getlength(s) for s in lines],'native_geometry':[248,224,8],'position':[160,0],'visible_rectangle':[40,28,280,70]}

def script(source):
    chunks=list(script_chunks(source));_,start,size=chunks[0];base=start+6;end=start+size;funcs=function_refs(source,chunks);revised=bytearray(source[:end]);pool=bytearray();added={};removed=set();wrappers=[]
    def integer(n):return b'\x29'+struct.pack('<I',n)
    def call(fn,args):
        blob=bytearray()
        for arg in args:
            if isinstance(arg,str):
                val=arg.encode()+b'\0';pos=end+len(pool)+len(blob)+3-base;blob+=b'\x10'+struct.pack('<H',len(val))+val+b'\x22\0'+struct.pack('<I',pos)+b'\x28\0'
            else:blob+=integer(arg)
        blob+=integer(len(args));ref=end+len(pool)+len(blob)+1;blob+=b'\x80'+bytes(4)+b'\x2a\0';added[ref]=fn
        if args:blob+=b'\x31\x0f'+struct.pack('<I',len(args)*4)
        return blob
    for ref,fn,args in [(0x5e,'shcha',['vc4201',160,0,0]),(0x9e,'delcha',['vc4201',0])]:
        expected='fadein' if fn=='shcha' else 'rand';assert funcs[ref]==expected and source[ref-1:ref+4]==b'\x80'+bytes(4)
        block=end+len(pool);pool+=call(fn,args);moved=end+len(pool)+1;added[moved]=expected;pool+=b'\x80'+bytes(4)+b'\x11'+struct.pack('<I',ref+4-base);revised[ref-1:ref+4]=b'\x11'+struct.pack('<I',block-base);removed.add(ref);wrappers.append({'source_ref':hex(ref),'original_function':expected,'added_function':fn,'args':args,'block_pc':block-base,'return_pc':ref+4-base})
    pool+=bytes(-len(pool)%4);newcode=bytes(revised[start:end]+pool);refs=defaultdict(list)
    for ref,fn in funcs.items():
        if ref not in removed:refs[fn].append(ref-base)
    for ref,fn in added.items():refs[fn].append(ref-base)
    rebuilt=[]
    for tag,pos,length in chunks[1:]:
        if tag!=b'FUNC':rebuilt.append(source[pos-8:pos+length]);continue
        data=b''.join(fn.encode()+b'\0'+b''.join(struct.pack('<I',x) for x in sorted(sites))+bytes(4) for fn,sites in refs.items())+b'\0';rebuilt.append(b'FUNC'+struct.pack('<I',len(data))+data)
    result=b'SCRP'+bytes(4)+b'CODE'+struct.pack('<I',len(newcode))+newcode+b''.join(rebuilt)+b'TERM';result=result[:4]+struct.pack('<I',len(result)-8)+result[8:];assert (next(script_chunks(result))[2]-6)%4==0
    nf=function_refs(result,list(script_chunks(result)));assert len(nf)==len(funcs)+2 and all(nf.get(ref)==fn for ref,fn in added.items())
    allowed=set(range(4,8))|set(range(12,16))|{p for ref in removed for p in range(ref-1,ref+4)};assert all(i in allowed or source[i]==result[i] for i in range(end))
    return result,{'source_sha256':sha(source),'sha256':sha(result),'new_calls':2,'wrappers':wrappers,'CODE_added_bytes':len(pool),'original_voice_call_rand_arguments_questions_answers_and_branches_preserved':True}

def portraits(old,new):
    original=list(members(old));records={m.name:(old[m.table_offset:m.table_offset+28],old[m.offset:m.offset+m.size]) for m in original};byname={m.name:m for m in original};alias=set()
    # Preserve existing blank aliases, and share four exact original duplicates.
    for m in original:
        if m.name.startswith('SB00') and m.name.endswith(('K._TI','M._TI')):alias.add(sha(old[m.offset:m.offset+m.size]))
    pairs=[]
    for prefix in ['ELT903','ELT905']:
        for suffix in ['K','M']:
            names=[prefix+'P'+suffix+'._TI',prefix+'S'+suffix+'._TI'];a,b=[byname[n] for n in names];blob=old[a.offset:a.offset+a.size];assert blob==old[b.offset:b.offset+b.size];alias.add(sha(blob));pairs.append(names)
    assert len(alias)==6
    for name,blob in new.items():assert name not in records;records[name]=(struct.pack('<16sIII',name.encode(),len(blob),0,0),blob)
    table=(8+len(records)*28+2047)&~2047;out=bytearray(table);out[:8]=old[:8];struct.pack_into('<H',out,6,len(records));shared={};aliases=[]
    for i,(name,(record,blob)) in enumerate(sorted(records.items())):
        h=sha(blob)
        if h in alias and h in shared:offset=shared[h];aliases.append(name)
        else:offset=len(out);out+=blob;out+=bytes(-len(out)%2048);shared[h]=offset
        row=bytearray(record);struct.pack_into('<I',row,24,offset);out[8+28*i:8+28*(i+1)]=row
    used=len(out);assert used<=len(old),(used,len(old));out+=bytes(len(old)-used);result=bytes(out);ni={m.name:m for m in members(result)}
    for name,(record,blob) in records.items():m=ni[name];assert result[m.offset:m.offset+m.size]==blob
    return result,{'records':len(ni),'new_records':3,'original_compressed_payloads_exact':len(original),'additional_duplicate_pairs':pairs,'aliases':aliases,'used_bytes':used,'archive_bytes':len(old),'names_sorted':True}

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();images={d:ROOT/f'work/output/Eberouge (En) v0.1.41 (Disc {d}).bin' for d in (1,2)}
    for r in json.loads((ROOT/'docs/reviews/v0.1.41.json').read_text())['validation']['image_checksums']:assert digest(images[r['disc']])==r['patched_sha256']
    text=json.loads((ROOT/'work/translation/en/ui/questionnaire42.en.json').read_text())['v11715'];ch=get(images[1],'PICCH.ARC');body,preview,layout=caption(raw(ch,'SB0001._TI'),text);new={'VC4201._TI':pack(body,b'TIM\0')}
    for suffix in ['K','M']:
        m=next(m for m in members(ch) if m.name=='SB0001'+suffix+'._TI');new['VC4201'+suffix+'._TI']=ch[m.offset:m.offset+m.size]
    characters,charplan=portraits(ch,new);sa=get(images[1],'SCRIPT.ARC');c,scriptplan=script(raw(sa,'CMAKE._SP'));m=next(m for m in members(sa) if m.name=='CMAKE._SP');scripts=compact(sa,{'CMAKE._SP':pack(c,sa[m.offset+4:m.offset+8])})
    bg=get(images[1],'PICBG.ARC');m=next(m for m in members(bg) if m.name=='T_DES._TI');title=font_art34.scope(title_refresh33)['background'](title_refresh33.source('PICBG.ARC',m.name),'0.1.42');backgrounds=compact(bg,{m.name:pack(title,bg[m.offset+4:m.offset+8])});updates={'PICCH.ARC':characters,'SCRIPT.ARC':scripts,'PICBG.ARC':backgrounds}
    report={'version':'0.1.42','output':str(OUT),'voice':'v11715','caption':layout,'script':scriptplan,'characters':charplan,'scope':'One native caption shown before questionnaire fade/voice, removed after its original blocking voice before original RNG/question. No executable, audio, timer, input, scoring or save changes.','discs':[]};print(json.dumps({k:v for k,v in report.items() if k!='discs'},indent=2),flush=True)
    if not a.write:return
    assert not OUT.exists() and not ART.exists();OUT.mkdir(parents=True);ART.mkdir(parents=True);preview.resize((744,672),Image.NEAREST).save(ART/'caption.png');(ART/'layout.json').write_text(json.dumps(layout,indent=2)+'\n');(OUT/'CMAKE._SP').write_bytes(c)
    from disc import file_table
    for d,src in images.items():
        for name in updates:assert get(src,name)==get(images[1],name)
        dest=OUT/f'Eberouge (En) v0.1.42 (Disc {d}).bin';update_disc(src,dest,updates)
        with src.open('rb') as bf,dest.open('rb') as nf:
            table=file_table(bf);assert table==file_table(nf);regions=[(r['lba']*2352,(r['lba']+math.ceil(r['size']/2048))*2352) for r in table if r['path'] in updates];bf.seek(0);nf.seek(0);off=0;changed=[]
            while True:
                b=bf.read(2352);n=nf.read(2352)
                if not b:assert not n;break
                if b!=n:assert any(lo<=off<hi for lo,hi in regions);changed.append(off//2352)
                off+=2352
        assert src.stat().st_size==dest.stat().st_size
        for name,data in updates.items():assert get(dest,name)==data
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii');report['discs'].append({'disc':d,'sha256':digest(dest),'bytes':dest.stat().st_size,'changed_sectors':changed,'all_other_raw_sectors_exact':True,'ISO_table_unchanged':True});print('Disc',d,'readback PASS',flush=True)
    (OUT/'questionnaire-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
