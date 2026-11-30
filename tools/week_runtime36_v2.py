"""Observe queue drain and subsequent source message without capture gaps."""
import struct,sys
from pathlib import Path
import plan_runtime35 as runtime,queue_capture36
from debug import PC,PAD_RETURN,DIALOGUE_GP

def trace(r,polls,take,report,save):
    exe=queue_capture36.configure()['executable'];base=0x8000F800;ptr=base+exe.find(b'loadbg\0')
    refs=[struct.unpack_from('<I',exe,i+4)[0] for i in range(2048,len(exe)-8,4) if struct.unpack_from('<I',exe,i)[0]==ptr];assert len(refs)==1
    MONO=0x800250AC;WAIT=0x8001DBD8;BG=refs[0];points=(MONO,WAIT,BG,PAD_RETURN)
    events=[];report['weekly_trace']=events;buttons=0;headings=0;waits=0;drained=False;expected=None
    def queue():
        pending=struct.unpack('<H',r.read(DIALOGUE_GP+0xC40,2))[0];assert pending<=1024,pending
        return {'pending':pending,'reader':struct.unpack('<H',r.read(DIALOGUE_GP+0xC48,2))[0],'writer':struct.unpack('<H',r.read(DIALOGUE_GP+0xC44,2))[0]}
    def string(p):return r.read(p,160).split(b'\0',1)[0]
    for p in points:r.breakpoint(p)
    try:
        for tick in range(15000):
            regs=r.run();pc=regs[PC]
            if pc==PAD_RETURN:
                if headings==0 and buttons%16<4:r.setreg(2,regs[2]|0x20)
                buttons+=1
                if headings==1 and not drained:
                    q=queue()
                    if q['pending']==0 and q['reader']==q['writer']==expected:
                        drained=True;events.append({'kind':'exact-heading-drain','queue':q,'input_poll':buttons});save();print('Heading drained exactly:',q,flush=True)
                if buttons>=6000:raise AssertionError('Next message did not arrive')
                continue
            if pc==WAIT:waits+=1;raise AssertionError(('Unexpected page wait before progression',queue()))
            if pc==MONO:
                args=struct.unpack('<'+'I'*regs[4],r.read(regs[5],regs[4]*4));raw=[string(p) for p in args];headings+=1
                events.append({'kind':'heading','number':headings,'text':[p.decode('cp932') for p in raw],'queue':queue(),'input_poll':buttons});save()
                print('Source message',headings,[p.decode('cp932') for p in raw],flush=True)
                if headings==1:expected=(2+sum(len(p)+1 for p in raw))%1024
                else:break
            elif pc==BG:
                args=struct.unpack('<'+'I'*regs[4],r.read(regs[5],regs[4]*4));names=[string(p).decode('ascii') if 0x80000000<=p<0x80200000 else str(p) for p in args]
                events.append({'kind':'background','names':names,'queue':queue(),'input_poll':buttons});save()
            else:raise AssertionError(hex(pc))
        else:raise AssertionError('Trace bound reached')
    finally:
        for p in points:r.unbreak(p)
    assert headings==2 and drained and waits==0
    report['automatic_lesson_proof']={'message_count':headings,'exact_heading_bytes':expected,'page_waits_before_next_message':waits,
        'injected_confirm_after_first_heading':0,'scope':'No captures between lesson header, its exact queue drain and subsequent original source message. Capturing afterwards can advance the debug scene.'};save()
    take('automatic-progression')

if __name__=='__main__':
    if '--script-image' not in sys.argv:
        root=Path(__file__).resolve().parents[1];image=root/'work/output/Eberouge (En) v0.1.36 (Disc 1).bin'
        if not image.exists():image=root/'work/source/queue36-candidate-v1/Eberouge (En) v0.1.36 (Disc 1).bin'
        sys.argv.extend(['--script-image',str(image)])
    runtime.plan_capture35=queue_capture36
    runtime.main(on_confirm=trace,build_version='0.1.36',capture_filter={'automatic-progression'})
