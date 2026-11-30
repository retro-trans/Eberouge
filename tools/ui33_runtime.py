"""Observe native title and name input; only original controller input/captures."""
import argparse,json,os,struct,sys
from pathlib import Path
from PIL import Image
from boot_smoke import reach
from debug import Remote,PC,PAD_RETURN,TITLE_SELECT,NAME_INPUT,DIALOGUE_GP
from tim import rgb
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'work/source/name-editor/name-entry-v0133'))
import name_layer

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    print('Native title/name captures:',a.output,flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    capture=name_layer.configure()['capture']['capture'];observations=[]
    with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45)
        reach(r,TITLE_SELECT,0x800)
        def take(name):
            raw=capture(r,[0,0,320,480]);(a.output/(name+'.rgb16')).write_bytes(raw)
            im=Image.new('RGB',(320,480));im.putdata([rgb(c[0]) for c in struct.iter_unpack('<H',raw)])
            im.save(a.output/(name+'.png'))
        take('title')
        reach(r,NAME_INPUT,0x20)
        for field,expected in [('surname','Russiyong'),('given-name','Qualenac'),('nickname','Nack')]:
            args=r.regs();slot=args[6]
            observations.append({'stage':field+'-callback','a0':args[4],'a2':hex(slot)})
            r.breakpoint(PAD_RETURN)
            for _ in range(45):assert r.run()[PC]==PAD_RETURN
            r.unbreak(PAD_RETURN)
            tab=struct.unpack('<h',r.read(DIALOGUE_GP+0xCF0,2))[0]
            table=struct.unpack('<I',r.read(DIALOGUE_GP+0xCEC,4))[0]
            cached=r.read(0x8008FDFC,13)
            assert tab==3 and table==0x80051598,(tab,hex(table))
            assert cached.startswith(expected.encode('ascii')),(field,cached.hex())
            observations.append({'stage':field+'-first-display','tab':tab,'table':hex(table),'cache_hex':cached.hex(),'no_user_tab_switch':True})
            take(field)
            # Ordinary Right selects Done from ABC; Circle confirms the native field.
            r.breakpoint(PAD_RETURN)
            for tick in range(16):
                regs=r.run();assert regs[PC]==PAD_RETURN
                if tick<4:r.setreg(2,regs[2]|0x2000)
            assert struct.unpack('<h',r.read(DIALOGUE_GP+0xCF0,2))[0]==4
            confirm=0x80021278;r.breakpoint(confirm)
            for tick in range(300):
                regs=r.run()
                if regs[PC]==confirm:break
                assert regs[PC]==PAD_RETURN
                if tick%16<4:r.setreg(2,regs[2]|0x20)
            else:raise TimeoutError('Native confirm not reached')
            r.unbreak(confirm);r.unbreak(PAD_RETURN)
            value=struct.unpack('<I',r.read(slot,4))[0]
            actual=r.read(value,len(expected)+1)
            assert actual==expected.encode('ascii')+b'\0',(field,actual.hex())
            observations.append({'stage':field+'-confirmed','native_confirm':hex(confirm),'string':expected,'output_slot':hex(slot),'value_pointer':hex(value)})
            print('Confirmed native',field,expected,flush=True)
            if field!='nickname':reach(r,NAME_INPUT,0)
    (a.output/'checks.json').write_text(json.dumps(observations,indent=2)+'\n')

if __name__=='__main__':main()
