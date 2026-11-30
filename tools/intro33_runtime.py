"""Bounded original profile groups with native captions; no speech audition claim."""
import argparse,json,os,struct,sys
from pathlib import Path
from PIL import Image
from debug import Remote,PC,MESSAGE,PROFILE_TIMER,VM_CONTEXT_PTR,DIALOGUE_GP
from build import function_refs
from formats import script_chunks
from tim import rgb
import demo_preview
import intro_layer
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'work/source/name-editor/name-entry-v0133'))
import name_layer

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--group',type=int,choices=(0,1,2),required=True)
    p.add_argument('--write',action='store_true');p.add_argument('--diagnostic',action='store_true');a=p.parse_args()
    raw=(intro_layer.OUT/'L_DEMO2._SP').read_bytes();chunks=list(script_chunks(raw));size=chunks[0][2]-6
    original_group=demo_preview.group_parameters
    def parameters(group):
        spec=original_group(group);spec['code_size']=size;return spec
    demo_preview.group_parameters=parameters
    source=raw[:];funcs=function_refs(source,chunks);ordered=sorted(funcs.items())
    from extract_text import literals
    ls=list(literals(raw));sites={};cards={}
    for i,row in enumerate(intro_layer.cues(),1):
        voice=next(l for l in ls if l.text.startswith('%v:'+row['voice']+','))
        message=next(o for o,f in ordered if o>voice.offset and f=='message')
        sites[message+4-22]=(i,row)
        card=next(l for l in ls if l.text.lower()==row['card'][:-4].lower())
        timer=next(o for o,f in ordered if o>card.offset and f=='rsttimer')
        cards[timer+4-22]=(i,row)
    selected=(range(1,6),range(6,12),range(12,17))[a.group]
    print(json.dumps({'group':a.group,'captions':list(selected),'output':str(a.output),'code_size':size,'method':'Guarded original group case; native voices and automatic progression retained.'},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    capture=name_layer.configure()['capture']['capture'];seen=set();cardseen=set();observations=[]
    with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45);entry=demo_preview.enter_demo(r)
        try:group=demo_preview.select_group(r,a.group)
        except Exception:
            if r.running:r.interrupt()
            regs=r.regs();(a.output/'failure-registers.json').write_text(json.dumps(regs))
            (a.output/'failure-RAM.bin').write_bytes(r.read(0x80000000,0x200000))
            raise
        def dump():
            (a.output/'checks.json').write_text(json.dumps({'entry':entry,'group':group,'observations':observations,'caption_ids':sorted(seen),'card_ids':sorted(cardseen)},indent=2)+'\n')
        r.breakpoint(MESSAGE);r.breakpoint(PROFILE_TIMER)
        for _ in range(500):
            regs=r.run();assert regs[PC] in (MESSAGE,PROFILE_TIMER),hex(regs[PC])
            ptr=struct.unpack('<I',r.read(VM_CONTEXT_PTR,4))[0];ctx=r.read(ptr,0x80)
            length,=struct.unpack_from('<I',ctx,0x20);code,=struct.unpack_from('<I',ctx,0x28);pc,=struct.unpack_from('<I',ctx,0x3c)
            if length!=size:continue
            table=sites if regs[PC]==MESSAGE else cards
            if pc not in table:continue
            i,row=table[pc]
            if i not in selected:continue
            seen_set=seen if regs[PC]==MESSAGE else cardseen
            if i in seen_set:continue
            stage='caption' if regs[PC]==MESSAGE else 'card'
            assert r.read(code+next(l.text_offset-22 for l in ls if l.text.startswith('%v:'+row['voice']+',')),len('%v:'+row['voice']))==('%v:'+row['voice']).encode('ascii')
            r.unbreak(MESSAGE);r.unbreak(PROFILE_TIMER)
            if a.diagnostic and stage=='caption':
                (a.output/'native-RAM.bin').write_bytes(r.read(0x80000000,0x200000))
                (a.output/'native-registers.json').write_text(json.dumps(r.regs()))
                for label,rect in [('textures',[320,0,320,224]),('palettes',[0,480,1024,16])]:
                    data=capture(r,rect);(a.output/(label+'.rgb16')).write_bytes(data)
                    im=Image.new('RGB',(rect[2],rect[3]));im.putdata([rgb(c[0]) for c in struct.iter_unpack('<H',data)]);im.save(a.output/(label+'.png'))
                print('Native texture/palette/RAM diagnostic captured',flush=True)
                return
            rects=([[0,0,320,480]] if i==min(selected) and stage=='caption' else [[64,160,192,72],[64,400,192,72]])
            pixels=b''.join(capture(r,rect) for rect in rects);(a.output/('%02d-%s.rgb16'%(i,stage))).write_bytes(pixels)
            width=rects[0][2];height=sum(rect[3] for rect in rects)
            im=Image.new('RGB',(width,height));im.putdata([rgb(c[0]) for c in struct.iter_unpack('<H',pixels)]);im.save(a.output/('%02d-%s.png'%(i,stage)))
            observed={'id':i,'voice':row['voice'],'stage':stage,'pc':hex(pc),'English':row['english'],'capture_rectangles':rects,'dialogue_voice_handle':r.read(DIALOGUE_GP+0xC58,4).hex()}
            observations.append(observed);seen_set.add(i);dump();print('Captured',i,stage,row['character'],flush=True)
            if seen==cardseen==set(selected):break
            r.breakpoint(MESSAGE);r.breakpoint(PROFILE_TIMER)
        assert seen==cardseen==set(selected),(seen,cardseen)
        dump()

if __name__=='__main__':main()
