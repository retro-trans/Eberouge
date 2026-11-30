"""Compare original voiced scrolling with the existing native page-wait path.

Read-only MIPS diagnostic. It changes one instruction in an in-memory copy only;
no image, translation or emulator is modified. GUI/input behavior needs live QA.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_GP,UC_MIPS_REG_S2,UC_MIPS_REG_PC

BASE=0x8000F800
VOICE_OVERFLOW=0x8001DBBC
ORIGINAL=bytes.fromhex('06006010')  # beq v1,zero,native_page_wait
PAGED=bytes.fromhex('06000010')     # beq zero,zero,native_page_wait
ENTRY=0x8001DB4C
DRAW=0x8001DC14
DONE=0x8001DD34
GP=0x80080000

def run(exe,column,row,voice,reader):
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x200000)
    address,size=struct.unpack_from('<II',exe,0x18)
    cpu.mem_write(address&0x1FFFFF,exe[2048:2048+size])
    def half(p,v):cpu.mem_write(p&0x1FFFFF,struct.pack('<H',v))
    def word(p,v):cpu.mem_write(p&0x1FFFFF,struct.pack('<I',v))
    def get(p):return struct.unpack('<H',cpu.mem_read(p&0x1FFFFF,2))[0]
    half(GP+0xC1C,column);half(GP+0xC20,row);half(GP+0xC3C,0x37)
    half(GP+0xC40,6);half(GP+0xC48,reader);half(GP+0xC4C,1)
    word(GP+0xC58,voice);half(0x8006AD70,3)
    cpu.reg_write(UC_MIPS_REG_GP,GP);cpu.reg_write(UC_MIPS_REG_S2,0x80118000)
    stops=[]
    def stop(emu,address,size,user):
        if address in (DRAW,DONE):stops.append(address);emu.emu_stop()
    cpu.hook_add(UC_HOOK_CODE,stop)
    cpu.emu_start(ENTRY,0x80012300,count=200)
    assert len(stops)==1 and cpu.reg_read(UC_MIPS_REG_PC)==stops[0]
    return dict(stop=hex(stops[0]),column=get(GP+0xC1C),row=get(GP+0xC20),reader=get(GP+0xC48),
      pending_bytes=get(GP+0xC40),state=get(GP+0xC4C),scroll=get(GP+0xC28),modal_depth=get(0x8006AD70),
      native_command=struct.unpack('<I',cpu.mem_read(0x118010,4))[0])

def verify(exe):
    """Execute the final executable's original overflow handler, not a model."""
    assert exe[VOICE_OVERFLOW-BASE:VOICE_OVERFLOW-BASE+4]==PAGED
    cases=[]
    for voice in [0,1,0x80117000]:
        for reader in [0,37,1023]:
            result=run(exe,16,2,voice,reader)
            assert result==dict(stop=hex(DONE),column=0,row=3,reader=(reader-1)%1024,
              pending_bytes=7,state=4,scroll=0,modal_depth=4,native_command=9),result
            cases.append(dict(column=16,row=2,voice=hex(voice),reader=reader,result=result))
    for column,row in [(15,2),(16,1)]:
        for voice in [0,0x80117000]:
            result=run(exe,column,row,voice,37)
            assert result['stop']==hex(DRAW) and result['state']==1 and result['modal_depth']==3
            assert result['reader']==37 and result['pending_bytes']==6
            assert result['row']==(row+1 if column==16 else row)
            cases.append(dict(column=column,row=row,voice=hex(voice),reader=37,result=result))
    return cases

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--exe',type=Path,default=Path('work/source/d1/SLPS_008.44'))
    p.add_argument('--output',type=Path);p.add_argument('--write',action='store_true');a=p.parse_args()
    original=a.exe.read_bytes()
    assert hashlib.sha256(original).hexdigest()=='db274371c852e3bf57d72cee770a8d9cd3824b73a0a8d534172fe105dda4cd5d'
    assert original[VOICE_OVERFLOW-BASE:VOICE_OVERFLOW-BASE+4]==ORIGINAL
    candidate=bytearray(original);candidate[VOICE_OVERFLOW-BASE:VOICE_OVERFLOW-BASE+4]=PAGED
    cases=verify(bytes(candidate));baseline=[]
    for voice in [0,0x80117000]:
        result=run(original,16,2,voice,37)
        if voice:
            assert result==dict(stop=hex(DONE),column=0,row=2,reader=36,pending_bytes=7,state=1,scroll=0x37,modal_depth=3,native_command=0)
        else:assert result['state']==4 and result['native_command']==9
        baseline.append(dict(voice=hex(voice),result=result))
    report=dict(status='Native CPU branch/queue tests passed; live page-wait/input/voice QA pending.',
      patch=dict(address=hex(VOICE_OVERFLOW),before=ORIGINAL.hex(),after=PAGED.hex(),bytes_changed=1),
      baseline=baseline,candidate_cases=cases,
      scope='Full third-row overflow with/without active voice handle and ring wrap; near-boundary cases preserve original drawing. Requeue and native modal-command behavior are executed from original code.',
      hardware='Same3x16 glyph grid, original queue, existing native page-wait command9 and unchanged ABI/allocations. No font payload, heap, VRAM or EXE size increase.',
      limits='The page-wait process itself, physical-console behavior, voice timing and actual readable screenshots are not established by this isolated test.')
    print(json.dumps({k:v for k,v in report.items() if k!='candidate_cases'},indent=2))
    print('Candidate cases:',len(cases))
    if a.write:
        if not a.output:p.error('--write requires --output')
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
