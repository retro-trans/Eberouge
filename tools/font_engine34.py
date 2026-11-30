"""Native Fusion glyph lookup and bounded proportional questionnaire rasterizer."""
import hashlib,json,struct,sys
from pathlib import Path
from vwf import BASE,BOOT,STORE,ADVANCE_TABLE,FONT_ABI_MARKER,_asm,dialogue_pair
import fusion_font as fusion
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'work/source/name-editor/name-entry-v0133'))
import name_layer
RESERVED=0x3000
PAYLOAD=0x2400
ABI=b'FWF4'
KEYS=STORE+0xB00
WIDE=STORE+0xC00
NARROW=STORE+0x1500
METRICS=STORE+0x18C0
LOOKUP=STORE+0x1940
QDRAW=STORE+0x1B00
DATE=STORE+0x1D00
GLYPH=STORE+0x2380
QUESTION_SITES=(0x800235EC,0x800238A0,0x80023A68,0x8002AC60)

def digest(data):return hashlib.sha256(data).hexdigest()

def lookup_code():
    return _asm(f'''
    lui $t0,{KEYS>>16}
    ori $t0,$t0,{KEYS&65535}
    ori $t1,$zero,97
scan:
    lhu $t2,0($t0)
    nop
    beq $t2,$a0,found
    addiu $t0,$t0,2
    addiu $t1,$t1,-1
    bnez $t1,scan
    nop
    # Preserve the original entry's displaced prologue on fallback.
    addiu $sp,$sp,-0x20
    addiu $v0,$a0,0x7ec0
    j 0x80031878
    nop
found:
    ori $t2,$zero,97
    subu $t1,$t2,$t1
    sltiu $t2,$t1,95
    bnez $t2,indexed
    ori $t2,$zero,95
    beq $t1,$t2,backslash
    ori $t1,$zero,94
    b indexed
    nop
backslash:
    ori $t1,$zero,60
indexed:
    lui $t9,{GLYPH>>16}
    ori $t9,$t9,{GLYPH&65535}
    sw $zero,24($t9)
    sw $zero,28($t9)
    lui $t0,0x8001
    ori $t0,$t0,0xc120
    beq $ra,$t0,narrow
    nop
    sll $t0,$t1,4
    sll $t1,$t1,3
    addu $t0,$t0,$t1
    lui $t1,{WIDE>>16}
    ori $t1,$t1,{WIDE&65535}
    addu $t0,$t0,$t1
    move $t1,$t9
    ori $t2,$zero,6
wide_copy:
    lw $t3,0($t0)
    addiu $t0,$t0,4
    sw $t3,0($t1)
    addiu $t2,$t2,-1
    bnez $t2,wide_copy
    addiu $t1,$t1,4
    jr $ra
    move $v0,$t9
narrow:
    sll $t0,$t1,3
    sll $t1,$t1,1
    addu $t0,$t0,$t1
    lui $t1,{NARROW>>16}
    ori $t1,$t1,{NARROW&65535}
    addu $t0,$t0,$t1
    sw $zero,20($t9)
    move $t1,$t9
    ori $t8,$zero,10
narrow_row:
    lbu $t2,0($t0)
    move $t3,$zero
    andi $t4,$t2,0x80
    sll $t3,$t4,0
    andi $t4,$t2,0x40
    srl $t4,$t4,2
    or $t3,$t3,$t4
    andi $t4,$t2,0x20
    srl $t4,$t4,3
    or $t3,$t3,$t4
    andi $t4,$t2,0x10
    srl $t4,$t4,4
    or $t3,$t3,$t4
    andi $t4,$t2,8
    sll $t4,$t4,12
    or $t3,$t3,$t4
    andi $t4,$t2,4
    sll $t4,$t4,11
    or $t3,$t3,$t4
    andi $t4,$t2,2
    sll $t4,$t4,9
    or $t3,$t3,$t4
    sh $t3,0($t1)
    addiu $t0,$t0,1
    addiu $t8,$t8,-1
    bnez $t8,narrow_row
    addiu $t1,$t1,2
    jr $ra
    move $v0,$t9
    ''',LOOKUP)

def question_code():
    return _asm(f'''
    # Unknown text retains the original renderer before any private allocation.
    move $t0,$a2
    move $t3,$zero
    move $t4,$zero
    lui $t5,{METRICS>>16}
    ori $t5,$t5,{METRICS&65535}
check:
    lbu $t1,0($t0)
    addiu $t0,$t0,1
    beqz $t1,accepted
    addiu $t2,$t1,-32
    sltiu $t6,$t2,95
    beqz $t6,fallback
    addiu $t3,$t3,1
    sltiu $t6,$t3,64
    beqz $t6,fallback
    addu $t2,$t2,$t5
    lbu $t2,0($t2)
    nop
    addu $t4,$t4,$t2
    sltiu $t6,$t4,241
    bnez $t6,check
    nop
fallback:
    j 0x8001c2b0
    nop
accepted:
    addiu $sp,$sp,-0x850
    sw $ra,0x840($sp)
    sw $s0,0x820($sp)
    sw $s1,0x824($sp)
    sw $s2,0x828($sp)
    sw $s3,0x82c($sp)
    sw $s4,0x830($sp)
    sw $s5,0x834($sp)
    sw $s6,0x838($sp)
    sw $s7,0x83c($sp)
    move $s0,$a2
    move $s1,$a0
    move $s2,$a1
    move $s5,$zero
    addiu $a0,$sp,0x20
    move $a1,$zero
    jal 0x8002f3f4
    ori $a2,$zero,0x800
    lui $s3,{NARROW>>16}
    ori $s3,$s3,{NARROW&65535}
    lui $s4,{METRICS>>16}
    ori $s4,$s4,{METRICS&65535}
letter:
    lbu $t0,0($s0)
    addiu $s0,$s0,1
    beqz $t0,upload
    addiu $t0,$t0,-32
    addu $t1,$s4,$t0
    lbu $t1,0($t1)
    sll $t2,$t0,3
    sll $t0,$t0,1
    addu $t0,$t0,$t2
    addu $s6,$s5,$t1
    addu $t0,$t0,$s3
    ori $s7,$zero,10
    addiu $t9,$sp,0x1a0
row:
    lbu $t1,0($t0)
    addiu $t0,$t0,1
    move $t2,$s5
    ori $t3,$zero,0x80
pixel:
    and $t4,$t1,$t3
    beqz $t4,next_pixel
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
    lbu $t8,128($t5)
    nop
    or $t8,$t8,$t7
    sb $t8,128($t5)
next_pixel:
    srl $t3,$t3,1
    bnez $t3,pixel
    addiu $t2,$t2,1
    addiu $s7,$s7,-1
    bnez $s7,row
    addiu $t9,$t9,128
    b letter
    move $s5,$s6
upload:
    sh $s1,0x10($sp)
    sh $s2,0x12($sp)
    ori $t0,$zero,64
    sh $t0,0x14($sp)
    ori $t0,$zero,16
    sh $t0,0x16($sp)
    addiu $a0,$sp,0x10
    jal 0x80033ef4
    addiu $a1,$sp,0x20
    # The queued DMA must finish before its stack bitmap is released.
    jal 0x80033c30
    move $a0,$zero
    lw $ra,0x840($sp)
    lw $s0,0x820($sp)
    lw $s1,0x824($sp)
    lw $s2,0x828($sp)
    lw $s3,0x82c($sp)
    lw $s4,0x830($sp)
    lw $s5,0x834($sp)
    lw $s6,0x838($sp)
    lw $s7,0x83c($sp)
    addiu $sp,$sp,0x850
    jr $ra
    move $v0,$zero
    ''',QDRAW)

def date_code():
    # The two native32x16 numeral slots keep their exact allocations. Clear
    # the whole slot before centering two narrow ASCII characters inside it.
    return _asm('''
    addiu $sp,$sp,-0x38
    sw $s0,0x20($sp)
    sw $s1,0x24($sp)
    sw $s2,0x28($sp)
    sw $ra,0x30($sp)
    move $s0,$a0
    move $s1,$a1
    move $s2,$a2
    sh $a0,0x10($sp)
    sh $a1,0x12($sp)
    ori $t0,$zero,8
    sh $t0,0x14($sp)
    ori $t0,$zero,16
    sh $t0,0x16($sp)
    addiu $a0,$sp,0x10
    move $a1,$zero
    move $a2,$zero
    jal 0x80033dc4
    move $a3,$zero
    jal 0x80033c30
    move $a0,$zero
    addiu $a0,$s0,2
    move $a1,$s1
    jal 0x8001c384
    move $a2,$s2
    lw $ra,0x30($sp)
    lw $s2,0x28($sp)
    lw $s1,0x24($sp)
    lw $s0,0x20($sp)
    addiu $sp,$sp,0x38
    jr $ra
    move $v0,$zero
    ''',DATE)

def patched_exe(base):
    original=(ROOT/'work/source/d1/SLPS_008.44').read_bytes();expected,prior=name_layer.name_exe(original)
    assert base==expected,'Expected exact delivered33 FWN3 engine'
    old_payload=base[-0xB00:];image=bytearray(RESERVED);offset=RESERVED-PAYLOAD
    image[offset:offset+len(old_payload)]=old_payload
    wide,narrow,metrics=fusion.banks()
    keys=[]
    for i in range(95):
        pointer=struct.unpack_from('<I',original,0x800521F4-BASE+(i//32)*4)[0]
        keys.append(int.from_bytes(original[pointer-BASE+(i%32)*2:pointer-BASE+(i%32)*2+2],'big'))
    keys+=[int.from_bytes(dialogue_pair('\\'),'big'),int.from_bytes(dialogue_pair('~'),'big')]
    assert len(keys)==len(set(keys))==97
    blocks=[(KEYS,struct.pack('<97H',*keys)),(WIDE,wide),(NARROW,narrow),(METRICS,metrics),
            (LOOKUP,lookup_code()),(QDRAW,question_code()),(DATE,date_code())]
    intervals=[]
    for address,data in blocks:
        pos=offset+address-STORE
        assert STORE+0xB00<=address<address+len(data)<=GLYPH
        assert not any(image[pos:pos+len(data)])
        image[pos:pos+len(data)]=data;intervals.append({'address':hex(address),'bytes':len(data)})
    for code in range(32,127):
        for key in [int.from_bytes(dialogue_pair(chr(code)),'big'),keys[code-32]]:
            if 0x8100<=key<=0x82ff:image[offset+ADVANCE_TABLE-STORE+key-0x8100]=fusion.advance(chr(code),12)
    image[offset+FONT_ABI_MARKER-STORE:offset+FONT_ABI_MARKER-STORE+4]=ABI
    boot=_asm(f'''
        lui $t0,{(BOOT+offset)>>16}
        ori $t0,$t0,{(BOOT+offset)&65535}
        lui $t1,{STORE>>16}
        ori $t1,$t1,{STORE&65535}
        addiu $t2,$t0,{PAYLOAD}
copy:
        lw $t3,0($t0)
        addiu $t0,$t0,4
        sw $t3,0($t1)
        bne $t0,$t2,copy
        addiu $t1,$t1,4
        j 0x8003ead8
        nop
    ''',BOOT)
    assert len(boot)<offset;image[:len(boot)]=boot
    result=bytearray(base[:-4096]);patches=[]
    def poke(address,before,after):
        at=address-BASE;old=_asm(before,address);new=_asm(after,address)
        assert len(old)==len(new) and result[at:at+len(old)]==old,hex(address)
        result[at:at+len(old)]=new;patches.append({'address':hex(address),'before':old.hex(),'after':new.hex()})
    poke(0x80031870,'addiu $sp,$sp,-0x20\naddiu $v0,$a0,0x7ec0',f'j {LOOKUP:#x}\nnop')
    for site in QUESTION_SITES:poke(site,'jal 0x8001c2b0',f'jal {QDRAW:#x}')
    for site in (0x800133E8,0x80013428):poke(site,'jal 0x8001c2b0',f'jal {DATE:#x}')
    poke(0x8003EB18,'addiu $a0,$a0,-0x5544','addiu $a0,$a0,-0x3544')
    struct.pack_into('<I',result,0x1C,len(original)-2048+RESERVED)
    final=bytes(result+image)
    return final,{'abi':ABI.decode(),'payload_bytes':PAYLOAD,'reservation_bytes':RESERVED,'scratch_bytes':RESERVED-PAYLOAD,
        'executable_sha256':digest(final),'baseline33_sha256':digest(base),'blocks':intervals,'patches':patches,
        'mutable_glyph_scratch':[hex(GLYPH),32],'heap_start':hex(STORE+RESERVED),
        'scope':'Latin12px dialogue/ending glyphs and advances, Latin10px narrow glyphs, bounded VWF questionnaire/slot headings. Original non-Latin fallback retained.',
        'hardware':'Original2MiB RAM and VRAM geometry. Reserve12KiB vs prior4KiB, with8KiB additional heap consumption. A bounded2128-byte CPU stack frame and DrawSync protect question bitmap DMA lifetime.'}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    base=name_layer.configure()['executable'];exe,plan=patched_exe(base);print(json.dumps(plan,indent=2),flush=True)
    if a.write:
        out=ROOT/'work/source/fusion-v0134/engine-v2';out.mkdir(parents=True,exist_ok=True)
        (out/'engine-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(out/'engine.exe').write_bytes(exe)
