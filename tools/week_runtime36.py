"""Verify lesson progression after first heading with no injected confirm input."""
import struct,sys
from pathlib import Path
import plan_runtime35 as runtime
import queue_capture36
from debug import PC,PAD_RETURN,DIALOGUE_GP
from build_ui33 import get

def trace(r,polls,take,report,save):
    exe=queue_capture36.configure()['executable'];base=0x8000F800;ptr=base+exe.find(b'loadbg\0')
    sites=[struct.unpack_from('<I',exe,at+4)[0] for at in range(2048,len(exe)-8,4) if struct.unpack_from('<I',exe,at)[0]==ptr];assert len(sites)==1
    MONO=0x800250AC;WAIT=0x8001DBD8;BG=sites[0];points=(MONO,WAIT,BG,PAD_RETURN)
    events=[];report['weekly_trace']=events;buttons=0;headings=0;waits=0;backgrounds=0;first_heading_at=None;captured=set()
    def queue():
        pending=struct.unpack('<H',r.read(DIALOGUE_GP+0xC40,2))[0];assert pending<=1024,pending
        return {'pending':pending,'reader':struct.unpack('<H',r.read(DIALOGUE_GP+0xC48,2))[0],
            'writer':struct.unpack('<H',r.read(DIALOGUE_GP+0xC44,2))[0],'row':struct.unpack('<h',r.read(DIALOGUE_GP+0xC20,2))[0]}
    def string(p):return r.read(p,160).split(b'\0',1)[0]
    for p in points:r.breakpoint(p)
    try:
        for tick in range(20000):
            regs=r.run();pc=regs[PC]
            if pc==PAD_RETURN:
                if headings==0 and buttons%16<4:r.setreg(2,regs[2]|0x20)
                buttons+=1
                if buttons>=7200:raise AssertionError('Automatic lessons did not reach next day')
                continue
            if pc==MONO:
                args=struct.unpack('<'+'I'*regs[4],r.read(regs[5],regs[4]*4));text=[string(p).decode('cp932') for p in args];headings+=1
                if first_heading_at is None:first_heading_at=buttons
                events.append({'kind':'heading','number':headings,'text':text,'queue':queue(),'input_polls':buttons});save();print('Automatic heading',headings,text,flush=True)
            elif pc==WAIT:
                waits+=1;raise AssertionError(('Unexpected lesson page wait',queue()))
            elif pc==BG:
                args=struct.unpack('<'+'I'*regs[4],r.read(regs[5],regs[4]*4));names=[string(p).decode('ascii') if 0x80000000<=p<0x80200000 else str(p) for p in args]
                backgrounds+=1;events.append({'kind':'background','names':names,'queue':queue(),'input_polls':buttons});save();print('Automatic background',names,flush=True)
                if headings in (1,2) and headings not in captured:
                    for p in points:r.unbreak(p)
                    take('lesson-%d-heading'%headings);captured.add(headings)
                    for p in points:r.breakpoint(p)
                if headings>=2 and backgrounds>=5 and captured=={1,2}:break
        else:raise AssertionError('Trace instruction bound reached')
    finally:
        for p in points:r.unbreak(p)
    assert headings>=2 and waits==0
    report['automatic_lesson_proof']={'heading_count':headings,'background_count':backgrounds,'page_waits':waits,
        'first_heading_input_poll':first_heading_at,'last_input_poll':buttons,'injected_confirm_after_first_heading':0,
        'scope':'Original native lesson flow with source-bound weekly preview, no input after first heading; actual source/day/stat effects are not modified by the patch.'};save()

if __name__=='__main__':
    if '--script-image' not in sys.argv:
        root=Path(__file__).resolve().parents[1];image=root/'work/output/Eberouge (En) v0.1.36 (Disc 1).bin'
        if not image.exists():image=root/'work/source/queue36-candidate-v1/Eberouge (En) v0.1.36 (Disc 1).bin'
        sys.argv.extend(['--script-image',str(image)])
    runtime.plan_capture35=queue_capture36
    runtime.main(on_confirm=trace,build_version='0.1.36',capture_filter={'confirmation','lesson-1-heading','lesson-2-heading'})
