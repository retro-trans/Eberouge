"""Wrap complete choices in the native bank, clear of the item-window frame."""

import hashlib
import struct

from tim import parse

TEMPLATE = 0x80051ABC
POSITION_SITE = 0x80027950
HOOK_OFFSET = 0x680
TEXT_CELLS = 10
ASCII_COLUMNS = 20
MAX_LINES = 3
SKIN_WIDTH = 200
SKIN_HEIGHT = 96
ROW_HEIGHT = 48
VISIBLE_ROWS = 2
ARROW_X = 700


def choice_lines(text):
    """Replace only wrapping spaces; preserve every character and boundary space."""
    lines=[]
    remaining=text
    while len(remaining)>ASCII_COLUMNS:
        cut=remaining.rfind(' ',0,ASCII_COLUMNS+1)
        if cut<=0:
            return [text]  # Flag unbreakable strings; never split a word.
        lines.append(remaining[:cut]);remaining=remaining[cut+1:]
    lines.append(remaining)
    assert ' '.join(lines)==text
    return lines


def encode_choice(text):
    lines=choice_lines(text)
    # A future larger string stays complete and flagged until its layout is
    # reviewed; do not silently lose its tail or spill into a third cache row.
    if len(lines)>MAX_LINES or max(map(len,lines))>ASCII_COLUMNS:
        return text.encode('ascii'),lines,False
    return '\n'.join(lines).encode('ascii'),lines,True


def talk_skin(raw):
    """Extend two plain border strips; retain every original palette/pixel."""
    tim = parse(raw, 0)
    if not tim or (tim['w'], tim['h'], tim['bpp']) != (168, 64, 4):
        raise ValueError('unexpected WSELTALK texture')
    assert tim['end'] == len(raw)
    rows = []
    for y in range(64):
        row = tim['data'][y * 84:(y + 1) * 84]
        rows.append(row[:16] + row[16:18] * 4 + row[16:68]
                    + row[66:68] * 4 + row[68:])
        assert len(rows[-1]) == SKIN_WIDTH // 2
    rows=rows[:24]+rows[24:40]*3+rows[40:]
    assert len(rows)==SKIN_HEIGHT
    result = bytearray(raw[:tim['data_off']])
    struct.pack_into('<I', result, tim['data_off'] - 12, 12 + SKIN_WIDTH * SKIN_HEIGHT // 2)
    struct.pack_into('<H', result, tim['data_off'] - 4, SKIN_WIDTH // 4)
    struct.pack_into('<H', result, tim['data_off'] - 2, SKIN_HEIGHT)
    result.extend(b''.join(rows))
    assert (parse(result, 0)['w'], parse(result, 0)['h']) == (SKIN_WIDTH, SKIN_HEIGHT)
    return bytes(result)


def patch_executable(result, image, boot_size, base, store, asm):
    """Keep IDs/scrolling, with two48px slots in the40-word native text bank."""
    hook = store + HOOK_OFFSET
    code = asm('''
        lhu $a0, 2($v1)
        nop
        addiu $a0, $a0, -2
        bnez $a0, store_position
        nop
        sltiu $a0, $v0, 120
        beqz $a0, upper_bound
        nop
        ori $v0, $zero, 120
    upper_bound:
        sltiu $a0, $v0, 121
        bnez $a0, store_position
        nop
        ori $v0, $zero, 120
    store_position:
        sh $v0, 0x20($s1)
        lw $a0, 8($v1)
        j 0x80027958
        nop
    ''', hook)
    start = boot_size + HOOK_OFFSET
    assert start + len(code) <= len(image) and not any(image[start:start + len(code)])
    image[start:start + len(code)] = code
    patches = [
        (TEMPLATE + 9, bytes([8]), bytes([TEXT_CELLS])),
        (TEMPLATE + 5, bytes([16]), bytes([ROW_HEIGHT])),
        (TEMPLATE + 6, bytes([5]), bytes([VISIBLE_ROWS])),
        (POSITION_SITE, bytes.fromhex('200022a60800648c'), asm(f'j {hook:#x}\nnop', POSITION_SITE)),
        # Upload and sprite UV move together; both stay inside this page.
        (0x80028400, bytes.fromhex('b2020634'), asm(f'ori $a2, $zero, {ARROW_X}', 0x80028400)),
        (0x80028424, bytes.fromhex('b2020634'), asm(f'ori $a2, $zero, {ARROW_X}', 0x80028424)),
    ]
    cursor=HOOK_OFFSET+len(code)
    def hook(address,expected,source):
        nonlocal cursor
        payload=asm(source,store+cursor)
        begin=boot_size+cursor
        assert begin+len(payload)<=len(image) and not any(image[begin:begin+len(payload)])
        image[begin:begin+len(payload)]=payload
        patches.append((address,bytes.fromhex(expected),asm(f'j {store+cursor:#x}\nnop',address)))
        cursor+=len(payload)
    for address,expected,first,extra,second in row_sites():
        # DBC is the original template's visible-row mode: only the new talk
        # template uses2; other original templates use5 or1. Original first
        # instruction separates the lhu and its first consumer on R3000.
        hook(address,expected,f'''
            lhu $t9, 0xdbc($gp)
            {first}
            addiu $t9, $t9, -2
            bnez $t9, unchanged
            nop
            {extra}
        unchanged:
            {second}
            j {address+8:#x}
            nop
        ''')
    hook(0x80027960,'bc0d839701001234','''
        lhu $t9, 0xdbc($gp)
        sltiu $t8, $v0, 21
        addiu $t9, $t9, -2
        bnez $t9, keep_y
        nop
        bnez $t8, keep_y
        nop
        ori $v0, $zero, 20
    keep_y:
        lhu $v1, 0xdbc($gp)
        ori $s2, $zero, 1
        j 0x80027968
        nop
    ''')
    # The narrow renderer has an unused final word inside its40-byte frame.
    # Retain the initial X there; LF resets X and advances exactly one16px
    # glyph row. Ordinary/mixed strings keep the original conversion paths.
    hook(0x8001C38C,'218880001800b2af','''
        sw $a0, 0x24($sp)
        move $s1, $a0
        sw $s2, 0x18($sp)
        j 0x8001c394
        nop
    ''')
    hook(0x8001C3C0,'80ff62242000422c','''
        ori $v0, $zero, 10
        bne $v1, $v0, normal
        nop
        lw $s1, 0x24($sp)
        addiu $s2, $s2, 16
        j 0x8001c438
        nop
    normal:
        addiu $v0, $v1, -0x80
        sltiu $v0, $v0, 0x20
        j 0x8001c3c8
        nop
    ''')
    for address, old, new in patches:
        offset = address - base
        if result[offset:offset + len(old)] != old or len(new) != len(old):
            raise ValueError(f'choice patch source differs at {address:#x}')
        result[offset:offset + len(old)] = new
    assert 640 + SKIN_WIDTH // 4 <= ARROW_X < ARROW_X + 4 <= 704
    # WITEM frame owns[808,832)x[400,496); page bounds alone are insufficient.
    assert 768 + TEXT_CELLS * 4 <= 808
    assert 400 + VISIBLE_ROWS * ROW_HEIGHT <= 512
    assert 120 + SKIN_WIDTH <= 320 and TEXT_CELLS * 16 >= ASCII_COLUMNS * 8
    assert 20+24+VISIBLE_ROWS*ROW_HEIGHT+24<=166
    assert cursor<=0x900


def row_sites():
    """Original two instructions, with the extra operation for tall talk rows."""
    return [
        (0x800276EC,'0019030021188302','sll $v1, $v1, 4','addu $t8, $v1, $v1\naddu $v1, $v1, $t8','addu $v1, $s4, $v1'),
        (0x80027788,'10004224f7ff02a6','addiu $v0, $v0, 16','addiu $v0, $v0, 32','sh $v0, -9($s0)'),
        (0x800277AC,'100007341000a2af','ori $a3, $zero, 16','ori $a3, $zero, 48','sw $v0, 0x10($sp)'),
        (0x800277EC,'0011020021186200','sll $v0, $v0, 4','addu $t8, $v0, $v0\naddu $v0, $v0, $t8','addu $v1, $v1, $v0'),
        (0x80027A4C,'1000023423180300','ori $v0, $zero, 16','ori $v0, $zero, 48','negu $v1, $v1'),
        (0x80027BC4,'100002342600a2a7','ori $v0, $zero, 16','ori $v0, $zero, 48','sh $v0, 0x26($sp)'),
        (0x80027BD4,'0081100090011026','sll $s0, $s0, 4','addu $t8, $s0, $s0\naddu $s0, $s0, $t8','addiu $s0, $s0, 400'),
        (0x80027E10,'100003341600a3a7','ori $v1, $zero, 16','ori $v1, $zero, 48','sh $v1, 0x16($sp)'),
        (0x80027E20,'0081100090011026','sll $s0, $s0, 4','addu $t8, $s0, $s0\naddu $s0, $s0, $t8','addiu $s0, $s0, 400'),
        (0x80027F00,'100003341600a3a7','ori $v1, $zero, 16','ori $v1, $zero, 48','sh $v1, 0x16($sp)'),
        (0x80027F2C,'0081100090011026','sll $s0, $s0, 4','addu $t8, $s0, $s0\naddu $s0, $s0, $t8','addiu $s0, $s0, 400'),
    ]


def verify_cpu(exe):
    """Exercise every native style and signed/u16 X boundary through the hook."""
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN
    from unicorn.mips_const import (UC_MIPS_REG_V0, UC_MIPS_REG_V1,
                                   UC_MIPS_REG_A0, UC_MIPS_REG_S1)
    from vwf import BASE, STORE, FONT_SIZE
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_write(0x10000, exe[2048:])
    cpu.mem_write(STORE & 0x1FFFFF, exe[-FONT_SIZE:])
    cases = 0
    for style, template in ((0, 0), (1, 1), (2, 2), (3, 3), (4, 3), (5, 2), (6, 1)):
        for x in (0, 1, 72, 79, 80, 84, 88, 89, 132, 320, 65535, 0xFFFFFFFF):
            style_ptr = 0x80051C90 + style * 12
            original = bytes(cpu.mem_read(0x100000, 64))
            cpu.reg_write(UC_MIPS_REG_V0, x)
            cpu.reg_write(UC_MIPS_REG_V1, style_ptr)
            cpu.reg_write(UC_MIPS_REG_S1, 0x80100000)
            cpu.emu_start(POSITION_SITE, POSITION_SITE + 8, count=80)
            expected = 120 if template == 2 else x & 65535
            actual = bytes(cpu.mem_read(0x100000, 64))
            assert actual == original[:32] + struct.pack('<H', expected) + original[34:]
            assert cpu.reg_read(UC_MIPS_REG_V1) == style_ptr
            descriptor = struct.unpack('<I', exe[style_ptr - BASE + 8:style_ptr - BASE + 12])[0]
            assert cpu.reg_read(UC_MIPS_REG_A0) == descriptor
            cases += 1
    print(f'Native choice position: {cases} cases; other styles and descriptor load preserved.')
    return dict(cases=cases, hook=hex(STORE + HOOK_OFFSET),
                payload_sha256=hashlib.sha256(exe[-FONT_SIZE:]).hexdigest())


def verify_layout(exe):
    """Execute native window init and narrow renderer, stubbing only GPU leaves."""
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn.mips_const import (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,
        UC_MIPS_REG_GP,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_PC,UC_MIPS_REG_V0,
        UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3)
    from vwf import STORE,FONT_SIZE,BASE,_asm
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);cpu.mem_map(0,0x200000)
    cpu.mem_write(0x10000,exe[2048:]);cpu.mem_write(STORE&0x1fffff,exe[-FONT_SIZE:])
    gp=0x80069E68;obj=0x80100000;sp=0x801FF000;stop=0x80012300
    def read(p,n):return bytes(cpu.mem_read(p&0x1fffff,n))
    def write(p,d):cpu.mem_write(p&0x1fffff,d)
    def word(p,v):write(p,struct.pack('<I',v))
    def half(p,v):write(p,struct.pack('<H',v))
    def reg(r):return cpu.reg_read(r)
    def pair(p):return struct.unpack('<2h',read(p,4))
    cpu.reg_write(UC_MIPS_REG_GP,gp)
    glyphs=[];clears=[];sprites=[];getters=[];writes=[]
    from collections import deque
    trace=deque(maxlen=20)
    entries=[]
    def trace_code(c,address,size,data):
        trace.append((hex(address),hex(reg(UC_MIPS_REG_SP)),hex(reg(UC_MIPS_REG_RA)),hex(reg(UC_MIPS_REG_S1))))
        if address<0x80000000:raise RuntimeError('Unexpected native low PC '+str(list(trace)))
        if address in (0x8002790c,0x8001c384,0x8001c448,0x80027c3c):entries.append((hex(address),hex(reg(UC_MIPS_REG_SP)),hex(reg(UC_MIPS_REG_RA))))
    cpu.hook_add(UC_HOOK_CODE,trace_code)
    def callback(c,address,size,data):
        address-=4  # Observe after a real NOP; native return stub owns the PC.
        if address in (0x8001BE8C,0x8001C0F8):
            glyphs.append((reg(UC_MIPS_REG_A0),reg(UC_MIPS_REG_A1),reg(UC_MIPS_REG_A2)))
        elif address==0x80033DC4:clears.append(struct.unpack('<4h',read(reg(UC_MIPS_REG_A0),8)))
        elif address==0x800289E4:
            sprites.append((reg(UC_MIPS_REG_A0),struct.unpack('<2I',read(reg(UC_MIPS_REG_SP)+16,8))))
        elif address==0x80050960:
            value=(132,84)[len(getters)%2];getters.append(value);c.reg_write(UC_MIPS_REG_V0,value)
        else:assert address==0x80029020
    for address in (0x8001BE8C,0x8001C0F8,0x80033DC4,0x800289E4,0x80050960,0x80029020):
        # A host PC redirect at a MIPS function entry can leak its first
        # stack instruction. CPU-only return stubs avoid that artifact.
        write(address,_asm('nop\njr $ra\nnop',address))
        cpu.hook_add(UC_HOOK_CODE,callback,begin=address+4,end=address+4)
    def mem(c,kind,address,size,value,data):writes.append((address&0x1fffff,size))
    cpu.hook_add(UC_HOOK_MEM_WRITE,mem)
    def invoke(address):
        cpu.reg_write(UC_MIPS_REG_SP,sp);cpu.reg_write(UC_MIPS_REG_RA,stop)
        try:cpu.emu_start(address,stop,count=20000)
        except Exception as error:
            raise RuntimeError(f'native layout probe at {reg(UC_MIPS_REG_PC):#x}; entries={entries}; clears={clears}, sprites={sprites}, getters={getters}; trace={list(trace)}') from error
        assert reg(UC_MIPS_REG_PC)==stop and reg(UC_MIPS_REG_SP)==sp
    # Full original native initializer, including object height, ring-cache
    # clears and text uploads, not independent copies of its arithmetic.
    init_cases=0
    for index,mode,width,middle in ((0,5,200,16),(1,5,152,16),(2,2,200,48),(3,1,136,80)):
        template=0x80051984+index*156
        half(template+0x20,width);half(template+0x22,24 if index!=3 else 16)
        half(template+0x4e,middle);half(template+0x7a,24)
        word(gp+0xdb8,template);word(gp+0xdb4,0x80051C90+(index if index<3 else 3)*12)
        for count in (1,2,6):
            write(obj,bytes(128));half(gp+0xdbc,mode);half(gp+0xdc0,5 if mode==1 else mode)
            half(gp+0xdd8,count);half(gp+0xdc8,0);half(gp+0xdcc,0)
            word(gp+0xdd0,0x80110000)
            for i in range(count):
                word(0x80110000+i*4,0x80111000+i*128)
                write(0x80111000+i*128,b'First line\nSecond line\nThird line\0' if index==2 else b'Original\0')
            clears.clear();sprites.clear();getters.clear();glyphs.clear()
            cpu.reg_write(UC_MIPS_REG_A0,obj);invoke(0x8002790c)
            visible=min(count,5 if mode==1 else mode);pitch=48 if index==2 else 16
            assert pair(obj+0x20)==((120,20) if index==2 else (132,84))
            expected_height=(16 if index==3 else 24)+(1 if mode==1 else visible)*middle+24
            assert pair(obj+0x24)==(width,expected_height)
            assert clears==[(768,400+i*pitch,(TEXT_CELLS if index==2 else (10,7,8,6)[index])*4,pitch) for i in range(visible)]
            font=[v for address,v in sprites if address==0x80090384]
            assert font==[((TEXT_CELLS if index==2 else (10,7,8,6)[index])*16,pitch)]
            assert len(glyphs)==visible*(31 if index==2 else 8)
            assert all(400<=y<400+visible*pitch for x,y,ch in glyphs)
            init_cases+=1
    # Original conversion table and loop; glyph leaves are recorded so their
    # coordinates/argument values and caller ABI can be checked independently.
    renderer_cases=0
    for encoded,expected in [(b'',[]),(b'Ab\nCd',[(768,400),(770,400),(768,416),(770,416)]),
        (b'A\x82\xa0i',[(768,400),(770,400),(774,400)]),
        (b'\nA\n',[(768,416)]),
        (b'A'*20+b'\n'+b'Z'*20+b'\n'+b'Q'*20,[(768+i*2,400+row*16) for row in range(3) for i in range(20)])]:
        data=encoded+b'\0';write(0x80112000,data);glyphs.clear();writes.clear()
        sentinels=(0x11223344,0x22334455,0x33445566,0x44556677)
        for r,v in zip((UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3),sentinels):cpu.reg_write(r,v)
        cpu.reg_write(UC_MIPS_REG_A0,768);cpu.reg_write(UC_MIPS_REG_A1,400);cpu.reg_write(UC_MIPS_REG_A2,0x80112000)
        invoke(0x8001c384)
        assert [(x,y) for x,y,ch in glyphs]==expected
        assert read(0x80112000,len(data))==data
        assert [reg(r) for r in (UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3)]==list(sentinels)
        assert all((sp-40)&0x1fffff<=address and address+size<=sp&0x1fffff for address,size in writes)
        renderer_cases+=1
    print(f'Native menu init: {init_cases} cases, exact cache clears/sprite pitch/object bounds; narrow newline: {renderer_cases} mixed/ABI/stack cases.')
    return dict(native_init_cases=init_cases,narrow_renderer_cases=renderer_cases)
