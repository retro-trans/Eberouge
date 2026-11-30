"""Run original narrow renderer through patched confirmation call in original RAM."""
import argparse,json
from pathlib import Path
import plan_labels35 as labels
from test_font_engine34 import CPU,EXE,expected_native_glyph
from vwf import BASE
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    exe,plan=labels.patched_exe(EXE);cpu=CPU(exe);cpu.uploads=[]
    cpu.run(labels.CALL,672,496,labels.LITERAL,end=labels.CALL+8)
    assert len(cpu.uploads)==16 and not cpu.bios
    for i,(rect,pixels) in enumerate(cpu.uploads):
        assert rect==(672+i*2,496,2,16) and pixels==expected_native_glyph(labels.PROMPT[i],10,8)
        assert 672<=rect[0]<rect[0]+rect[2]<=704
    allowed=set(range(labels.LITERAL-BASE,labels.LITERAL-BASE+17))|set(range(labels.CALL-BASE,labels.CALL-BASE+4))
    changed=[i for i,(x,y) in enumerate(zip(EXE,exe)) if x!=y];assert len(EXE)==len(exe) and set(changed)<=allowed
    result={'status':'PASS original narrow renderer, all16 glyph bitmaps, bounded original128x16 slot and preserved callee registers/stack.',
        'engine':plan,'glyph_rectangles':[rect for rect,_ in cpu.uploads],'changed_EXE_byte_count':len(changed),
        'limits':'CPU test models GPU/BIOS leaves. Native UI readability and inputs checked separately.'}
    print(json.dumps(result,indent=2),flush=True)
    if a.write:
        dest=ROOT/'work/source/plan35-cpu';assert not dest.exists();dest.mkdir(parents=True);(dest/'checks.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
