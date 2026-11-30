"""Original DEBUG/Main plus native hover/plan inputs; no script or save edits."""
import argparse,json,os,struct
from pathlib import Path
from PIL import Image
import letter_smoke,story_smoke,plan_capture35
from build_ui33 import get
from build import named_refs
from formats import members,unpack,script_chunks
from extract_text import literals
from debug import Remote,PAD_RETURN,PC,DIALOGUE_GP,VM_PREFETCH
from boot_smoke import reach
from tim import rgb
ROOT=Path(__file__).resolve().parents[1]

def main(on_confirm=None,build_version='0.1.38',capture_filter=None,on_initial=None,on_entry=None):
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--script-image',type=Path);p.add_argument('--write',action='store_true');a=p.parse_args()
    names=[l.text for l in literals((ROOT/'work/source/scripts/DEB2._SP').read_bytes())]
    spec=letter_smoke.specs();spec['table']={'count':len(names),'index':names.index('MAIN')}
    scope=plan_capture35.configure();story_smoke.preflight=scope['capture']['preflight'];capture=scope['capture']['capture']
    image=a.script_image or ROOT/'work/output/Eberouge (En) v0.1.35 (Disc 1).bin'
    if not a.script_image and not image.exists():image=ROOT/'work/source/plan35-candidate-v1/Eberouge (En) v0.1.35 (Disc 1).bin'
    arc=get(image,'SCRIPT.ARC')
    member=next(m for m in members(arc) if m.name=='MAIN._SP');main=unpack(arc[member.offset:member.offset+member.size])
    code_size=list(script_chunks(main))[0][2]-6
    branch=bytes.fromhex('12004d0a0000');branch_at=main.find(branch);assert 0xA50<=branch_at<0xA60
    marker=next(l for l in literals(main) if l.text=='comrun')
    did_refs=[off for off,name in named_refs(main,list(script_chunks(main)),b'NVAR').items() if name=='did']
    print(json.dumps({'output':str(a.output),'version':build_version,'debug_MAIN_index':spec['table']['index'],
        'scope':'Original DEBUG/DEB2 MAIN entry, guarded original loop target0xA4D before operands; controller hover, weekly plan and confirmation. Ephemeral DEBUG setup; no ordinary-route/save claim.'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True);report={'version':build_version,'captures':[],'actions':[]}
    def save():(a.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45)
        def short(offset):return struct.unpack('<h',r.read(DIALOGUE_GP+offset,2))[0]
        def polls(count,mask=0):
            r.breakpoint(PAD_RETURN)
            for tick in range(count):
                regs=r.run();assert regs[PC]==PAD_RETURN
                if tick%16<4:r.setreg(2,regs[2]|mask)
            r.unbreak(PAD_RETURN)
        def take(name,rect=(0,0,320,480)):
            if capture_filter is not None and name not in capture_filter:return
            pixels=capture(r,list(rect));im=Image.new('RGB',(rect[2],rect[3]));im.putdata([rgb(c[0]) for c in struct.iter_unpack('<H',pixels)])
            im.save(a.output/(name+'.png'));report['captures'].append({'name':name,'rectangle':rect,'action_cursor':short(0xC10),'plan_state':short(0xD64),'plan_cursor':short(0xD68)});save();print('Captured',name,flush=True)
        fixture_record=None;fixture_before=None
        try:
            report['entry']=story_smoke.enter(r,spec,'MAIN');save()
            r.breakpoint(VM_PREFETCH)
            for _ in range(1000):
                regs=r.run();assert regs[PC]==VM_PREFETCH
                ctx=regs[4];data=r.read(ctx,0x80);size=struct.unpack_from('<I',data,0x20)[0]
                if size!=code_size:continue
                code=struct.unpack_from('<I',data,0x28)[0];pc=struct.unpack_from('<I',data,0x3C)[0];stack=struct.unpack_from('<I',data,0x7C)[0]
                stack_size=struct.unpack_from('<I',data,0x24)[0]
                assert pc==0 and stack==size+stack_size and r.read(code+marker.text_offset-22,7).lower()==b'comrun\0'
                assert r.read(code+branch_at-22,6)==branch
                indices={struct.unpack('<H',r.read(code+off-22,2))[0] for off in did_refs}
                assert len(indices)==1;index=indices.pop();count=struct.unpack('<H',r.read(0x8017B88C,2))[0]
                assert index<count<=1024
                fixture_record=0x8017B890+index*8;fixture_before=r.read(fixture_record,8)
                previous=struct.unpack('<II',fixture_before);assert previous[0] in (0,1) and previous[1]==0
                r.write(fixture_record,struct.pack('<II',1,1))
                report['weekly_fixture']={'variable':'did','record':hex(fixture_record),'before':list(previous),'during':[1,1],
                    'basis':'Original MAIN did==0 daily / did!=0 weekly text and icon branches; source assignments also use1. Restored before exit.'}
                r.write(ctx+0x3C,struct.pack('<I',0xA4D))
                report['guarded_main_loop']={'source_pc':pc,'target_pc':'0xa4d','stack_offset':stack,'code_size':size,'source_branch':branch.hex()};save();break
            else:raise AssertionError('Initial MAIN context not reached')
            r.unbreak(VM_PREFETCH)
            if on_entry is not None and on_entry(r,polls,take,report,save):
                report.setdefault('status','PASS controlled native UI preview; no save edits.');save();return
            reach(r,0x80025EB4,0x20,polls=2400);polls(64);take('initial-menu')
            if on_initial is not None:on_initial(r,polls,take,report,save)
            for k in range(4):
                cursor=short(0xC10)
                if cursor==1:take('look')
                if cursor==3:take('schedule');break
                polls(16,0x4000)
            else:raise AssertionError('Schedule icon not reached')
            reach(r,0x80025F68,0x20,polls=2400);polls(64)
            for _ in range(120):
                if short(0xD64)==4:break
                polls(16)
            else:raise AssertionError(('Original action picker not active',short(0xD64)))
            take('martial-arts')
            for _ in range(5):
                if short(0xD68)==6:break
                before=short(0xD68);polls(16,0x4000);report['actions'].append({'input':'Down','before':before,'after':short(0xD68)});save()
            assert short(0xD68)==6,short(0xD68);take('martial-magic')
            # Original Circle assigns each offered action; wait for the next
            # picker or the original YES/NO dialog, never write plan variables.
            for _ in range(12):
                if short(0xD64)==8:break
                if short(0xD64)==4:polls(16,0x20)
                polls(64)
            else:raise AssertionError(('Native plan confirmation not reached',short(0xD64)))
            polls(32);take('confirmation')
            report['confirmation_text']=r.read(0x80010C8C,17).decode('ascii').rstrip('\0')
            assert report['confirmation_text']=='Is this correct?'
            if on_confirm is not None:on_confirm(r,polls,take,report,save)
            report['status']='PASS original hover/cursor/plan flow and native confirmation; final pixel review separate.';save()
        except Exception:
            if r.running:r.interrupt()
            report['failure_state']={'pc':hex(r.regs()[PC]),'icon':short(0xC10),'plan_state':short(0xD64),'plan_cursor':short(0xD68)};save()
            (a.output/'failure-RAM.bin').write_bytes(r.read(0x80000000,0x200000));raise
        finally:
            if fixture_record is not None:
                r.write(fixture_record,fixture_before);assert r.read(fixture_record,8)==fixture_before
                report['weekly_fixture_restored']=True;save()

if __name__=='__main__':main()
