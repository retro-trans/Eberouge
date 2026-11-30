"""Proportional menu/status strips and compact native choice geometry."""
import struct,json
from pathlib import Path
from vwf import STORE,BASE,BOOT,FONT_ABI_MARKER,_asm
from font_engine34 import NARROW,METRICS,PAYLOAD as OLD_PAYLOAD,LOOKUP,QDRAW,lookup_code
from readability_engine38 import patch as dialogue_patch,packed_code,PACK,WIDTHS,base_executable
def configure():return {'executable':base_executable()}
ROOT=Path(__file__).resolve().parents[1]
DRAW=STORE+0x1FA0
TEMPLATE=0x80051ABC
PAYLOAD=0x2600
FRAME=STORE+0x2520

def frame_code():
 return _asm('''
 lhu $t9,0xdbc($gp)
 nop
 addiu $t9,$t9,-2
 bnez $t9,fallback
 nop
 addiu $sp,$sp,-0x50
 sw $ra,4($sp)
 move $t0,$a0
 addiu $t1,$sp,0x10
 ori $t2,$zero,11
copy:
 lw $t3,0($t0)
 addiu $t0,$t0,4
 sw $t3,0($t1)
 addiu $t2,$t2,-1
 bnez $t2,copy
 addiu $t1,$t1,4
 lw $t0,0xdb8($gp)
 lhu $t1,8($a0)
 lw $t0,0x14($t0)
 sll $t1,$t1,12
 lw $t0,0xc($t0)
 nop
 lhu $t0,4($t0)
 nop
 sll $t0,$t0,2
 divu $zero,$t1,$t0
 mflo $t1
 sh $t0,0x18($sp)
 sh $t1,0x2c($sp)
 jal 0x80029064
 addiu $a0,$sp,0x10
 lw $ra,4($sp)
 addiu $sp,$sp,0x50
 jr $ra
 nop
fallback:
 j 0x80029064
 nop
 ''',FRAME)
def draw_code():
 return _asm(f'''
 ori $t9,$zero,161
 ori $t8,$zero,320
 bne $a0,$t8,width_ready
 sltiu $v0,$a1,64
 beqz $v0,width_ready
 nop
 ori $t9,$zero,97
width_ready:
 move $t0,$a2
 move $t3,$zero
 move $t4,$zero
 ori $t7,$zero,1
 lui $t5,{METRICS>>16}
 ori $t5,$t5,{METRICS&65535}
check:
 lbu $t1,0($t0)
 addiu $t0,$t0,1
 beqz $t1,accepted
 ori $t2,$zero,10
 bne $t1,$t2,ordinary
 nop
 addiu $t7,$t7,1
 sltiu $t6,$t7,4
 beqz $t6,fallback
 move $t4,$zero
 b check
 nop
ordinary:
 addiu $t2,$t1,-32
 sltiu $t6,$t2,95
 beqz $t6,fallback
 addiu $t3,$t3,1
 sltiu $t6,$t3,193
 beqz $t6,fallback
 addu $t2,$t2,$t5
 lbu $t2,0($t2)
 nop
 addu $t4,$t4,$t2
 sltu $t6,$t4,$t9
 bnez $t6,check
 nop
fallback:
 j 0x8001c2b0
 nop
accepted:
 addiu $sp,$sp,-0xf60
 sw $ra,0xf20($sp)
 sw $s0,0xf24($sp)
 sw $s1,0xf28($sp)
 sw $s2,0xf2c($sp)
 sw $s3,0xf30($sp)
 sw $s4,0xf34($sp)
 sw $s5,0xf38($sp)
 sw $s6,0xf3c($sp)
 sw $s7,0xf40($sp)
 sw $t7,0xf44($sp)
 addiu $t9,$t9,-1
 srl $t9,$t9,1
 sw $t9,0xf4c($sp)
 move $s0,$a2
 move $s1,$a0
 move $s2,$a1
 move $s5,$zero
 sll $t0,$t9,1
 addu $t0,$t0,$t9
 addiu $s6,$sp,0x20
 addu $s6,$s6,$t0
 addiu $t0,$sp,0x20
 ori $t1,$zero,960
clear:
 sw $zero,0($t0)
 addiu $t0,$t0,4
 addiu $t1,$t1,-1
 bnez $t1,clear
 nop
 lui $s3,{NARROW>>16}
 ori $s3,$s3,{NARROW&65535}
 lui $s4,{METRICS>>16}
 ori $s4,$s4,{METRICS&65535}
letter:
 lbu $t0,0($s0)
 addiu $s0,$s0,1
 beqz $t0,upload
 ori $t1,$zero,10
 bne $t0,$t1,glyph
 nop
 lw $t1,0xf4c($sp)
 nop
 sll $t1,$t1,4
 addu $s6,$s6,$t1
 b letter
 move $s5,$zero
glyph:
 addiu $t0,$t0,-32
 addu $t1,$s4,$t0
 lbu $t1,0($t1)
 sll $t2,$t0,3
 sll $t0,$t0,1
 addu $t0,$t0,$t2
 addu $t1,$s5,$t1
 sw $t1,0xf48($sp)
 addu $t0,$t0,$s3
 ori $s7,$zero,10
 move $t9,$s6
row:
 lbu $t1,0($t0)
 addiu $t0,$t0,1
 move $t2,$s5
 ori $t3,$zero,128
pixel:
 and $t4,$t1,$t3
 beqz $t4,next
 srl $t5,$t2,1
 addu $t5,$t5,$t9
 andi $t6,$t2,1
 sll $t6,$t6,2
 ori $t7,$zero,15
 sllv $t7,$t7,$t6
 lbu $t8,0($t5)
 nop
 or $t8,$t8,$t7
 sb $t8,0($t5)
 addiu $t4,$t2,1
 srl $t5,$t4,1
 addu $t5,$t5,$t9
 andi $t6,$t4,1
 sll $t6,$t6,2
 ori $t7,$zero,6
 sllv $t7,$t7,$t6
 lw $t4,0xf4c($sp)
 nop
 addu $t4,$t4,$t5
 lbu $t8,0($t4)
 nop
 or $t8,$t8,$t7
 sb $t8,0($t4)
next:
 srl $t3,$t3,1
 bnez $t3,pixel
 addiu $t2,$t2,1
 addiu $s7,$s7,-1
 lw $t4,0xf4c($sp)
 bnez $s7,row
 addu $t9,$t9,$t4
 b letter
 lw $s5,0xf48($sp)
upload:
 sh $s1,0x10($sp)
 sh $s2,0x12($sp)
 lw $t0,0xf4c($sp)
 nop
 srl $t0,$t0,1
 sh $t0,0x14($sp)
 lw $t0,0xf44($sp)
 nop
 sll $t0,$t0,4
 sh $t0,0x16($sp)
 addiu $a0,$sp,0x10
 jal 0x80033ef4
 addiu $a1,$sp,0x20
 jal 0x80033c30
 move $a0,$zero
 lw $ra,0xf20($sp)
 lw $s0,0xf24($sp)
 lw $s1,0xf28($sp)
 lw $s2,0xf2c($sp)
 lw $s3,0xf30($sp)
 lw $s4,0xf34($sp)
 lw $s5,0xf38($sp)
 lw $s6,0xf3c($sp)
 lw $s7,0xf40($sp)
 addiu $sp,$sp,0xf60
 jr $ra
 move $v0,$zero
 ''',DRAW)
def init_code(address):
 return _asm(f'''
 lhu $t0,0xdbc($gp)
 ori $t1,$zero,2
 bne $t0,$t1,original
 nop
 ori $t1,$zero,1
 move $t2,$zero
 lw $t3,0xdd0($gp)
 lhu $t4,0xdd8($gp)
 lui $v1,{METRICS>>16}
 ori $v1,$v1,{METRICS&65535}
item:
 beqz $t4,finish
 nop
 lw $t5,0($t3)
 move $t6,$zero
 ori $t7,$zero,1
char:
 lbu $t8,0($t5)
 addiu $t5,$t5,1
 sltu $t9,$t2,$t6
 beqz $t9,measure_done
 nop
 move $t2,$t6
measure_done:
 beqz $t8,done
 ori $t9,$zero,10
 bne $t8,$t9,ink
 nop
 addiu $t7,$t7,1
 b char
 move $t6,$zero
ink:
 addiu $t8,$t8,-32
 sltiu $t9,$t8,95
 beqz $t9,char
 ori $t9,$zero,8
 addu $t8,$t8,$v1
 lbu $t9,0($t8)
 nop
 b char
 addu $t6,$t6,$t9
done:
 sltu $t9,$t1,$t7
 beqz $t9,next_item
 nop
 move $t1,$t7
next_item:
 addiu $t3,$t3,4
 b item
 addiu $t4,$t4,-1
finish:
 addiu $t2,$t2,16
 srl $t2,$t2,4
 sltiu $t0,$t2,4
 beqz $t0,min_ok
 nop
 ori $t2,$zero,4
min_ok:
 sltiu $t0,$t2,11
 bnez $t0,max_ok
 nop
 ori $t2,$zero,10
max_ok:
 lui $t3,{TEMPLATE>>16}
 ori $t3,$t3,{TEMPLATE&65535}
 sb $t2,9($t3)
 sll $t2,$t2,4
 addiu $t2,$t2,40
 sh $t2,0x20($t3)
 sh $t2,0x4c($t3)
 sh $t2,0x78($t3)
 addiu $t0,$t2,-16
 sb $t0,0xc($t3)
 sll $t1,$t1,4
 sb $t1,5($t3)
 sh $t1,0x4e($t3)
original:
 addiu $sp,$sp,-0x40
 j 0x80027914
 sw $s0,0x30($sp)
 ''',address)
def patch(base):
 expected,_=dialogue_patch(configure()['executable']);assert base==expected
 result=bytearray(base);changes=[]
 assert not any(base[len(base)-PAYLOAD:len(base)-OLD_PAYLOAD])
 result[len(base)-PAYLOAD:]=base[-OLD_PAYLOAD:]+bytes(PAYLOAD-OLD_PAYLOAD)
 def offset(a):return a-BASE if a<STORE else len(base)-PAYLOAD+a-STORE
 def poke(a,new,role,old=None):
  at=offset(a);before=result[at:at+len(new)]
  if old is not None:assert before==old,hex(a)
  result[at:at+len(new)]=new;changes.append({'address':hex(a),'bytes':len(new),'role':role})
 code=draw_code();init=STORE+0x2400;body=init_code(init)
 assert DRAW+len(code)<=WIDTHS and init+len(body)<=FRAME
 poke(BOOT+4,_asm(f'ori $t0,$t0,{(BOOT+0x3000-PAYLOAD)&65535}',BOOT+4),'Move source payload within unchanged EXE prefix.')
 poke(BOOT+16,_asm(f'addiu $t2,$t0,{PAYLOAD}',BOOT+16),'Copy9728 bytes inside unchanged12KiB reservation.')
 poke(FONT_ABI_MARKER,b'FWF5','New payload/scratch ABI.')
 poke(DRAW,code,'Bounded160px proportional1–3-line menu/status raster.',bytes(len(code)))
 poke(init,body,'Fit talk window to full option widths and maximum line count.',bytes(len(body)))
 frame=frame_code();assert FRAME+len(frame)<=STORE+PAYLOAD
 poke(FRAME,frame,'Scale complete gold frame textures to measured width without cropping the right caps.',bytes(len(frame)))
 for site in (0x8002783c,0x80027870,0x800278b0):poke(site,_asm(f'jal {FRAME:#x}',site),'Preserve complete frame art in compact choices.',_asm('jal 0x80029064',site))
 poke(0x8002790c,_asm(f'j {init:#x}\nnop',0x8002790c),'Measure each choice menu before native initialization.',_asm('addiu $sp,$sp,-0x40\nsw $s0,0x30($sp)',0x8002790c))
 # Reuse the retired single-letter ASCII routine for three display-only
 # row hooks. Texture cache pitch and allocations stay at48px per option.
 cursor=STORE+0x78
 specs=[(0x80027788,'addiu $v0,$v0,16','addiu $v0,$v0,-16\naddu $v0,$v0,$t8','sh $v0,-9($s0)'),
        (0x800277ac,'ori $a3,$zero,16','move $a3,$t8','sw $v0,0x10($sp)'),
        (0x800277ec,'sll $v0,$v0,4','srl $v0,$v0,4\nmultu $v0,$t8\nmflo $v0','addu $v1,$v1,$v0')]
 for site,first,extra,last in specs:
  hook=_asm(f'''lhu $t9,0xdbc($gp)
 {first}
 addiu $t9,$t9,-2
 bnez $t9,done
 lui $t8,0x8005
 lbu $t8,0x1ac1($t8)
 nop
 {extra}
done:
 {last}
 j {site+8:#x}
 nop''',cursor)
  if cursor+len(hook)>STORE+0x100:
   cursor=LOOKUP+len(lookup_code())+20
   hook=_asm(f'''lhu $t9,0xdbc($gp)
 {first}
 addiu $t9,$t9,-2
 bnez $t9,done
 lui $t8,0x8005
 lbu $t8,0x1ac1($t8)
 nop
 {extra}
done:
 {last}
 j {site+8:#x}
 nop''',cursor)
   assert cursor+len(hook)<=QDRAW
  poke(cursor,hook,'Display row height follows compact talk window; cache stays48px.')
  poke(site,_asm(f'j {cursor:#x}\nnop',site),'Compact screen spacing/highlight only.');cursor+=len(hook)
 # Route the actual native menu upload sites, leaving letters/ending/date
 # converters alone. Their existing source arguments and cache origins stay.
 original=(ROOT/'work/source/d1/SLPS_008.44').read_bytes();sites=[]
 for addr in range(0x80027600,0x80028200,4):
  if original[addr-BASE:addr-BASE+4]==_asm('jal 0x8001c384',addr):sites.append(addr)
 for addr in sites+[0x800296f0,0x80029734,0x800297a8,0x80029818]:poke(addr,_asm(f'jal {DRAW:#x}',addr),'Proportional native menu/full status fields.')
 for address,source,text in [(0x80010624,'持ち物はありません','No items.'),(0x80010b88,'入っていない','No club'),(0x80010b7c,'%2d月%2d日','%2d/%2d'),(0x80010140,'%2u月%2u日','%2u/%2u')]:
  old=source.encode('cp932')+b'\0';new=text.encode('ascii')+b'\0';assert len(new)<=len(old),(source,text)
  poke(address,new.ljust(len(old),b'\0'),'English UI literal/date format.',old)
 return bytes(result),{'version':'0.1.38','abi':'FWF5','payload_bytes':PAYLOAD,'reservation_bytes':0x3000,'scratch_bytes':0x3000-PAYLOAD,'menu_raster_bytes':len(code),'adaptive_init_bytes':len(body),'changes':changes,'native_menu_call_sites':[hex(a) for a in sites],'cache_geometry':'Original160x48 two talk rows; text upload height16/32/48, native frame/highlight follows actual lines.','status':'Complete ASCII given/surname, birthday slash and club name rendered proportionally in original96px strips; upload stride is48 bytes, not the menu80.','maximum_stack_bytes':0xf60}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();exe,plan=patch(dialogue_patch(configure()['executable'])[0]);print(json.dumps(plan,indent=2))
 if a.write:
  out=ROOT/'work/source/readability38-menus-v8';assert not out.exists();out.mkdir(parents=True);(out/'engine.exe').write_bytes(exe);(out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
