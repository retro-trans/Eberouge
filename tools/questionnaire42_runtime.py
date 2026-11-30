"""Normal creation flow: questionnaire voice subtitle, expiry and first question."""
import argparse, hashlib, json, os, struct, types
from pathlib import Path
from PIL import Image
from debug import Remote, PC, PAD_RETURN, PSYCSEL, TITLE_SELECT, NAME_INPUT, DECIDE_INPUT
from extract_text import literals
from build import load_english
from letter_smoke import cstring
from tim import rgb
import readability_capture38 as cap
import readability_runtime38 as runtime
import story_smoke
ROOT=Path(__file__).resolve().parents[1];GP=0x80069e68;PLAY=0x800270d8;SHOW=0x80024994;HIDE=0x80024a74
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args();cap.ENGINE=ROOT/'work/source/readability38-menus-v8/engine.exe';runtime.IMAGE=ROOT/'work/source/questionnaire42-candidate-v1/Eberouge (En) v0.1.42 (Disc 1).bin';runtime.configure();scope=cap.configure()['capture'];en=load_english(ROOT/'work/translation/en');names=[l.text for l in literals((ROOT/'work/source/scripts/DEB2._SP').read_bytes())];spec={'START':story_smoke.specification('START',en,'l_demo2'),'DEBUG':story_smoke.specification('DEBUG',en,'deb1'),'table':{'count':len(names),'index':names.index('CMAKE')}}
    print(json.dumps({'output':str(a.output),'version':'0.1.42','method':'Normal New Game, Latin default names and12/8 birthday, confirmation, CMAKE. No DEBUG/PC/question/score/RNG fixture or confirms during voices. Capture during voice and first question after deletion; stop before answering.'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True);report={'version':'0.1.42','events':[],'captures':[],'caption_active':False}
    def save():(a.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    def short(r,o):return struct.unpack('<h',r.read(GP+o,2))[0]
    def take(r,stage):
        scope['preflight'](r);ns=dict(scope)
        def frozen(rr):
            rr.breakpoint(PAD_RETURN);before=rr.read(scope['SCRATCH'],scope['SCRATCH_SIZE']);assert not any(before);return rr.regs(),before
        ns['preflight']=frozen;capture=types.FunctionType(scope['capture'].__code__,ns);rects=[[24,24,272,80],[24,264,272,80]] if stage=='during' else [[0,0,320,480]];data=b''.join(capture(r,rect) for rect in rects);im=Image.new('RGB',(rects[0][2],sum(x[3] for x in rects)));im.putdata([rgb(v[0]) for v in struct.iter_unpack('<H',data)]);im.save(a.output/(stage+'.png'));report['captures'].append({'stage':stage,'rectangles':rects,'sha256':hashlib.sha256(data).hexdigest(),'voice_playing':short(r,0xe7c),'voice_result':short(r,0xe84),'caption_active':report['caption_active']});save();print('Captured',stage,flush=True)
    class Observed(Remote):
        def run(self):
            while True:
                regs=super().run();pc=regs[PC]
                if pc in [SHOW,HIDE]:
                    count=4 if pc==SHOW else 2;assert regs[4]==count;args=list(struct.unpack('<'+'I'*count,self.read(regs[5],count*4)));name=cstring(self,args[0]).decode('ascii')
                    if name.lower()=='vc4201':
                        report['events'].append({'operation':'show' if pc==SHOW else 'hide','name':name,'args':args[1:],'voice_playing':short(self,0xe7c),'voice_result':short(self,0xe84)});report['caption_active']=pc==SHOW
                        if pc==HIDE:assert short(self,0xe7c)==short(self,0xe84)==0
                        save()
                    continue
                if pc!=PLAY:return regs
                assert regs[4]==2;pointer,param=struct.unpack('<II',self.read(regs[5],8));voice=cstring(self,pointer).decode('ascii')
                if voice!='v11715':continue
                assert param==1 and report['caption_active'];report['events'].append({'operation':'voice','voice':voice,'original_parameter':param});save();self.unbreak(PLAY);take(self,'during');self.breakpoint(PLAY);self.breakpoint(PAD_RETURN);return self.regs()
    with Observed(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45)
        for bp in [PLAY,SHOW,HIDE]:r.breakpoint(bp)
        from boot_smoke import reach
        def polls(count,mask=0):
            r.breakpoint(PAD_RETURN)
            for tick in range(count):
                regs=r.run();assert regs[PC]==PAD_RETURN
                if tick%16<4:r.setreg(2,regs[2]|mask)
            r.unbreak(PAD_RETURN)
        reach(r,TITLE_SELECT,0x800);polls(32,0x20);reach(r,NAME_INPUT,0,polls=2400)
        for value in ['Russiyong','Qualenac','Nack']:
            slot=r.regs()[6];polls(32);assert short(r,0xcf0)==3 and r.read(0x8008fdfc,len(value))==value.encode();polls(16,0x2000);assert short(r,0xcf0)==4;reach(r,0x80021278,0x20,polls=300);pointer=struct.unpack('<I',r.read(slot,4))[0];assert r.read(pointer,len(value)+1)==value.encode()+b'\0'
            if value!='Nack':reach(r,NAME_INPUT,0,polls=2400)
        reach(r,0x800263c8,0,polls=2400);polls(45)
        for _ in range(11):polls(16,0x2000)
        polls(16,0x20)
        for _ in range(120):
            if short(r,0xb30)==5:break
            polls(16)
        else:raise TimeoutError('Day selector not reached')
        polls(16,0x4000);polls(16,0x20)
        for _ in range(120):
            if short(r,0xb30)==8:break
            polls(16)
        else:raise TimeoutError('Birthday OK not reached')
        polls(16,0x20);reach(r,DECIDE_INPUT,0,polls=2400);polls(32);assert (short(r,0xb9c),short(r,0xba0))==(12,8)
        report['entry']={'method':'Normal New Game through original name/birthday/confirmation controls','names':['Russiyong','Qualenac','Nack'],'birthday':[12,8],'DEBUG_or_PC_or_shared_variable_fixture':False};save();polls(32,0x20)
        reach(r,PSYCSEL,0,polls=3000);r.breakpoint(PAD_RETURN)
        for _ in range(32):assert r.run()[PC]==PAD_RETURN
        r.unbreak(PAD_RETURN);assert not report['caption_active'];take(r,'after')
        pointer=struct.unpack('<I',r.read(GP+0xd88,4))[0];choices=[]
        for ptr in struct.unpack('<4I',r.read(pointer,16)):choices.append(cstring(r,ptr,256).decode('ascii'))
        report['first_question_choices']=choices;assert len(choices)==4 and all(choices)
        assert [e['operation'] for e in report['events']]==['show','voice','hide'];assert [(c['voice_playing'],c['voice_result']) for c in report['captures']]==[(1,0),(0,0)]
        report['status']='PASS native v11715 caption during voice, natural expiry before original first question. Four English choices present; stop before answering. Original scoring code unchanged.';save()
if __name__=='__main__':main()
