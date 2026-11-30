"""Cold boot new34; observe names, birthday and full questionnaire with native input."""
import argparse,json,os,struct
from pathlib import Path
from PIL import Image
from debug import Remote,PC,PAD_RETURN,TITLE_SELECT,NAME_INPUT,DECIDE_INPUT,PSYCSEL,DIALOGUE_GP,VM_CONTEXT_PTR
from boot_smoke import reach
from tim import rgb
import font_capture34
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--date-example',action='store_true');p.add_argument('--write',action='store_true');a=p.parse_args()
    print(json.dumps({'output':str(a.output),'actions':'Native Start/NewGame, three Latin defaults, birthday, confirmation and first questionnaire. Original controller input only.','version':'0.1.34'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    capture=font_capture34.configure()['capture']['capture'];report={'version':'0.1.34','stages':[]}
    def save():(a.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45)
        def take(name):
            if a.date_example and name in ('title','surname','given-name','nickname'):return
            raw=capture(r,[0,0,320,480]);(a.output/(name+'.rgb16')).write_bytes(raw)
            image=Image.new('RGB',(320,480));image.putdata([rgb(x[0]) for x in struct.iter_unpack('<H',raw)]);image.save(a.output/(name+'.png'))
            report['stages'].append({'stage':name,'method':'Native two-framebuffer StoreImage/DrawSync capture'});save()
        def polls(count,mask=0):
            r.breakpoint(PAD_RETURN)
            for tick in range(count):
                regs=r.run();assert regs[PC]==PAD_RETURN
                if tick%16<4:r.setreg(2,regs[2]|mask)
            r.unbreak(PAD_RETURN)
        reach(r,TITLE_SELECT,0x800);take('title')
        reach(r,NAME_INPUT,0x20)
        for name,value in [('surname','Russiyong'),('given-name','Qualenac'),('nickname','Nack')]:
            slot=r.regs()[6];polls(32)
            assert struct.unpack('<h',r.read(DIALOGUE_GP+0xCF0,2))[0]==3
            assert r.read(0x8008FDFC,len(value))==value.encode()
            take(name);polls(16,0x2000)
            assert struct.unpack('<h',r.read(DIALOGUE_GP+0xCF0,2))[0]==4
            reach(r,0x80021278,0x20,polls=300)
            ptr=struct.unpack('<I',r.read(slot,4))[0];assert r.read(ptr,len(value)+1)==value.encode()+b'\0'
            if name!='nickname':reach(r,NAME_INPUT,0)
        # birthinput is the next registered callback after the name fields.
        birth=0x80026458
        # Observe by VM-call names rather than assuming a birthday callback ABI.
        from build import function_refs
        from formats import script_chunks
        source=(ROOT/'work/source/scripts/BEGIN._SP').read_bytes();functions=function_refs(source,list(script_chunks(source)))
        r.breakpoint(0x8004E7C0);r.breakpoint(PAD_RETURN)
        for tick in range(3000):
            regs=r.run()
            if regs[PC]==PAD_RETURN:continue
            context=struct.unpack('<I',r.read(VM_CONTEXT_PTR,4))[0];data=r.read(context,0x80)
            pc=struct.unpack_from('<I',data,0x3c)[0];fn=functions.get(pc+22-4)
            if fn=='birthinput':
                report['birth_entry']={'pc':hex(pc),'callback':hex(regs[25])};save();break
        else:raise TimeoutError('Native birthinput not reached')
        r.unbreak(0x8004E7C0);r.unbreak(PAD_RETURN);polls(45)
        if a.date_example:
            for _ in range(11):polls(16,0x2000)
            def date_state():return list(struct.unpack('<7h',r.read(DIALOGUE_GP+0xB30,14)))
            report['date_before_confirm']=date_state();save()
            polls(16,0x20)
            report['date_after_confirm']=date_state();save()
            for _ in range(120):
                if struct.unpack('<h',r.read(DIALOGUE_GP+0xB30,2))[0]==5:break
                polls(16)
            else:
                report['date_timeout']=date_state();save();take('date-state-timeout')
                raise TimeoutError('Original day-input state5 did not activate: '+str(date_state()))
            polls(16,0x4000);polls(16,0x20)
            for _ in range(120):
                if struct.unpack('<h',r.read(DIALOGUE_GP+0xB30,2))[0]==8:break
                polls(16)
            else:raise TimeoutError('Original birthday OK state8 did not activate')
            polls(16)
            take('birthday-12-8')
        else:take('birthday')
        reach(r,DECIDE_INPUT,0x20,polls=1800);polls(32);take('creation-confirmation')
        if a.date_example:
            month=struct.unpack('<h',r.read(DIALOGUE_GP+0xB9C,2))[0];day=struct.unpack('<h',r.read(DIALOGUE_GP+0xBA0,2))[0]
            assert (month,day)==(12,8),(month,day)
            report.update(month=month,day=day);save()
        reach(r,PSYCSEL,0x20,polls=7200);polls(32);take('questionnaire')
        ptr=struct.unpack('<I',r.read(DIALOGUE_GP+0xD88,4))[0]
        choices=[]
        for address in struct.unpack('<4I',r.read(ptr,16)):
            value=r.read(address,96).split(b'\0',1)[0];assert value.isascii();choices.append(value.decode())
        report['full_native_choices']=choices
        # Ordinary Down/Circle verifies native selection and one-based output.
        polls(16,0x4000);take('questionnaire-answer2')
        report['selected_index']=struct.unpack('<h',r.read(DIALOGUE_GP+0xD7C,2))[0]
        assert report['selected_index']==1
        reach(r,0x800244DC,0x20,polls=1200);regs=r.regs()
        assert regs[4]==2 and regs[31]==0x80023ADC
        result=struct.unpack('<I',r.read(0x8006ADA4,4))[0]
        reach(r,regs[31],0,polls=1200)
        assert struct.unpack('<I',r.read(result,4))[0]==2
        report['confirmed_answer']=2
        reach(r,PSYCSEL,0x20,polls=7200);polls(32);take('next-questionnaire')
        report['status']='PASS native font/name/birthday/complete questions, answer2 highlight and native output2; visual inspection is separate.';save()

if __name__=='__main__':main()
