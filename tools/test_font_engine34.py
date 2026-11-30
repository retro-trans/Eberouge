"""Execute new font/bitmap code and original glyph converters on R3000 CPU."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from PIL import Image,ImageDraw
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
import unicorn.mips_const as M
import font_engine34 as engine
import fusion_font as fusion
from vwf import BOOT,STORE,_asm,dialogue_pair
ROOT=Path(__file__).resolve().parents[1]
EXE,PLAN=engine.patched_exe(engine.name_layer.configure()['executable'])
GP=0x80069E68;RETURN=0x80012300;STACK=0x801FFF00
SREGS=[getattr(M,'UC_MIPS_REG_S'+str(n)) for n in range(8)]
ARGS=[M.UC_MIPS_REG_A0,M.UC_MIPS_REG_A1,M.UC_MIPS_REG_A2]

class CPU:
    def __init__(self,exe=EXE):
        self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);self.u.mem_map(0,0x200000)
        self.put(0x80010000,exe[2048:]);self.u.reg_write(M.UC_MIPS_REG_GP,GP)
        self.uploads=[];self.clears=[];self.syncs=0;self.bios=[];self.fallback=False
        self.stubs={0x80033EF4:self.upload,0x80033DC4:self.clear,0x80033C30:self.sync,0x80032E28:self.bios_font}
        for p in self.stubs:self.put(p,_asm('jr $ra\nnop',p))
        self.put(0x801C0000,bytes([0x55,0xaa])*20000)
        self.u.hook_add(UC_HOOK_CODE,self.hook)
        self.run(BOOT,end=0x8003EAD8)
        assert self.read(STORE,engine.PAYLOAD)==EXE[-engine.PAYLOAD:] if exe==EXE else True
    def put(self,p,b):self.u.mem_write(p&0x1fffff,bytes(b))
    def read(self,p,n):return bytes(self.u.mem_read(p&0x1fffff,n))
    def upload(self):
        rect=struct.unpack('<4h',self.read(self.u.reg_read(ARGS[0]),8));pixels=self.read(self.u.reg_read(ARGS[1]),rect[2]*rect[3]*2)
        self.uploads.append((rect,pixels));return 0
    def sync(self):self.syncs+=1;return 0
    def clear(self):
        self.clears.append(struct.unpack('<4h',self.read(self.u.reg_read(ARGS[0]),8)))
        assert self.u.reg_read(ARGS[1])==self.u.reg_read(ARGS[2])==self.u.reg_read(M.UC_MIPS_REG_A3)==0
        return 0
    def bios_font(self):self.bios.append(self.u.reg_read(ARGS[0]));return 0x801C0000
    def hook(self,u,address,size,user):
        if address==0x8001C2B0:self.fallback=True
        if address in self.stubs:u.reg_write(M.UC_MIPS_REG_V0,self.stubs[address]())
    def run(self,pc,*args,end=RETURN):
        for r,v in zip(ARGS,args):self.u.reg_write(r,v)
        self.u.reg_write(M.UC_MIPS_REG_SP,STACK);self.u.reg_write(M.UC_MIPS_REG_RA,RETURN)
        saved=[self.u.reg_read(r) for r in SREGS]
        self.u.emu_start(pc,end,count=2000000)
        assert self.u.reg_read(M.UC_MIPS_REG_PC)==end,hex(self.u.reg_read(M.UC_MIPS_REG_PC))
        assert self.u.reg_read(M.UC_MIPS_REG_SP)==STACK
        assert [self.u.reg_read(r) for r in SREGS]==saved
    def question(self,text):
        self.put(0x80110000,text+b'\0');self.uploads=[];self.syncs=0;self.fallback=False
        self.put(STACK-0x870,b'\xa5'*16);self.put(STACK,b'\x5a'*16)
        self.run(engine.QDRAW,320,96,0x80110000)
        assert self.read(STACK-0x870,16)==b'\xa5'*16 and self.read(STACK,16)==b'\x5a'*16
        return self.uploads

def expected_question(text):
    pixels=bytearray(2048);x=0
    def paint(xx,yy,value):
        off=yy*128+xx//2;pixels[off]|=value<<(4*(xx%2))
    for char in text:
        glyph=fusion.glyph(char,10)
        for y in range(10):
            for col in range(8):
                if glyph.getpixel((col,y)):
                    paint(x+col,y+3,15);paint(x+col+1,y+4,6)
        x+=fusion.advance(char,10)
    return bytes(pixels)

def expected_native_glyph(char,size,columns):
    bitmap=fusion.glyph(char,size);pixels=bytearray(columns*16//2)
    def paint(x,y,value):
        if x<columns and y<16:pixels[y*(columns//2)+x//2]|=value<<(4*(x%2))
    for y in range(size):
        for x in range(16):
            if bitmap.getpixel((x,y)):
                paint(x,y,15);paint(x+1,y,6);paint(x,y+1,6);paint(x+1,y+1,6)
    return bytes(pixels)

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    cpu=CPU();census=json.loads((ROOT/'work/source/name-editor/questionnaire-layout-census.json').read_text())
    rows=[(r['id'],r['text']) for r in census['records']]
    rows += [('SAVE:00948','Which slot do you want to save to?'),('LOAD:0056A','Which slot do you want to load?'),('DEBUG:031A4','Which save would you like to load?')]
    q=[]
    for key,text in rows:
        result=cpu.question(text.encode('ascii'))
        assert not cpu.fallback and cpu.syncs==1 and len(result)==1,key
        assert result[0][0]==(320,96,64,16) and result[0][1]==expected_question(text),key
        q.append({'id':key,'characters':len(text),'pixels':fusion.width(text)})
    assert len(q)==176
    dates=[]
    for kind,values,y in [('month',range(13),144),('day',range(32),160)]:
        for value in values:
            text=(f'{value:2d}' if value else '  ').encode('ascii');cpu.put(0x80110000,text+b'\0')
            cpu.uploads=[];cpu.clears=[];cpu.syncs=0;cpu.run(engine.DATE,576,y,0x80110000)
            assert cpu.clears==[(576,y,8,16)] and cpu.syncs==1
            assert [r for r,p in cpu.uploads]==[(578,y,2,16),(580,y,2,16)]
            assert all(576<=r[0]<r[0]+r[2]<=584 and r[1]==y and r[3]==16 for r,p in cpu.uploads)
            dates.append({'kind':kind,'value':value,'clear':cpu.clears[0],'uploads':[r for r,p in cpu.uploads]})
    assert len(dates)==45
    glyphs=[]
    for code in range(32,127):
        key=int.from_bytes(dialogue_pair(chr(code)),'big')
        for entry,words in [(0x8001BE8C,4),(0x8001C0F8,2)]:
            cpu.uploads=[];cpu.bios=[];cpu.run(entry,640,0,key)
            assert len(cpu.uploads)==1 and cpu.uploads[0][0]==(640,0,words,16)
            assert not cpu.bios
            assert cpu.uploads[0][1]==expected_native_glyph(chr(code),12 if words==4 else 10,words*4),(code,hex(entry))
            if code==32:assert not any(cpu.uploads[0][1])
            elif code not in (32,):assert any(cpu.uploads[0][1])
            glyphs.append({'ascii':code,'entry':hex(entry),'pixels_sha256':hashlib.sha256(cpu.uploads[0][1]).hexdigest()})
    old=CPU(engine.name_layer.configure()['executable']);fallbacks=[]
    for key in (0x82A0,0x889F,0x93FA):
        cpu.uploads=[];old.uploads=[];cpu.bios=[];old.bios=[]
        cpu.run(0x8001BE8C,640,0,key);old.run(0x8001BE8C,640,0,key)
        assert cpu.uploads==old.uploads and cpu.bios==old.bios
        fallbacks.append(hex(key))
    for text in [b'A'*64,b'one\ntwo',b'control\x01',b'\x7f',bytes.fromhex('82a0')]:
        cpu.put(0x80110000,text+b'\0');cpu.uploads=[]
        cpu.run(engine.QDRAW,320,96,0x80110000,end=0x8001C2B0)
        assert [cpu.u.reg_read(r) for r in ARGS]==[320,96,0x80110000] and not cpu.uploads
    report={'status':'PASS actual new code and original converters; GPU/BIOS leaves modeled',
            'engine_sha256':PLAN['executable_sha256'],'question_fields':q,'date_fields':dates,'glyph_cases':glyphs,'original_nonLatin_fallbacks':fallbacks,
            'question_stack_bytes':0x850,'question_DMASync_per_call':1,'unknown_or_overflow_text_falls_back':True,
            'font_sources':json.loads((fusion.FOLDER/'upstream.json').read_text()),'limits':'Native UI readability, live scheduler, real GPU DMA, timing, full routes and physical hardware are separate gates.'}
    print(json.dumps({'status':report['status'],'complete_question_fields':len(q),'max_question_width':max(r['pixels'] for r in q),
        'original_glyph_converter_cases':len(glyphs),'date_field_cases':len(dates),'original_nonLatin_fallbacks':fallbacks,'engine_sha256':PLAN['executable_sha256']},indent=2),flush=True)
    if a.write:
        out=ROOT/'work/source/fusion-v0134/native-v2';out.mkdir(parents=True,exist_ok=True)
        (out/'native-font-cpu.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
