"""Native introduction caption sprites; source voice operands remain untouched.

Use only after the companion native ABI/slot tests and runtime preview pass.
Default emits a read-only plan; --write creates review assets, not disc images.
"""
import argparse,hashlib,json,struct
from collections import defaultdict
from pathlib import Path
from PIL import Image,ImageDraw
from build import function_refs
from extract_text import literals
from formats import members,unpack,pack,replace_members,script_chunks
from tim import parse,to_image
from title import font

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/ui/character-intros-v0133-v3'
CUES=ROOT/'work/translation/en/character-intros/final-v1/intro-cue-plan.en.json'
SOURCE_SHA='ed45cd7e4907c3db8ad660e94683a13fafe695bae3c8ea93d32a27c5efe1077f'
def sha(b):return hashlib.sha256(b).hexdigest()
def cues():
    assert sha(CUES.read_bytes())=='e4cfd210ffd2e6bd1e818395f37191420c895bec8fc5191729eadba5f76dd515'
    rows=json.loads(CUES.read_text(encoding='utf-8'))['introductions']
    assert len(rows)==16 and len({r['voice'] for r in rows})==16
    return rows
def raw_member(archive,name):
    r=next(r for r in members(archive) if r.name==name)
    return unpack(archive[r.offset:r.offset+r.size])

def script(source):
    assert sha(source)==SOURCE_SHA,'Intro script differs; explicit rebase required'
    chunks=list(script_chunks(source));_,start,size=chunks[0];base=start+6;end=start+size
    funcs=function_refs(source,chunks);ordered=sorted(funcs.items());lits=list(literals(source))
    revised=bytearray(source[:end]);pool=bytearray();removed=set();added={};changes=[]
    def integer(n):return b'\x29'+struct.pack('<I',n)
    def call(fn,args):
        blob=bytearray()
        for arg in args:
            if isinstance(arg,str):
                value=arg.encode('ascii')+b'\0';offset=end+len(pool)+len(blob)+3-base
                blob+=b'\x10'+struct.pack('<H',len(value))+value+b'\x22\x00'+struct.pack('<I',offset)+b'\x28\x00'
            else:blob+=integer(arg)
        blob+=integer(len(args));ref=end+len(pool)+len(blob)+1
        blob+=b'\x80'+bytes(4);added[ref]=fn
        blob+=b'\x2a\x00'
        if args:blob+=b'\x31\x0f'+struct.pack('<I',4*len(args))
        return blob
    def wrap(ref,fn,args):
        assert source[ref-1:ref+4]==b'\x80'+bytes(4)
        block=end+len(pool);native=funcs[ref]
        assert native=={'shcha':'fadein','delcha':'loadbg'}[fn]
        prefix=call(fn,args);original_ref=end+len(pool)+len(prefix)+1
        added[original_ref]=native
        # Native original call and original argument/result cleanup stay paired.
        # Added call removes only its own arguments above the original call frame.
        pool.extend(prefix+b'\x80'+bytes(4)+b'\x11'+struct.pack('<I',ref+4-base))
        revised[ref-1:ref+4]=b'\x11'+struct.pack('<I',block-base);removed.add(ref)
        changes.append({'source_ref':hex(ref),'original':native,'added':fn,'args':args,
                        'block_pc':hex(block-base),'return_pc':hex(ref+4-base)})
    for i,row in enumerate(cues(),1):
        voice=next(l for l in lits if l.text.startswith('%v:'+row['voice']+','))
        prior=[(o,f) for o,f in ordered if o<voice.offset]
        fade=next(o for o,f in reversed(prior) if f=='fadein')
        card=next(l for l in lits if l.text.lower()==row['card'][:-4].lower())
        bg=next(o for o,f in ordered if o>card.offset and f=='loadbg')
        name='sb%04d'%i
        wrap(fade,'shcha',[name,160,0,0]);wrap(bg,'delcha',[name,0])
    pool.extend(bytes(-len(pool)%4));newcode=bytes(revised[start:end]+pool)
    rebuilt=[]
    for tag,position,length in chunks[1:]:
        if tag!=b'FUNC':
            header_size=length+8 if tag!=b'NVAR' else length+8
            rebuilt.append(source[position-8:position+length]);continue
        refs=defaultdict(list)
        for ref,fn in funcs.items():
            if ref not in removed:refs[fn].append(ref-base)
        for ref,fn in added.items():refs[fn].append(ref-base)
        data=b''.join(fn.encode('ascii')+b'\0'+b''.join(struct.pack('<I',x) for x in sorted(addresses))+bytes(4)
                      for fn,addresses in refs.items())+b'\0'  # Native loader's empty-name terminator.
        assert len(data)==length+32*4
        rebuilt.append(b'FUNC'+struct.pack('<I',len(data))+data)
    result=b'SCRP'+bytes(4)+b'CODE'+struct.pack('<I',len(newcode))+newcode+b''.join(rebuilt)+b'TERM'
    result=result[:4]+struct.pack('<I',len(result)-8)+result[8:]
    assert (next(script_chunks(result))[2]-6)%4==0
    actual=function_refs(result,list(script_chunks(result)))
    assert len(actual)==len(funcs)+32 and all(actual.get(ref)==fn for ref,fn in added.items())
    assert all(ref not in actual for ref in removed)
    for literal in lits:
        assert result[literal.offset:literal.fixup+4]==source[literal.offset:literal.fixup+4]
    allowed={x for ref in removed for x in range(ref-1,ref+4)}|set(range(4,8))|set(range(12,16))
    assert all(x in allowed or result[x]==source[x] for x in range(end))
    return result,{'source_sha256':sha(source),'script_sha256':sha(result),'voice_directives_unchanged':True,
                   'original_string_operands_unchanged':True,'original_branch_addresses_preserved':True,
                   'new_script_calls':32,'captions':16,'wrappers':changes,'code_bytes_added':len(pool),
                   'method':'Second native portrait sprite before original fade-in; delete after voice/fade before LDBG load. No message paging or new input.'}

def patch_scripts(archive):
    old=raw_member(archive,'L_DEMO2._SP');new,plan=script(old)
    m=next(m for m in members(archive) if m.name=='L_DEMO2._SP')
    result=replace_members(archive,{'L_DEMO2._SP':pack(new,archive[m.offset+4:m.offset+8])})
    return result,plan

def sprite(template,text=None):
    t=parse(template,0);assert t['bpp']==8 and len(t['clut'])==1
    assert len(t['clut'][0])==256 and t['data_off']==544
    result=bytearray(template);data=bytearray(t['w']*t['h']);lines=[]
    palette=[0]*256
    dark=(16,20,32);white=(250,244,228)
    def color(rgb):return 0x8000|sum(((v*31+127)//255)<<(5*i) for i,v in enumerate(rgb))
    palette[1]=color(dark)
    for n in range(16):palette[n+2]=color(tuple((a*(15-n)+b*n)//15 for a,b in zip(dark,white)))
    palette[18]=color((212,151,170))
    if text:
        assert (t['w'],t['h'])==(168,224)
        f=font(12)
        assert sha(Path(f.path).read_bytes())=='4d59199834e7439c67ea4949407639961060b21b173833f566eb60ac6fd8f5af'
        measure=ImageDraw.Draw(Image.new('L',(1,1)))
        for word in text.split(' '):
            trial=(lines[-1]+' '+word) if lines else word
            if lines and measure.textbbox((0,0),trial,font=f)[2]<=152:lines[-1]=trial
            else:lines.append(word)
        assert len(lines)<=4 and all(measure.textbbox((0,0),line,font=f)[2]<=152 for line in lines)
        top=224-(len(lines)*15+10)
        data[top*168:]=bytes([1])*((224-top)*168)
        data[top*168:(top+1)*168]=bytes([18])*168
        mask=Image.new('L',(168,224));draw=ImageDraw.Draw(mask)
        for n,line in enumerate(lines):draw.text((84,top+4+n*15),line,font=f,fill=255,anchor='mt')
        for y in range(top+1,224):
            for x in range(168):
                value=mask.getpixel((x,y))
                if value:data[y*168+x]=2+(value*15+127)//255
    struct.pack_into('<256H',result,20,*palette)
    result[t['data_off']:t['end']]=data
    assert len(result)==len(template) and result[:20]==template[:20]
    assert result[532:t['data_off']]==template[532:t['data_off']]
    return bytes(result),lines

def patch_portraits(archive):
    # Native directory has enough untouched padding for all48 additional names.
    assert sha(archive)=='b2e96ec4225643cff48123139c107887a433ff9e86f0e671b3f8bd7c0744d876'
    index=list(members(archive));enddir=8+len(index)*28
    assert len(index)==1842 and min(m.offset for m in index)-enddir>=48*28
    assert not any(m.name.startswith('SB00') for m in index)
    result=bytearray(archive);records=[];layouts=[]
    templates={suffix:raw_member(archive,'NN901D'+suffix+'._TI') for suffix in ('','K','M')}
    for n,row in enumerate(cues(),1):
        for suffix in ('','K','M'):
            raw,lines=sprite(templates[suffix],row['english'] if not suffix else None)
            blob=pack(raw,b'TIM\0');offset=(len(result)+2047)&~2047;result.extend(bytes(offset-len(result)));result.extend(blob)
            name='SB%04d%s._TI'%(n,suffix)
            records.append(struct.pack('<16sIII',name.encode('ascii'),len(blob),0,offset))
            if not suffix:layouts.append({'voice':row['voice'],'resource':name,'english':row['english'],'lines':lines,'font_size':12,'sha256':sha(raw)})
    # Native1A618/1A790 use binary search, so inserted records must be sorted.
    # Preserve each original record and data extent, allowing its directory row
    # index to move. Append-only names fail the native search.
    combined=[archive[m.table_offset:m.table_offset+28] for m in index]+records
    combined.sort(key=lambda row:row[:16].split(b'\0',1)[0])
    for i,record in enumerate(combined):result[8+i*28:8+(i+1)*28]=record
    struct.pack_into('<H',result,6,len(index)+len(records));result.extend(bytes(-len(result)%2048))
    parsed=list(members(result));assert len(parsed)==1890
    assert all(a.name<b.name for a,b in zip(parsed,parsed[1:]))
    by_name={m.name:m for m in parsed}
    for old in index:
        new=by_name[old.name]
        assert (old.offset,old.size)==(new.offset,new.size)
        assert result[new.table_offset:new.table_offset+28]==archive[old.table_offset:old.table_offset+28]
        assert result[old.offset:old.offset+old.size]==archive[old.offset:old.offset+old.size]
    return bytes(result),layouts

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    arc=(ROOT/'work/source/d1/SCRIPT.ARC').read_bytes();new,plan=patch_scripts(arc)
    art,layouts=patch_portraits((ROOT/'work/source/d1/PICCH.ARC').read_bytes())
    print(json.dumps({'plan':plan,'layouts':layouts},indent=2),flush=True)
    if not a.write:return
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'intro-plan.json').write_text(json.dumps({'plan':plan,'layouts':layouts},indent=2)+'\n',encoding='utf-8')
    (OUT/'L_DEMO2._SP').write_bytes(raw_member(new,'L_DEMO2._SP'))
    for row in layouts:
        raw=raw_member(art,row['resource']);to_image(parse(raw,0)).resize((504,672),Image.Resampling.NEAREST).save(OUT/(row['resource']+'.png'))

if __name__=='__main__':main()
