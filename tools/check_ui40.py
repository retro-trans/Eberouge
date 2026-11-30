"""Independent native-pixel/parity checks and original Japanese pagination proof."""
import argparse, hashlib, json, struct
from pathlib import Path
from build_ui33 import get
from formats import members, unpack, script_chunks
from extract_text import literals
from build import function_refs
from tim import parse
from cdsector import self_test
ROOT=Path(__file__).resolve().parents[1]

def pagination():
    from test_font_engine34 import CPU, GP, ARGS, M, UC_HOOK_CODE, Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN
    from vwf import _asm
    import test_dialogue_queue36 as parser
    class OriginalCPU(CPU):
        def __init__(self,exe):
            self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);self.u.mem_map(0,0x200000);self.put(0x80010000,exe[2048:]);self.u.reg_write(M.UC_MIPS_REG_GP,GP)
            self.uploads=[];self.clears=[];self.syncs=0;self.bios=[];self.fallback=False
            self.stubs={0x80033EF4:self.upload,0x80033DC4:self.clear,0x80033C30:self.sync,0x80032E28:self.bios_font}
            for p in self.stubs:self.put(p,_asm('jr $ra\nnop',p))
            self.put(0x801C0000,bytes([0x55,0xaa])*20000);self.u.hook_add(UC_HOOK_CODE,self.hook)
    raw=(ROOT/'work/source/scripts/EVNN101._SP').read_bytes();source={s.offset:s for s in literals(raw)};ids=[0xec8,0xeec,0xf14]
    calls=function_refs(raw,list(script_chunks(raw)));assert calls[0xf3a]=='message' and raw[0xf34:0xf3a]==bytes.fromhex('290400000080')
    original_arc=get(ROOT/'Eberouge (Japan) (Disc 1).bin','SCRIPT.ARC');source_member=next(m for m in members(original_arc) if m.name=='EVNN101._SP');assert unpack(original_arc[source_member.offset:source_member.offset+source_member.size])==raw
    original=get(ROOT/'Eberouge (Japan) (Disc 1).bin','SLPS_008.44');current=get(ROOT/'work/output/Eberouge (En) v0.1.39 (Disc 1).bin','SLPS_008.44')
    # Actual original message loop adds LF after each ordinary argument.
    assert original[0x80024f30-0x8000f800:0x80024f40-0x8000f800]==current[0x80024f30-0x8000f800:0x80024f40-0x8000f800]
    pointer=struct.unpack_from('<h',original,0x80024f34-0x8000f800)[0]+0x80070000
    assert original[pointer-0x8000f800]==10
    arc=get(ROOT/'work/output/Eberouge (En) v0.1.39 (Disc 1).bin','SCRIPT.ARC');m=next(m for m in members(arc) if m.name=='EVNN101._SP');built=unpack(arc[m.offset:m.offset+m.size]);base=next(script_chunks(built))[1]+6
    english=[]
    for off in ids:
        pos=base+struct.unpack_from('<I',built,source[off].fixup)[0];english.append(built[pos:built.index(0,pos)])
    assert english==[b'But will I be all right',b'joining when I know',b'so little about history?']
    cases=[];original_constructor=parser.CPU
    try:
        for n in [1,9,12]:
            for label,exe,ctor,rows,name in [('original',original,OriginalCPU,[source[i].text.encode('cp932') for i in ids],bytes.fromhex('8260')*n),('English39',current,CPU,english,b'A'*n)]:
                parser.CPU=ctor;text=name+b'\n'+b'\n'.join(rows)+b'\n';r=parser.run(exe,text);last=r['last'];assert last['state']==4 and text[last['reader']:]==rows[2]+b'\n'
                cases.append({'version':label,'name_glyphs':n,'pending_bytes':last['pending'],'last_line_complete_in_queue':True,'state':last['state']})
    finally:parser.CPU=original_constructor
    return {'source_script_sha256':hashlib.sha256(raw).hexdigest(),'source_call':'EVNN101:00F3A','source_argument_count':4,'source_dialogue_rows':3,'window_rows':3,'speaker_name_rows':1,'complete_English_sentence':'But will I be all right joining when I know so little about history?','result':'Original and English both wait before the third dialogue row; complete ending remains queued. No translation or runtime change needed.','CPU_cases':cases,'limits':'Actual original parser executed with GPU/BIOS leaves modeled; a bounded surrogate name occupies one row. Native English pages checked separately.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=ROOT/'work/source/ui40-static-v2/checks.json';report=json.loads((ROOT/'work/source/ui40-candidate-v1/ui-build.json').read_text());results=[]
    allowed={'PICBG.ARC':{'BGSAVE._TI','OPBIRTH._TI','T_DES._TI'},'PICWI.ARC':{'B_SAVE._TI'}}
    for disc in (1,2):
        before=ROOT/f'work/output/Eberouge (En) v0.1.39 (Disc {disc}).bin';after=ROOT/f'work/source/ui40-candidate-v1/Eberouge (En) v0.1.40 (Disc {disc}).bin';changes={}
        for arc,names in allowed.items():
            ba=get(before,arc);na=get(after,arc);bms={m.name:m for m in members(ba)};nms={m.name:m for m in members(na)};assert bms.keys()==nms.keys();changed=[]
            for name,m in bms.items():
                n=nms[name];b=ba[m.offset:m.offset+m.size];v=na[n.offset:n.offset+n.size]
                if b==v:continue
                assert name in names;changed.append(name);b=unpack(b);v=unpack(v);bt=parse(b,0);nt=parse(v,0);assert len(b)==len(v) and b[:bt['data_off']]==v[:nt['data_off']]
                rects=next(r['rectangles'] for r in report['art'] if r['member']==name)
                for y in range(bt['h']):
                    for x in range(bt['w']):
                        at=y*bt['w']+x
                        if bt['bpp']==16:bv=struct.unpack_from('<H',bt['data'],at*2)[0];nv=struct.unpack_from('<H',nt['data'],at*2)[0]
                        else:bv=bt['clut'][0][bt['data'][at]];nv=nt['clut'][0][nt['data'][at]]
                        assert bv&0x8000==nv&0x8000
                        if bv!=nv:assert any(l<=x<r and t<=y<b for l,t,r,b in rects)
            assert set(changed)==names;changes[arc]=changed
        sectors=report['discs'][disc-1]['changed_sectors'];results.append({'disc':disc,'changed_members':changes,'changed_raw_sectors':len(sectors),'TIM_geometry_header_palette_STP_outside_pixels_exact':True})
        if a.write:assert self_test(after,sectors)==len(sectors);results[-1]['all_changed_EDC_ECC']='PASS'
    proof=pagination();result={'version':'0.1.40','status':'PASS','discs':results,'pagination':proof,'scope':'Artwork-only delta; executable/scripts/audio/movie bytes remain exact39, original sentence page boundary retained.'}
    print(json.dumps({'output':str(out),**result},indent=2),flush=True)
    if a.write:assert not out.exists();out.parent.mkdir(parents=True);out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
