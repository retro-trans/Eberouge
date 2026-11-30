"""Pack proportional ASCII into existing16px dialogue tiles; no new VRAM."""
import json,struct
from pathlib import Path
from vwf import STORE,BASE,MIXED_ASCII,_asm
from font_engine34 import WIDE,LOOKUP,GLYPH,PAYLOAD,lookup_code
from queue_capture36 import configure
import fusion_font as fusion
ROOT=Path(__file__).resolve().parents[1]
PACK=STORE+0x1E00
WIDTHS=STORE+0x2300
SENTINEL=0x80ff
def packed_code():
 return _asm(f'''
 addiu $sp,$sp,-0x30
 sw $s3,0($sp)
 sw $s4,4($sp)
 sw $s5,8($sp)
 sw $s6,12($sp)
 sw $s7,16($sp)
 sw $v0,20($sp)
 sw $a0,24($sp)
 sw $a1,28($sp)
 lui $s3,{GLYPH>>16}
 ori $s3,$s3,{GLYPH&65535}
 sw $zero,0($s3)
 sw $zero,4($s3)
 sw $zero,8($s3)
 sw $zero,12($s3)
 sw $zero,16($s3)
 sw $zero,20($s3)
 sw $zero,24($s3)
 sw $zero,28($s3)
 move $s4,$zero
 move $s5,$zero
 lhu $s6,0xc48($gp)
 lhu $s7,0xc40($gp)
 move $t9,$s0
letter:
 addiu $t0,$t9,-32
 lui $t1,{WIDTHS>>16}
 ori $t1,$t1,{WIDTHS&65535}
 addu $t1,$t1,$t0
 lbu $t1,0($t1)
 nop
 addu $t2,$s4,$t1
 sltiu $t3,$t2,17
 beqz $t3,finish
 nop
 beqz $s5,first
 nop
 addiu $s6,$s6,1
 andi $s6,$s6,1023
 addiu $s7,$s7,-1
 sh $s6,0xc48($gp)
 sh $s7,0xc40($gp)
first:
 sll $t3,$t0,4
 sll $t0,$t0,3
 addu $t0,$t0,$t3
 lui $t3,{WIDE>>16}
 ori $t3,$t3,{WIDE&65535}
 addu $t0,$t0,$t3
 move $t3,$s3
 ori $t4,$zero,12
row:
 lhu $t5,0($t0)
 lhu $t6,0($t3)
 andi $t7,$t5,255
 sll $t7,$t7,8
 srl $t5,$t5,8
 or $t5,$t5,$t7
 srlv $t5,$t5,$s4
 andi $t7,$t5,255
 sll $t7,$t7,8
 srl $t5,$t5,8
 or $t5,$t5,$t7
 or $t5,$t5,$t6
 sh $t5,0($t3)
 addiu $t0,$t0,2
 addiu $t3,$t3,2
 addiu $t4,$t4,-1
 bnez $t4,row
 nop
 move $s4,$t2
 addiu $s5,$s5,1
 beqz $s7,finish
 nop
 lui $t0,0x8009
 addu $t0,$t0,$s6
 lbu $t9,-0xee4($t0)
 nop
 ori $t0,$zero,37
 beq $t9,$t0,finish
 nop
 addiu $t0,$t9,-32
 sltiu $t0,$t0,95
 bnez $t0,letter
 nop
finish:
 lw $v0,20($sp)
 lw $v1,0xc2c($gp)
 sll $t0,$s4,24
 or $v1,$v1,$t0
 sw $v1,0($v0)
 lw $a0,24($sp)
 lw $a1,28($sp)
 lw $s3,0($sp)
 lw $s4,4($sp)
 lw $s5,8($sp)
 lw $s6,12($sp)
 lw $s7,16($sp)
 addiu $sp,$sp,0x30
 ori $s0,$zero,{SENTINEL}
 addiu $a0,$a0,0x280
 sll $a1,$a1,4
 j 0x8001dcb8
 addiu $a1,$a1,0x140
 ''',PACK)
def patch(base):
 expected=base_executable();assert base==expected
 result=bytearray(base);changes=[]
 def poke(address,old,new,role):
  off=address-BASE if address<STORE else len(base)-PAYLOAD+address-STORE
  assert result[off:off+len(old)]==old and len(old)==len(new),hex(address)
  result[off:off+len(new)]=new;changes.append({'address':hex(address),'bytes':len(new),'role':role})
 code=packed_code();assert PACK+len(code)<=WIDTHS
 poke(PACK,bytes(len(code)),code,'Compose successive printable ASCII glyphs into one native16px tile.')
 widths=bytes(fusion.advance(chr(c),12) for c in range(32,127))
 poke(WIDTHS,bytes(95),widths,'Pinned12px proportional advances.')
 prefix=_asm(f'ori $t0,$zero,{SENTINEL}\nbne $a0,$t0,ordinary\nlui $v0,{GLYPH>>16}\njr $ra\nori $v0,$v0,{GLYPH&65535}\nordinary:\nnop',LOOKUP)[:-4]
 original=lookup_code();new=prefix+original
 assert LOOKUP+len(new)<=STORE+0x1B00
 poke(LOOKUP,original+bytes(len(prefix)),new,'Reserved glyph key returns composed tile; normal glyph lookup/fallback unchanged.')
 before=base[len(base)-PAYLOAD+MIXED_ASCII-STORE:len(base)-PAYLOAD+MIXED_ASCII-STORE+8]
 poke(MIXED_ASCII,before,_asm(f'j {PACK:#x}\nnop',MIXED_ASCII),'ASCII parser enters bounded tile compositor; queue decrement fix retained.')
 return bytes(result),{'version':'0.1.38','changes':changes,'packed_code_bytes':len(code),'payload_bytes':PAYLOAD,'reservation_bytes':0x3000,'native_dialogue_tiles':[16,3],'VRAM_geometry_unchanged':True,'limits':'Typewriter updates show up to a tile of Latin characters at once. Original page/voice controls and non-Latin fallback retained; hardware and route checks separate.'}
def base_executable():
 import hashlib
 from build_ui33 import get
 exe=get(ROOT/'work/output/Eberouge (En) v0.1.37 (Disc 1).bin','SLPS_008.44')
 assert hashlib.sha256(exe).hexdigest()=='fe479c1aec206d4cb52129e2ff69a8c6c8b0bee3516a8f7ee1d73dbef5045e67'
 return exe
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();exe,plan=patch(base_executable());print(json.dumps(plan,indent=2))
 if a.write:
  out=ROOT/'work/source/readability38-engine-v1';assert not out.exists();out.mkdir(parents=True);(out/'engine.exe').write_bytes(exe);(out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
