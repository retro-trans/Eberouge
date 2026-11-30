"""Normal New Game: capture five captions during prompts and after native expiry."""
import argparse, hashlib, json, os, struct, types
from pathlib import Path
from PIL import Image
from debug import Remote, PC, PAD_RETURN, TITLE_SELECT, NAME_INPUT, DECIDE_INPUT, DIALOGUE_GP
from boot_smoke import reach
from letter_smoke import cstring
from tim import rgb
import readability_capture38 as cap
ROOT=Path(__file__).resolve().parents[1];GP=DIALOGUE_GP;PLAY=0x800270d8;SHOW=0x80024994;HIDE=0x80024a74
VOICES=['v11711','v11712','v11713','v11710','v11714']
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args();cap.ENGINE=ROOT/'work/source/readability38-menus-v8/engine.exe';scope=cap.configure()['capture']
    print(json.dumps({'output':str(a.output),'version':'0.1.41','scope':'Original New Game with no confirm pulses during voices. Original show/delete/voice arguments observed. Five during/after pairs, both framebuffers. No fixed subtitle timer or name/date fixtures.'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True);report={'version':'0.1.41','events':[],'captures':[],'active_captions':[]}
    def save():(a.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    def short(r,o):return struct.unpack('<h',r.read(GP+o,2))[0]
    def take(r,voice,stage):
        index=VOICES.index(voice);rects=[[0,8,320,36],[0,248,320,36]] if index<4 else [[80,136,160,36],[80,376,160,36]]
        # One ownership guard, then two captures at the same stopped game state.
        scope['preflight'](r);frozen=dict(scope)
        def stopped(rr):
            rr.breakpoint(PAD_RETURN);backup=rr.read(scope['SCRATCH'],scope['SCRATCH_SIZE']);assert not any(backup);return rr.regs(),backup
        frozen['preflight']=stopped;capture=types.FunctionType(scope['capture'].__code__,frozen);data=b''.join(capture(r,rect) for rect in rects)
        im=Image.new('RGB',(rects[0][2],rects[0][3]*2));im.putdata([rgb(v[0]) for v in struct.iter_unpack('<H',data)]);im.save(a.output/(voice+'-'+stage+'.png'))
        report['captures'].append({'voice':voice,'stage':stage,'rectangles':rects,'sha256':hashlib.sha256(data).hexdigest(),'voice_playing':short(r,0xe7c),'voice_result':short(r,0xe84),'active_captions':list(report['active_captions'])});save();print('Captured',voice,stage,flush=True)
    class Observed(Remote):
        def run(self):
            while True:
                regs=super().run();pc=regs[PC]
                if pc in (SHOW,HIDE):
                    argc=4 if pc==SHOW else 2;assert regs[4]==argc;args=list(struct.unpack('<'+'I'*argc,self.read(regs[5],argc*4)));name=cstring(self,args[0]).decode('ascii')
                    if name.lower().startswith('vc41'):
                        assert len(name)==7;event={'operation':'show' if pc==SHOW else 'hide','name':name.lower(),'args':args[1:],'voice_playing':short(self,0xe7c),'voice_result':short(self,0xe84)};report['events'].append(event)
                        if pc==SHOW:report['active_captions'].append(name.lower())
                        else:
                            assert short(self,0xe7c)==0 and short(self,0xe84)==0,'Caption removal preceded natural voice completion';report['active_captions'].remove(name.lower())
                        save()
                    continue
                if pc!=PLAY:return regs
                assert regs[4]==2;ptr,param=struct.unpack('<II',self.read(regs[5],8));voice=cstring(self,ptr).decode('ascii')
                if voice not in VOICES:continue
                assert param==1 and len(report['active_captions'])==2;report['events'].append({'operation':'voice','voice':voice,'original_argument':param});save();self.unbreak(PLAY)
                take(self,voice,'during');self.breakpoint(PLAY);self.breakpoint(PAD_RETURN);return self.regs()
    with Observed(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45)
        for bp in [PLAY,SHOW,HIDE]:r.breakpoint(bp)
        def polls(count,mask=0):
            r.breakpoint(PAD_RETURN)
            for tick in range(count):
                regs=r.run();assert regs[PC]==PAD_RETURN
                if tick%16<4:r.setreg(2,regs[2]|mask)
            r.unbreak(PAD_RETURN)
        reach(r,TITLE_SELECT,0x800);polls(32,0x20);reach(r,NAME_INPUT,0,polls=2400)
        for voice,value in zip(VOICES[:3],['Russiyong','Qualenac','Nack']):
            slot=r.regs()[6];polls(32);assert not report['active_captions'];assert short(r,0xcf0)==3 and r.read(0x8008fdfc,len(value))==value.encode();take(r,voice,'after');polls(48);assert not report['active_captions'];polls(16,0x2000);assert short(r,0xcf0)==4;reach(r,0x80021278,0x20,polls=300);ptr=struct.unpack('<I',r.read(slot,4))[0];assert r.read(ptr,len(value)+1)==value.encode()+b'\0'
            if voice!='v11713':reach(r,NAME_INPUT,0,polls=2400)
        reach(r,0x800263c8,0,polls=2400);polls(45);assert not report['active_captions'];take(r,'v11710','after')
        for _ in range(11):polls(16,0x2000)
        polls(16,0x20)
        for _ in range(120):
            if short(r,0xb30)==5:break
            polls(16)
        else:raise TimeoutError('Original day selector not reached')
        polls(16,0x4000);polls(16,0x20)
        for _ in range(120):
            if short(r,0xb30)==8:break
            polls(16)
        else:raise TimeoutError('Original date OK not reached')
        polls(16,0x20);reach(r,DECIDE_INPUT,0,polls=2400);polls(32);assert not report['active_captions'];take(r,'v11714','after');assert (short(r,0xb9c),short(r,0xba0))==(12,8)
        assert [e['voice'] for e in report['events'] if e['operation']=='voice']==VOICES
        assert sum(e['operation']=='show' for e in report['events'])==sum(e['operation']=='hide' for e in report['events'])==10
        assert len(report['captures'])==10;report['birthday']=[12,8];report['status']='PASS five original prompts: two native caption halves shown, original voice runs naturally, both deleted before original input; Latin names and12/8 date confirmed.';save()
if __name__=='__main__':main()
