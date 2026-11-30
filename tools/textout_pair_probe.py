"""Execute packed TextOut uploads with original MIPS narrow/wide font routines.

BIOS glyph lookup and GPU DMA are observed stubs; bitmap conversion, native
cache buffers, ASCII map, ABI and metadata writes execute as real game code.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from textout_pairs import renderer, METADATA
from vwf import STORE, _asm

ROOT=Path(__file__).resolve().parents[1]


def proof():
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn.mips_const import (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_V0,
        UC_MIPS_REG_GP,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_PC,
        UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3,
        UC_MIPS_REG_S4,UC_MIPS_REG_S5,UC_MIPS_REG_S6,UC_MIPS_REG_S7)
    original=(ROOT/'work/source/d1/SLPS_008.44').read_bytes()
    assert hashlib.sha256(original).hexdigest()=='db274371c852e3bf57d72cee770a8d9cd3824b73a0a8d534172fe105dda4cd5d'
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);cpu.mem_map(0,0x200000)
    address,length=struct.unpack_from('<II',original,0x18)
    def write(a,data):cpu.mem_write(a&0x1fffff,data)
    def read(a,n):return bytes(cpu.mem_read(a&0x1fffff,n))
    write(address,original[2048:2048+length])
    # MIPS code hooks that write PC can still execute the intercepted delay-
    # sensitive instruction. Use real return stubs at the two observed APIs.
    write(0x80031870,_asm('''
        nop
        ori $v0, $zero, 0x8140
        beq $a0, $v0, blank_font
        lui $v0, 0x8010
        jr $ra
        nop
    blank_font:
        jr $ra
        addiu $v0, $v0, 0x100
    ''',0x80031870))
    write(0x80033EF4,_asm('nop\njr $ra\nmove $v0, $zero',0x80033EF4))
    entry=STORE+0x500;code=renderer(entry,_asm)
    assert all(renderer(entry,_asm)==code for _ in range(3)), 'nondeterministic assembler output'
    write(entry,code)
    gp=0x80069E68;stack=0x801F0000;stop=0x80012300
    cache=0x8008D6CC;cache_size=50*128;font=0x80100000;blank=font+0x100
    write(font,b'\xff'*32);write(blank,bytes(32))
    saved_regs=(UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3,
                UC_MIPS_REG_S4,UC_MIPS_REG_S5,UC_MIPS_REG_S6,UC_MIPS_REG_S7)
    uploads=[];lookups=[];writes=[];min_sp=stack;trace=[];snapshots=[];last_sp=stack
    def on_code(cpu,address,size,data):
        nonlocal min_sp,last_sp
        trace.append(hex(address))
        if len(trace)>16:del trace[0]
        if cpu.reg_read(UC_MIPS_REG_SP)!=last_sp or address in (entry,entry+0x88,entry+0xA0,entry+0xA8,0x8001C0F8,0x8001C28C,0x80031870,0x80033EF4):
            sp=cpu.reg_read(UC_MIPS_REG_SP)
            snapshots.append(dict(pc=hex(address),sp=hex(sp),ra=hex(cpu.reg_read(UC_MIPS_REG_RA)),
                                  saved_ra=read(sp+0x24,4).hex()))
            last_sp=sp
        min_sp=min(min_sp,cpu.reg_read(UC_MIPS_REG_SP))
        if address==stop:cpu.emu_stop()
        elif address==0x80031874:
            char=cpu.reg_read(UC_MIPS_REG_A0);lookups.append(char)
        elif address==0x80033EF8:
            rect=struct.unpack('<4h',read(cpu.reg_read(UC_MIPS_REG_A0),8))
            pixels=read(cpu.reg_read(UC_MIPS_REG_A1),rect[2]*rect[3]*2)
            uploads.append((rect,pixels))
    def on_write(cpu,access,address,size,value,data):writes.append((address&0x1fffff,size))
    cpu.hook_add(UC_HOOK_CODE,on_code);cpu.hook_add(UC_HOOK_MEM_WRITE,on_write)
    def mapped(char):
        index=char-32
        table,=struct.unpack('<I',read(0x800521F4+(index>>5)*4,4))
        return int.from_bytes(read(table+(index&31)*2,2),'big')
    cases=[]
    inputs=[(char<<8 | (126-(char-32)),(char-32)%18,(char-32)%13,True)
            for char in range(32,127)]
    inputs += [(0x4120,17,12,True),(0x8140,17,12,False),(0x82A0,0,0,False),(0x4101,17,0,False)]
    metadata=struct.pack('<I',0x00112233)*234
    for char,col,row,paired in inputs:
        write(METADATA,metadata);write(cache-16,b'\xa5'*16)
        initial_counter=char%50
        write(cache+cache_size,b'\x5a'*16);write(gp+0xC08,struct.pack('<I',initial_counter))
        cpu.reg_write(UC_MIPS_REG_GP,gp);cpu.reg_write(UC_MIPS_REG_SP,stack)
        for i,reg in enumerate(saved_regs):cpu.reg_write(reg,0x12340000+i)
        cpu.reg_write(UC_MIPS_REG_RA,stop)
        cpu.reg_write(UC_MIPS_REG_A0,944+col*4);cpu.reg_write(UC_MIPS_REG_A1,row*16)
        cpu.reg_write(UC_MIPS_REG_A2,char)
        uploads.clear();lookups.clear();writes.clear();min_sp=stack
        try:
            cpu.emu_start(entry,stop+4,count=100000)
        except Exception as error:
            raise RuntimeError(dict(code=hex(char),pc=hex(cpu.reg_read(UC_MIPS_REG_PC)),trace=trace,
                                    lookups=lookups,uploads=len(uploads),snapshots=snapshots,
                                    lookup_stub=read(0x80031870,8).hex(),gpu_stub=read(0x80033EF4,8).hex())) from error
        assert cpu.reg_read(UC_MIPS_REG_PC)==stop
        assert cpu.reg_read(UC_MIPS_REG_SP)==stack
        assert [cpu.reg_read(reg) for reg in saved_regs]==[0x12340000+i for i in range(8)]
        expected=bytearray(metadata)
        if paired:
            expected[row*72+col*4+3]=16|(128 if col==0 else 0)
            assert lookups==[mapped(char>>8),mapped(char&255)]
            assert [rect for rect,pixels in uploads]==[(944+col*4,row*16,2,16),(946+col*4,row*16,2,16)]
            if char==0x4120:assert uploads[1][1]==bytes(64),'odd-tail space did not clear the half-cell'
        else:
            assert lookups==[char]
            assert [rect for rect,pixels in uploads]==[(944+col*4,row*16,4,16)]
        assert struct.unpack('<I',read(gp+0xC08,4))[0]==(initial_counter+len(uploads))%50
        assert read(METADATA,936)==bytes(expected)
        assert read(cache-16,16)==b'\xa5'*16 and read(cache+cache_size,16)==b'\x5a'*16
        allowed=[(cache&0x1fffff,cache_size),((gp+0xC08)&0x1fffff,4),
                 ((stack-0x200)&0x1fffff,0x200)]
        if paired:allowed.append(((METADATA+row*72+col*4+3)&0x1fffff,1))
        for addr,size in writes:
            assert any(start<=addr and addr+size<=start+length for start,length in allowed),(hex(addr),size)
        for rect,pixels in uploads:
            x,y,w,h=rect
            assert 944<=x<x+w<=1016 and 0<=y<y+h<=208
        cases.append(dict(code=hex(char),column=col,row=row,paired=paired,uploads=len(uploads),stack_bytes=stack-min_sp))
    return dict(result='Native pair/narrow/wide bitmap conversion and boundary proofs pass.',
                cases=len(cases),printable_ascii_mapping_cases=95,renderer_bytes=len(code),
                original_grid=[18,13],metadata_bytes=936,atlas_pixels=[288,208],
                callee_saved_and_sp_preserved=True,unrelated_writes=0,
                maximum_stack_bytes=max(case['stack_bytes'] for case in cases),details=cases[-4:],
                native_cache_initial_counters='All50 positions, including first/second-upload wrap, exercised across printable cases.',
                limits='BIOS glyph pointer and GPU DMA observed through stubs. Original game bitmap converters/cache execute. No actual glyph-image quality, voice timing, real GPU or physical-console claim.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path);parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.write and (args.output is None or args.output.exists()):parser.error('choose a new --output')
    report=proof();print(json.dumps(report,indent=2))
    if args.write:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
