"""Native temporary creation captions around the existing blocking voice calls."""
import argparse, hashlib, json, math, struct
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from build_ui33 import get, digest
from build import function_refs, update_disc
from formats import members, unpack, pack, script_chunks
from build_readability38 import compact
from tim import parse, to_image
import creation, font_art34, title_refresh33
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/source/timed41-candidate-v1';ART=ROOT/'work/ui/timed41-v1'
ROWS=[('OPNAMEA._TI','v11711',0x29b,0x2d6),('OPNAMEB._TI','v11712',0x3a9,0x3e4),('OPNAMEC._TI','v11713',0x4b5,0x4f0),('OPBIRTH._TI','v11710',0x5a5,0x5e0),('OPDECIDE._TI','v11714',0x6cf,0x70a)]
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(a,n):
    m=next(m for m in members(a) if m.name==n);return unpack(a[m.offset:m.offset+m.size])

def clean(data,name):
    def edit(im):
        d=ImageDraw.Draw(im)
        if name=='OPDECIDE._TI':
            d.rounded_rectangle((90,136,229,163),radius=3,fill=(14,18,37),outline=(105,88,118));d.text((160,145),'Confirm details',font=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),12),fill=(255,249,234),anchor='mt',stroke_width=1,stroke_fill=(0,0,0))
        else:d.rectangle((0,17,319,34),fill=(14,18,37))
    return creation._background(data,edit)

def caption(template,text,confirmation=False,birthday=False):
    t=parse(template,0);assert (t['w'],t['h'],t['bpp'])==(168,224,8)
    canvas=Image.new('RGB',(320,224),(14,18,37));d=ImageDraw.Draw(canvas);font=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),14 if birthday else 12)
    assert font.getlength(text)<=300;rect=(90,136,230,164) if confirmation else (0,17,320,35)
    d.text((160,145 if confirmation else 18 if birthday else 20),text,font=font,fill=(255,249,234),anchor='mt',stroke_width=1,stroke_fill=(0,0,0))
    palette=[0]*256
    # Index0 transparent; colored pixels opaque. Black uses the native STP bit.
    colors=[(14,18,37)]+[tuple((a*(15-i)+b*i)//15 for a,b in zip((14,18,37),(255,249,234))) for i in range(16)]+[(0,0,0)]
    for i,c in enumerate(colors,1):palette[i]=sum(((v*31+127)//255)<<(5*k) for k,v in enumerate(c)) or 0x8000
    output=[]
    for side,origin,lo,hi in [('L',0,0,160),('R',152,160,320)]:
        pixels=bytearray(168*224);cache={}
        for y in range(rect[1],rect[3]):
            for x in range(max(lo,rect[0]),min(hi,rect[2])):
                color=canvas.getpixel((x,y))
                if color not in cache:cache[color]=1+min(range(len(colors)),key=lambda i:sum((a-b)**2 for a,b in zip(color,colors[i])))
                pixels[y*168+x-origin]=cache[color]
        result=bytearray(template);struct.pack_into('<256H',result,20,*palette);result[t['data_off']:t['end']]=pixels;output.append((side,bytes(result)))
    return output,canvas,rect

def begin_script(source):
    chunks=list(script_chunks(source));_,start,size=chunks[0];base=start+6;end=start+size;funcs=function_refs(source,chunks);revised=bytearray(source[:end]);pool=bytearray();added={};removed=set();changes=[]
    def integer(n):return b'\x29'+struct.pack('<I',n)
    def call(fn,args):
        blob=bytearray()
        for arg in args:
            if isinstance(arg,str):
                val=arg.encode('ascii')+b'\0';pos=end+len(pool)+len(blob)+3-base;blob+=b'\x10'+struct.pack('<H',len(val))+val+b'\x22\0'+struct.pack('<I',pos)+b'\x28\0'
            else:blob+=integer(arg)
        blob+=integer(len(args));ref=end+len(pool)+len(blob)+1;blob+=b'\x80'+bytes(4);added[ref]=fn;blob+=b'\x2a\0'
        if args:blob+=b'\x31\x0f'+struct.pack('<I',4*len(args))
        return blob
    for i,(bg,voice,show,hide) in enumerate(ROWS,1):
        for ref,operation in [(show,'show'),(hide,'hide')]:
            assert source[ref-1:ref+4]==b'\x80'+bytes(4);assert funcs[ref]==('fadein' if operation=='show' else 'decideinput' if i==5 else 'birthinput' if i==4 else 'nameinput')
            block=end+len(pool);prefix=bytearray()
            # call() calculates literal/fixup locations at current pool position.
            for side,x in [('L',84),('R',236)]:
                prefix_call=call('shcha' if operation=='show' else 'delcha',[f'vc41{i:02d}{side.lower()}',x,0,0] if operation=='show' else [f'vc41{i:02d}{side.lower()}',0]);pool.extend(prefix_call);prefix+=prefix_call
            original_ref=end+len(pool)+1;added[original_ref]=funcs[ref];pool+=b'\x80'+bytes(4)+b'\x11'+struct.pack('<I',ref+4-base);revised[ref-1:ref+4]=b'\x11'+struct.pack('<I',block-base);removed.add(ref)
            changes.append({'screen':i,'voice':voice,'operation':operation,'source_ref':hex(ref),'original_function':funcs[ref],'block_pc':block-base,'return_pc':ref+4-base})
    pool+=bytes(-len(pool)%4);newcode=bytes(revised[start:end]+pool);refs=defaultdict(list)
    for ref,fn in funcs.items():
        if ref not in removed:refs[fn].append(ref-base)
    for ref,fn in added.items():refs[fn].append(ref-base)
    rebuilt=[]
    for tag,pos,length in chunks[1:]:
        if tag!=b'FUNC':rebuilt.append(source[pos-8:pos+length]);continue
        data=b''.join(fn.encode()+b'\0'+b''.join(struct.pack('<I',x) for x in sorted(sites))+bytes(4) for fn,sites in refs.items())+b'\0';rebuilt.append(b'FUNC'+struct.pack('<I',len(data))+data)
    result=b'SCRP'+bytes(4)+b'CODE'+struct.pack('<I',len(newcode))+newcode+b''.join(rebuilt)+b'TERM';result=result[:4]+struct.pack('<I',len(result)-8)+result[8:]
    assert (next(script_chunks(result))[2]-6)%4==0
    actual=function_refs(result,list(script_chunks(result)));assert len(actual)==len(funcs)+20 and all(actual.get(ref)==fn for ref,fn in added.items())
    allowed=set(range(4,8))|set(range(12,16))|{p for ref in removed for p in range(ref-1,ref+4)}
    assert all(p in allowed or result[p]==source[p] for p in range(end))
    return result,{'source_sha256':sha(source),'sha256':sha(result),'new_calls':20,'original_voice_calls_and_operands_exact':True,'original_CODE_bytes_except_ten_five_byte_jumps_exact':True,'original_branch_addresses_retained':True,'CODE_added_bytes':len(pool),'wrappers':changes}

def portraits(old,new):
    original=list(members(old));records={m.name:(old[m.table_offset:m.table_offset+28],old[m.offset:m.offset+m.size]) for m in original}
    for name,blob in new.items():assert name not in records;records[name]=(struct.pack('<16sIII',name.encode(),len(blob),0,0),blob)
    # Reuse only byte-identical blank eye/mouth payloads introduced in33.
    alias={sha(old[m.offset:m.offset+m.size]) for m in original if m.name.startswith('SB00') and (m.name.endswith('K._TI') or m.name.endswith('M._TI'))};assert len(alias)==2
    table=(8+28*len(records)+2047)&~2047;out=bytearray(table);out[:8]=old[:8];struct.pack_into('<H',out,6,len(records));shared={};aliases=[]
    for index,(name,(record,blob)) in enumerate(sorted(records.items())):
        h=sha(blob)
        if h in alias and h in shared:offset=shared[h];aliases.append(name)
        else:offset=len(out);out+=blob;out+=bytes(-len(out)%2048);shared[h]=offset
        entry=bytearray(record);struct.pack_into('<I',entry,24,offset);out[8+index*28:8+(index+1)*28]=entry
    used=len(out);assert used<=len(old),(used,len(old));out+=bytes(len(old)-used);result=bytes(out);ms={m.name:m for m in members(result)}
    for name,(record,blob) in records.items():m=ms[name];assert result[m.offset:m.offset+m.size]==blob and m.size==len(blob)
    return result,{'records':len(ms),'new_records':len(new),'byte_identical_blank_aliases':aliases,'used_bytes':used,'archive_bytes':len(old),'original_compressed_payloads_exact':True,'all_names_sorted':True}

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();images={d:ROOT/f'work/output/Eberouge (En) v0.1.40 (Disc {d}).bin' for d in (1,2)}
    for r in json.loads((ROOT/'docs/reviews/v0.1.40.json').read_text())['validation']['image_checksums']:assert digest(images[r['disc']])==r['patched_sha256']
    bg=get(images[1],'PICBG.ARC');ch=get(images[1],'PICCH.ARC');scripts=get(images[1],'SCRIPT.ARC');text=json.loads((ROOT/'work/translation/en/ui/creation-voice39.en.json').read_text());edits={};newchar={};previews=[];layout=[]
    for i,(name,voice,show,hide) in enumerate(ROWS,1):
        old=raw(bg,name);cleaned=clean(old,name);m=next(m for m in members(bg) if m.name==name);edits[name]=pack(cleaned,bg[m.offset+4:m.offset+8]);halves,canvas,rect=caption(raw(ch,'SB0001._TI'),text[voice],i==5,i==4)
        for side,data in halves:
            prefix=f'VC41{i:02d}{side}';newchar[prefix+'._TI']=pack(data,b'TIM\0')
            for suffix in ['K','M']:
                m=next(m for m in members(ch) if m.name=='SB0001'+suffix+'._TI');newchar[prefix+suffix+'._TI']=ch[m.offset:m.offset+m.size]
        im=to_image(parse(cleaned,0));im.paste(canvas.crop(rect),(rect[0],rect[1]));previews.append((name+'-during.png',im));previews.append((name+'-after.png',to_image(parse(cleaned,0))));layout.append({'screen':i,'background':name,'voice':voice,'text':text[voice],'rectangle':rect,'sprite_names':[f'VC41{i:02d}L',f'VC41{i:02d}R'],'positions':[[84,0],[236,0]],'native_sprite_geometry':[168,224,8]})
    m=next(m for m in members(bg) if m.name=='T_DES._TI');title=font_art34.scope(title_refresh33)['background'](title_refresh33.source('PICBG.ARC','T_DES._TI'),'0.1.41');edits[m.name]=pack(title,bg[m.offset+4:m.offset+8]);backgrounds=compact(bg,edits);characters,charplan=portraits(ch,newchar)
    begin,scriptplan=begin_script(raw(scripts,'BEGIN._SP'));m=next(m for m in members(scripts) if m.name=='BEGIN._SP');scriptarc=compact(scripts,{'BEGIN._SP':pack(begin,scripts[m.offset+4:m.offset+8])});updates={'PICBG.ARC':backgrounds,'PICCH.ARC':characters,'SCRIPT.ARC':scriptarc}
    plan={'version':'0.1.41','output':str(OUT),'captions':layout,'script':scriptplan,'characters':charplan,'scope':'Two original character slots, native show/delete calls around existing blocking voice prompts. No executable, timer, input-wait, voice, movie, save or allocation-reservation changes. Extra caption loads complete before original fade/voice; clear before original input.'}
    print(json.dumps(plan,indent=2),flush=True)
    if not a.write:return
    assert not OUT.exists() and not ART.exists();OUT.mkdir(parents=True);ART.mkdir(parents=True)
    for name,im in previews:im.resize((960,672),Image.NEAREST).save(ART/name)
    (ART/'layout.json').write_text(json.dumps(plan,indent=2)+'\n');(OUT/'BEGIN._SP').write_bytes(begin);report={**plan,'discs':[]}
    from disc import file_table
    for d,src in images.items():
        for name in updates:assert get(src,name)==get(images[1],name)
        dest=OUT/f'Eberouge (En) v0.1.41 (Disc {d}).bin';update_disc(src,dest,updates)
        with src.open('rb') as bf,dest.open('rb') as nf:
            table=file_table(bf);assert table==file_table(nf);regions=[(r['lba']*2352,(r['lba']+math.ceil(r['size']/2048))*2352) for r in table if r['path'] in updates];bf.seek(0);nf.seek(0);offset=0;changed=[]
            while True:
                b=bf.read(2352);n=nf.read(2352)
                if not b:assert not n;break
                if b!=n:assert any(lo<=offset<hi for lo,hi in regions);changed.append(offset//2352)
                offset+=2352
        assert src.stat().st_size==dest.stat().st_size
        for name,data in updates.items():assert get(dest,name)==data
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii');report['discs'].append({'disc':d,'sha256':digest(dest),'bytes':dest.stat().st_size,'changed_sectors':changed,'all_other_raw_sectors_exact':True,'ISO_table_unchanged':True});print('Disc',d,'readback PASS',flush=True)
    (OUT/'timed-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
