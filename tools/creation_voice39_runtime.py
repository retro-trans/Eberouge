"""Original New Game controls, five voice calls and five captioned entry screens."""
import argparse,hashlib,json,os,struct
from pathlib import Path
from PIL import Image
from debug import Remote,PC,PAD_RETURN,TITLE_SELECT,NAME_INPUT,DECIDE_INPUT,DIALOGUE_GP
from boot_smoke import reach
from letter_smoke import cstring
from tim import rgb
import readability_capture38 as cap
ROOT=Path(__file__).resolve().parents[1];GP=DIALOGUE_GP
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args();cap.ENGINE=ROOT/'work/source/readability38-menus-v8/engine.exe';scope=cap.configure();exe=scope['executable'];base=0x8000f800;symbol=base+exe.index(b'playvoice\0');callbacks=[struct.unpack_from('<I',exe,i+4)[0] for i in range(2048,len(exe)-8,4) if struct.unpack_from('<I',exe,i)[0]==symbol];assert len(callbacks)==1;playvoice=callbacks[0]
 birth_symbol=base+exe.index(b'birthinput\0');birth_callbacks=[struct.unpack_from('<I',exe,i+4)[0] for i in range(2048,len(exe)-8,4) if struct.unpack_from('<I',exe,i)[0]==birth_symbol];assert birth_callbacks==[0x800263c8];birthinput=birth_callbacks[0]
 print(json.dumps({'output':str(a.output),'version':'0.1.39','voice_callback':hex(playvoice),'birthinput_callback':hex(birthinput),'actions':'Original New Game, confirm three Latin defaults, choose12/8 birthday, observe confirmation. No DEBUG/PC/shared-variable edits or saves.','scope':'FWF5 engine unchanged; normal input only, five original voice arguments observed.'},indent=2),flush=True)
 if not a.write:return
 assert not a.output.exists();a.output.mkdir(parents=True);report={'version':'0.1.39','stages':[],'voice_calls':[]};capture=scope['capture']['capture']
 def save():(a.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
 class VoiceRemote(Remote):
  def run(self):
   while True:
    regs=super().run()
    if regs[PC]!=playvoice:return regs
    assert regs[4]==2;pointer,parameter=struct.unpack('<II',self.read(regs[5],8));name=cstring(self,pointer).decode('ascii');report['voice_calls'].append({'voice':name,'native_callback':hex(playvoice),'argc':2,'original_second_argument':parameter});save()
 with VoiceRemote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
  r.socket.settimeout(45);r.breakpoint(playvoice)
  def polls(count,mask=0):
   r.breakpoint(PAD_RETURN)
   for tick in range(count):
    regs=r.run();assert regs[PC]==PAD_RETURN
    if tick%16<4:r.setreg(2,regs[2]|mask)
   r.unbreak(PAD_RETURN)
  def take(name):
   raw=capture(r,[0,0,320,480]);im=Image.new('RGB',(320,480));im.putdata([rgb(x[0]) for x in struct.iter_unpack('<H',raw)]);im.save(a.output/(name+'.png'));report['stages'].append({'name':name,'rectangles':[[0,0,320,480]],'raw_sha256':hashlib.sha256(raw).hexdigest()});save();print('Captured',name,flush=True)
  reach(r,TITLE_SELECT,0x800);take('title');reach(r,NAME_INPUT,0x20)
  for name,value in [('surname','Russiyong'),('given-name','Qualenac'),('nickname','Nack')]:
   slot=r.regs()[6];polls(32);assert struct.unpack('<h',r.read(GP+0xcf0,2))[0]==3 and r.read(0x8008fdfc,len(value))==value.encode();take(name);polls(16,0x2000);assert struct.unpack('<h',r.read(GP+0xcf0,2))[0]==4;reach(r,0x80021278,0x20,polls=300);ptr=struct.unpack('<I',r.read(slot,4))[0];assert r.read(ptr,len(value)+1)==value.encode()+b'\0'
   if name!='nickname':reach(r,NAME_INPUT,0)
  reach(r,birthinput,0,polls=1800);polls(45)
  for _ in range(11):polls(16,0x2000)
  polls(16,0x20)
  for _ in range(120):
   if struct.unpack('<h',r.read(GP+0xb30,2))[0]==5:break
   polls(16)
  else:raise TimeoutError('Original day selector not reached')
  polls(16,0x4000);polls(16,0x20)
  for _ in range(120):
   if struct.unpack('<h',r.read(GP+0xb30,2))[0]==8:break
   polls(16)
  else:raise TimeoutError('Original birthday OK not reached')
  polls(16);take('birthday');reach(r,DECIDE_INPUT,0x20,polls=1800);polls(32)
  month=struct.unpack('<h',r.read(GP+0xb9c,2))[0];day=struct.unpack('<h',r.read(GP+0xba0,2))[0];assert (month,day)==(12,8);report['birthday']=[month,day];take('confirmation')
  observed=[v['voice'] for v in report['voice_calls'] if v['voice'] in {'v11711','v11712','v11713','v11710','v11714'}];assert observed==['v11711','v11712','v11713','v11710','v11714'],observed
  report['status']='PASS original five voice calls, Latin-name confirmations, birthday12/8 and captioned confirmation screen. Pixel review separate; no save or audio-audition claim.';save();r.unbreak(playvoice)
if __name__=='__main__':main()
