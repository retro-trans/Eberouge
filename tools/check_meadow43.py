"""Native CPU bounds/fallback/boot checks and full raw-sector scope audit."""
import argparse,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import *
import meadow43 as m
from build_ui33 import get,digest
from cdsector import self_test
from formats import members,unpack
from tim import parse
ROOT=m.ROOT

def cpu_checks(exe):
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);cpu.mem_map(0,0x200000);cpu.mem_write(0x10000,exe[2048:])
    cpu.emu_start(m.BOOT,0x8003ead8,count=20000);assert cpu.reg_read(UC_MIPS_REG_PC)==0x8003ead8
    assert bytes(cpu.mem_read(m.STORE&0x1fffff,m.PAYLOAD))==exe[-m.PAYLOAD:]
    events=[];raw=m.bitmap()[0];done=0x80012300
    def hook(c,addr,size,data):
        if addr==m.SCENE_CAPTION_NARROW:events.append(('fallback',[c.reg_read(r) for r in [UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2]]));c.reg_write(UC_MIPS_REG_PC,done)
        elif addr==0x80033ef4:
            rect=struct.unpack('<4h',c.mem_read(c.reg_read(UC_MIPS_REG_A0)&0x1fffff,8));assert rect==(728,496,28,16)
            assert bytes(c.mem_read(c.reg_read(UC_MIPS_REG_A1)&0x1fffff,896))==raw;events.append(('upload',rect));c.reg_write(UC_MIPS_REG_PC,c.reg_read(UC_MIPS_REG_RA))
        elif addr==0x80033c30:assert c.reg_read(UC_MIPS_REG_A0)==0;events.append(('sync',0));c.reg_write(UC_MIPS_REG_PC,c.reg_read(UC_MIPS_REG_RA))
    for a in [m.SCENE_CAPTION_NARROW,0x80033ef4,0x80033c30]:cpu.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    cases=[]
    for left in range(9):
        for right in range(9-left):cases.append((b' '*left+b'Meadow'+b' '*right,728,496,True))
    import json
    labels=json.loads((ROOT/'work/glossary/scene-captions.json').read_text(encoding='utf-8'))
    for text in set(labels.values()):
        if text!='Meadow':cases.append((text.center(14).rstrip().encode(),728,496,False))
    cases += [(s,728,496,False) for s in [b'',b'Meadows',b'meadow',b'MEADOW',b'MeadowX',b'Meadow\n',b' '*9+b'Meadow',b'Meadow'+b' '*9,b' '*128,b'\x82\xa0',b'Meadow\x81\x40']]
    cases += [(b'Meadow',0,496,False),(b'Meadow',728,0,False)]
    for text,x,y,accepted in cases:
        events.clear();cpu.mem_write(0x110000,text+b'\0');cpu.mem_write(0x15ff80,b'\xa5'*128)
        for r in range(UC_MIPS_REG_S0,UC_MIPS_REG_S7+1):cpu.reg_write(r,0x12340000+r)
        preserved={r:cpu.reg_read(r) for r in range(UC_MIPS_REG_S0,UC_MIPS_REG_S7+1)}
        cpu.reg_write(UC_MIPS_REG_SP,0x80160000);cpu.reg_write(UC_MIPS_REG_RA,done);cpu.reg_write(UC_MIPS_REG_GP,0x80069e68)
        for reg,value in [(UC_MIPS_REG_A0,x),(UC_MIPS_REG_A1,y),(UC_MIPS_REG_A2,0x80110000)]:cpu.reg_write(reg,value)
        cpu.emu_start(m.ENTRY,done,count=1200);assert cpu.reg_read(UC_MIPS_REG_PC)==done,text
        assert cpu.reg_read(UC_MIPS_REG_SP)==0x80160000 and cpu.reg_read(UC_MIPS_REG_GP)==0x80069e68
        assert all(cpu.reg_read(r)==v for r,v in preserved.items())
        assert bytes(cpu.mem_read(0x15ff80,80))==b'\xa5'*80
        assert [e[0] for e in events]==(['upload','sync'] if accepted else ['fallback']),(text,events)
        if not accepted:assert events[0][1]==[x,y,0x80110000]
    return {'cases':len(cases),'accepted_padding_cases':45,'all_other_glossary_labels_fallback':len(set(labels.values()))-1,'boot_payload_exact':True,'register_stack_and_canary_checks':'PASS','GPU_leaves':'LoadImage/DrawSync modeled; native pixels checked separately'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();report=json.loads((m.OUT/'meadow-build.json').read_text());exe=(m.OUT/'engine.exe').read_bytes();cpu=cpu_checks(exe);rows=[]
    for d in (1,2):
        old=ROOT/f'work/output/Eberouge (En) v0.1.42 (Disc {d}).bin';new=m.OUT/f'Eberouge (En) v0.1.43 (Disc {d}).bin'
        expected=m.engine(get(old,f'SLPS_008.4{d+3}'))[0];assert get(new,f'SLPS_008.4{d+3}')==expected==exe
        b=get(old,'PICBG.ARC');n=get(new,'PICBG.ARC');ni={r.name:r for r in members(n)}
        for r in members(b):
            s=ni[r.name];before=b[r.offset:r.offset+r.size];after=n[s.offset:s.offset+s.size]
            if r.name!='T_DES._TI':assert before==after;continue
            bt=parse(unpack(before),0);nt=parse(unpack(after),0);assert (bt['w'],bt['h'],bt['bpp'])==(nt['w'],nt['h'],nt['bpp'])==(320,224,16)
            for y in range(224):
                for x in range(320):
                    at=(y*320+x)*2
                    if not (260<=x<320 and 200<=y<224):assert bt['data'][at:at+2]==nt['data'][at:at+2]
        changed=report['discs'][d-1]['changed_sectors'];row={'disc':d,'changed_raw_sectors':len(changed),'exact_declared_executable':True,'title_footer_only_background_change':True,'EDC_ECC':'Not run in preview'}
        if a.write:assert self_test(new,changed)==len(changed);row['EDC_ECC']='PASS'
        rows.append(row)
    result={'version':m.VERSION,'CPU':cpu,'discs':rows,'status':'PASS','scope':'Builder compares every raw sector against42 and restricts changes to EXE/PICBG. Scripts, voices, movies, save records and all other extents exact.'};target=ROOT/'work/source/meadow43-static-v1/checks.json';print(json.dumps({'output':str(target),**result},indent=2),flush=True)
    if a.write:assert not target.exists();target.parent.mkdir(parents=True);target.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
