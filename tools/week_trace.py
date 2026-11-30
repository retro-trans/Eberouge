"""Trace native weekly lesson headings, page waits and background changes."""
import hashlib,json,struct,sys
from pathlib import Path
import plan_runtime35 as runtime
from debug import PC,PAD_RETURN,DIALOGUE_GP,VM_CONTEXT_PTR
from build import function_refs
from formats import script_chunks
from build_ui33 import get
from capstone import Cs,CS_ARCH_MIPS,CS_MODE_MIPS32,CS_MODE_LITTLE_ENDIAN
ROOT=Path(__file__).resolve().parents[1]
MONO=0x800250AC;OVERFLOW=0x8001DBD8

def trace(r,polls,take,report,save):
    image=ROOT/'work/output/Eberouge (En) v0.1.35 (Disc 1).bin'
    exe=get(image,'SLPS_008.44');base=0x8000F800
    ptr=base+exe.find(b'loadbg\0');sites=[]
    for at in range(2048,len(exe)-8,4):
        if struct.unpack_from('<I',exe,at)[0]==ptr:sites.append(struct.unpack_from('<I',exe,at+4)[0])
    assert len(sites)==1;loadbg=sites[0]
    events=[];report['weekly_trace']=events;buttons=0;overflows=0;heading=0;stages=0
    def queue():
        return {'column':struct.unpack('<h',r.read(DIALOGUE_GP+0xC1C,2))[0],
            'row':struct.unpack('<h',r.read(DIALOGUE_GP+0xC20,2))[0],
            'pending_write_read':list(struct.unpack('<5H',r.read(DIALOGUE_GP+0xC40,10))),
            'state':struct.unpack('<h',r.read(DIALOGUE_GP+0xC4C,2))[0]}
    def string(p):return r.read(p,160).split(b'\0',1)[0]
    def context():
        c=struct.unpack('<I',r.read(VM_CONTEXT_PTR,4))[0];raw=r.read(c,0x80)
        return {'code_size':struct.unpack_from('<I',raw,0x20)[0],'pc':hex(struct.unpack_from('<I',raw,0x3c)[0]),'code':hex(struct.unpack_from('<I',raw,0x28)[0])}
    for address in (MONO,OVERFLOW,loadbg,PAD_RETURN):r.breakpoint(address)
    try:
        for tick in range(16000):
            regs=r.run();pc=regs[PC]
            if pc==PAD_RETURN:
                # Observe a native wait for several polls before pressing.
                if buttons%16<4:r.setreg(2,regs[2]|0x20)
                buttons+=1
                if buttons>=6000:break
                continue
            if pc==MONO:
                count=regs[4];assert count<20
                args=struct.unpack('<'+'I'*count,r.read(regs[5],4*count)) if count else []
                raw=[string(p) for p in args];heading+=1
                events.append({'kind':'monologue0','number':heading,'args_hex':[b.hex() for b in raw],
                    'args_CP932':[b.decode('cp932',errors='replace') for b in raw], 'queue':queue(),'context':context(),'input_polls':buttons})
                print('Heading',heading,'queue',queue(),flush=True);save()
            elif pc==OVERFLOW:
                overflows+=1;events.append({'kind':'page-overflow','number':overflows,'queue':queue(),'context':context(),'input_polls':buttons});save()
                if overflows<=2:
                    for address in (MONO,OVERFLOW,loadbg,PAD_RETURN):r.unbreak(address)
                    take('overflow-%02d'%overflows)
                    for address in (MONO,OVERFLOW,loadbg,PAD_RETURN):r.breakpoint(address)
                print('Overflow',overflows,'at',queue(),flush=True)
                if overflows>=30:break
            elif pc==loadbg:
                count=regs[4];args=struct.unpack('<'+'I'*count,r.read(regs[5],4*count))
                names=[string(p).decode('ascii',errors='replace') for p in args]
                stages+=1;events.append({'kind':'loadbg','names':names,'queue':queue(),'context':context(),'input_polls':buttons});save()
                print('Background',names,flush=True)
                if stages>=5 and heading>=2:break
            else:raise AssertionError(hex(pc))
    finally:
        for address in (MONO,OVERFLOW,loadbg,PAD_RETURN):r.unbreak(address)
        report['weekly_trace_summary']={'heading_calls':heading,'overflow_waits':overflows,'background_calls':stages,'input_polls':buttons};save()

if __name__=='__main__':runtime.main(on_confirm=trace)
