"""Scoped Meadow banner bitmap, renderer and exact-size local disc overlay."""
import argparse, json, math, struct
from pathlib import Path
from PIL import Image, ImageDraw
import fusion_font as fusion
from vwf import STORE, BASE, BOOT, FONT_ABI_MARKER, SCENE_CAPTION_CALL, SCENE_CAPTION_NARROW, _asm
from build_ui33 import get, digest
from build import update_disc
from formats import members, pack
from build_readability38 import compact
import font_art34, title_refresh33
ROOT=Path(__file__).resolve().parents[1]
VERSION='0.1.43'; OLD=0x2600; PAYLOAD=0x2c00; RESERVED=0x3000
ENTRY=STORE+OLD; TEXT=STORE+0x27f0; BITMAP=STORE+0x2800
OUT=ROOT/'work/source/meadow43-candidate-v2'; ART=ROOT/'work/ui/meadow43-v2'

def bitmap():
    font=fusion.native(12)
    mask=Image.new('L',(112,16));d=ImageDraw.Draw(mask);box=d.textbbox((0,0),'Meadow',font=font)
    w,h=box[2]-box[0],box[3]-box[1];x=(112-w-1)//2;y=(16-h-1)//2
    d.text((x-box[0],y-box[1]),'Meadow',font=font,fill=255)
    indices=Image.new('L',mask.size)
    for yy in range(15):
        for xx in range(111):
            if mask.getpixel((xx,yy))>=128:indices.putpixel((xx+1,yy+1),6)
    for yy in range(16):
        for xx in range(112):
            if mask.getpixel((xx,yy))>=128:indices.putpixel((xx,yy),15)
    raw=bytes(indices.getpixel((xx,yy))|(indices.getpixel((xx+1,yy))<<4) for yy in range(16) for xx in range(0,112,2))
    preview=Image.new('RGB',indices.size,(30,33,42))
    for yy in range(16):
        for xx in range(112):
            n=indices.getpixel((xx,yy))
            if n:preview.putpixel((xx,yy),(250,250,250) if n==15 else (55,55,55))
    return raw,preview,{'text':'Meadow','font':'Fusion Pixel12 proportional Latin, native size','raster':'Unscaled pixel glyphs, native ink15/shadow6 palette indices','ink_rectangle':list(indices.getbbox()),'texture_pixels':[112,16],'texture_VRAM_words':[728,496,28,16],'same_banner_and_native_sprite':True}

def renderer():
    return _asm(f'''
    ori $t0,$zero,728
    bne $a0,$t0,fallback
    ori $t0,$zero,496
    bne $a1,$t0,fallback
    move $t0,$a2
    ori $t3,$zero,16
leading:
    lbu $t1,0($t0)
    addiu $t3,$t3,-1
    beqz $t3,fallback
    ori $t2,$zero,32
    bne $t1,$t2,compare_setup
    nop
    b leading
    addiu $t0,$t0,1
compare_setup:
    lui $t2,{TEXT>>16}
    ori $t2,$t2,{TEXT&65535}
compare:
    lbu $t1,0($t0)
    lbu $t4,0($t2)
    nop
    beqz $t4,trailing
    nop
    bne $t1,$t4,fallback
    addiu $t3,$t3,-1
    beqz $t3,fallback
    addiu $t0,$t0,1
    b compare
    addiu $t2,$t2,1
trailing:
    beqz $t1,accepted
    ori $t4,$zero,32
    bne $t1,$t4,fallback
    addiu $t3,$t3,-1
    beqz $t3,fallback
    addiu $t0,$t0,1
    lbu $t1,0($t0)
    b trailing
    nop
fallback:
    j {SCENE_CAPTION_NARROW:#x}
    nop
accepted:
    addiu $sp,$sp,-0x28
    sw $ra,0x20($sp)
    sh $a0,0x10($sp)
    sh $a1,0x12($sp)
    ori $t0,$zero,28
    sh $t0,0x14($sp)
    ori $t0,$zero,16
    sh $t0,0x16($sp)
    lui $a1,{BITMAP>>16}
    ori $a1,$a1,{BITMAP&65535}
    jal 0x80033ef4
    addiu $a0,$sp,0x10
    jal 0x80033c30
    move $a0,$zero
    lw $ra,0x20($sp)
    addiu $sp,$sp,0x28
    jr $ra
    move $v0,$zero
    ''',ENTRY)

def engine(base):
    assert base[-OLD+FONT_ABI_MARKER-STORE:-OLD+FONT_ABI_MARKER-STORE+4]==b'FWF5'
    raw,preview,layout=bitmap();code=renderer();assert ENTRY+len(code)<=TEXT and BITMAP+len(raw)<=STORE+PAYLOAD
    result=bytearray(base);start=len(base)-PAYLOAD;assert not any(base[start:len(base)-OLD])
    payload=bytearray(PAYLOAD);payload[:OLD]=base[-OLD:];payload[OLD:OLD+len(code)]=code
    payload[TEXT-STORE:TEXT-STORE+7]=b'Meadow\0';payload[BITMAP-STORE:BITMAP-STORE+len(raw)]=raw
    payload[FONT_ABI_MARKER-STORE:FONT_ABI_MARKER-STORE+4]=b'FWF6';result[start:]=payload
    edits=[]
    for at,old,new in [(BOOT+4,_asm(f'ori $t0,$t0,{(BOOT+RESERVED-OLD)&65535}',BOOT+4),_asm(f'ori $t0,$t0,{(BOOT+RESERVED-PAYLOAD)&65535}',BOOT+4)),(BOOT+16,_asm(f'addiu $t2,$t0,{OLD}',BOOT+16),_asm(f'addiu $t2,$t0,{PAYLOAD}',BOOT+16)),(SCENE_CAPTION_CALL,_asm(f'jal {SCENE_CAPTION_NARROW:#x}',SCENE_CAPTION_CALL),_asm(f'jal {ENTRY:#x}',SCENE_CAPTION_CALL))]:
        p=at-BASE;assert base[p:p+4]==old;result[p:p+4]=new;edits.append(hex(at))
    allowed=set(range(start,len(base)))|{a-BASE+i for a in [BOOT+4,BOOT+16,SCENE_CAPTION_CALL] for i in range(4)}
    assert len(result)==len(base) and all(a==b or i in allowed for i,(a,b) in enumerate(zip(base,result)))
    # Existing code/data, including mutable caches, remains at the same RAM addresses.
    before=bytearray(base[-OLD:]);after=bytearray(payload[:OLD]);before[FONT_ABI_MARKER-STORE:FONT_ABI_MARKER-STORE+4]=b'FWF6';assert before==after
    return bytes(result),preview,{'version':VERSION,**layout,'ABI':'FWF6','payload_bytes':PAYLOAD,'reservation_bytes':RESERVED,'scratch_bytes':RESERVED-PAYLOAD,'code_bytes':len(code),'hook_addresses':edits,'scope':'Exact Meadow scene caption only, with bounded padding match; all other strings/coordinates use original narrow renderer. Existing heap reservation, EXE size and VRAM rectangle retained.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    images={d:ROOT/f'work/output/Eberouge (En) v0.1.42 (Disc {d}).bin' for d in (1,2)}
    for row in json.loads((ROOT/'docs/reviews/v0.1.42.json').read_text())['validation']['image_checksums']:assert digest(images[row['disc']])==row['patched_sha256']
    original=get(images[1],'SLPS_008.44');exe,preview,plan=engine(original)
    assert get(images[2],'SLPS_008.45')==original
    bg=get(images[1],'PICBG.ARC');m=next(m for m in members(bg) if m.name=='T_DES._TI')
    title=font_art34.scope(title_refresh33)['background'](title_refresh33.source('PICBG.ARC',m.name),VERSION)
    backgrounds=compact(bg,{m.name:pack(title,bg[m.offset+4:m.offset+8])})
    print(json.dumps({'output':str(OUT),'art':str(ART),**plan},indent=2),flush=True)
    if not a.write:return
    assert not OUT.exists() and not ART.exists();OUT.mkdir(parents=True);ART.mkdir(parents=True)
    (OUT/'engine.exe').write_bytes(exe);preview.resize((672,96),Image.NEAREST).save(ART/'meadow.png');(ART/'layout.json').write_text(json.dumps(plan,indent=2)+'\n')
    report={**plan,'discs':[]}
    from disc import file_table
    for d,src in images.items():
        updates={f'SLPS_008.4{d+3}':exe,'PICBG.ARC':backgrounds};assert get(src,'PICBG.ARC')==bg
        dest=OUT/f'Eberouge (En) v{VERSION} (Disc {d}).bin';update_disc(src,dest,updates)
        with src.open('rb') as bf,dest.open('rb') as nf:
            table=file_table(bf);assert table==file_table(nf);regions=[(r['lba']*2352,(r['lba']+math.ceil(r['size']/2048))*2352) for r in table if r['path'] in updates];bf.seek(0);nf.seek(0);off=0;changed=[]
            while True:
                b=bf.read(2352);n=nf.read(2352)
                if not b:assert not n;break
                if b!=n:assert any(lo<=off<hi for lo,hi in regions);changed.append(off//2352)
                off+=2352
        assert src.stat().st_size==dest.stat().st_size
        for name,data in updates.items():assert get(dest,name)==data
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':d,'sha256':digest(dest),'bytes':dest.stat().st_size,'changed_sectors':changed,'all_other_raw_sectors_exact':True,'ISO_table_unchanged':True});print('Disc',d,'exact scope/readback PASS',flush=True)
    (OUT/'meadow-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
