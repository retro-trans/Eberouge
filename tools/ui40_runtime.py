"""Native40 birthday, exact-source story pages, or isolated empty SAVE preview."""
import argparse, hashlib, json, os, struct, sys, types
from pathlib import Path
from PIL import Image
import readability_capture38 as cap
import readability_runtime38 as runtime
import story_smoke
from build import load_english
from debug import Remote, PAD_RETURN, PC, VM_CALL_ENTRY
from extract_text import literals
from letter_smoke import context
from tim import rgb
ROOT=Path(__file__).resolve().parents[1]
IMAGE=ROOT/'work/source/ui40-candidate-v1/Eberouge (En) v0.1.40 (Disc 1).bin'

def configure():
    cap.ENGINE=ROOT/'work/source/readability38-menus-v8/engine.exe'
    runtime.IMAGE=IMAGE;runtime.configure();story_smoke.VERSION='0.1.40'
    # Existing fixture allocator must use FWF5's guarded debug tail, never its font.
    import story_fixture
    scope=cap.configure()['capture']
    for name in ['SCRATCH','SCRATCH_SIZE','STUB','STACK_TOP']:setattr(story_fixture,name,scope[name])

def slots():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    configure();en=load_english(ROOT/'work/translation/en');specification=story_smoke.specification
    names=[l.text for l in literals((ROOT/'work/source/scripts/DEB2._SP').read_bytes())]
    spec={'START':specification('START',en,'l_demo2'),'DEBUG':specification('DEBUG',en,'deb1'),'table':{'count':len(names),'index':names.index('SAVE')}}
    target=specification('SAVE',en);report={'version':'0.1.40','program':'SAVE','method':'Original DEBUG selector/card setup on a brand-new isolated card; stop at saveloadselect before confirming a slot.','calls':[]}
    print(json.dumps({'output':str(a.output),**report},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    def save():(a.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45);report['entry']=story_smoke.enter(r,spec,'SAVE');save()
        r.breakpoint(VM_CALL_ENTRY);r.breakpoint(PAD_RETURN);pads=0
        for _ in range(15000):
            regs=r.run()
            if regs[PC]==PAD_RETURN:
                if pads%16<4:r.setreg(2,regs[2]|0x20)
                pads+=1;continue
            assert regs[PC]==VM_CALL_ENTRY
            try:state=context(r,target)
            except ValueError:continue
            report['calls'].append({'function':state['function'],'source_pc':hex(state['pc'])});save()
            if state['function']!='saveloadselect':continue
            r.unbreak(VM_CALL_ENTRY)
            for _ in range(40):assert r.run()[PC]==PAD_RETURN
            r.unbreak(PAD_RETURN);assert context(r,target)['function']=='saveloadselect'
            pixels=cap.configure()['capture']['capture'](r,[0,0,320,480]);im=Image.new('RGB',(320,480));im.putdata([rgb(v[0]) for v in struct.iter_unpack('<H',pixels)]);im.save(a.output/'save-slots.png')
            assert context(r,target)['function']=='saveloadselect';report['raw_sha256']=hashlib.sha256(pixels).hexdigest();report['status']='PASS empty native SAVE display; no slot confirmed or card save/reload claim.';save();break
        else:raise TimeoutError('Native saveloadselect not reached')

def main():
    mode=sys.argv.pop(1)
    if mode=='birthday':
        # Identical original-input harness, with the new version label only.
        import creation_voice39_runtime as old
        code=old.main.__code__.replace(co_consts=tuple('0.1.40' if x=='0.1.39' else x for x in old.main.__code__.co_consts))
        types.FunctionType(code,vars(old))()
    elif mode=='story':configure();story_smoke.main()
    elif mode=='slots':slots()
    else:raise ValueError(mode)
if __name__=='__main__':main()
