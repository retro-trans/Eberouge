"""Independent source-flow, archive, native VM alignment and CD parity checks."""
import argparse, json, struct
from pathlib import Path
from build_ui33 import get
from formats import members, unpack, script_chunks
from build import function_refs
from extract_text import literals
from tim import parse
from cdsector import self_test
ROOT=Path(__file__).resolve().parents[1]
def index(a):return {m.name:m for m in members(a)}
def value(a,m):return a[m.offset:m.offset+m.size]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();folder=ROOT/'work/source/timed41-candidate-v1';report=json.loads((folder/'timed-build.json').read_text());results=[]
    for d in (1,2):
        old=ROOT/f'work/output/Eberouge (En) v0.1.40 (Disc {d}).bin';new=folder/f'Eberouge (En) v0.1.41 (Disc {d}).bin';bga=get(old,'PICBG.ARC');bgn=get(new,'PICBG.ARC');bi=index(bga);ni=index(bgn);assert bi.keys()==ni.keys();changes=[]
        allowed={'OPNAMEA._TI','OPNAMEB._TI','OPNAMEC._TI','OPBIRTH._TI','OPDECIDE._TI','T_DES._TI'}
        for name,m in bi.items():
            before=value(bga,m);after=value(bgn,ni[name])
            if before==after:continue
            assert name in allowed;changes.append(name);before=unpack(before);after=unpack(after);t=parse(before,0);n=parse(after,0);assert before[:t['data_off']]==after[:n['data_off']] and len(before)==len(after)
            rect=(260,200,320,224) if name=='T_DES._TI' else (90,136,230,164) if name=='OPDECIDE._TI' else (0,17,320,35)
            for y in range(224):
                for x in range(320):
                    at=t['data_off']+2*(y*320+x);assert before[at+1]&128==after[at+1]&128
                    if not(rect[0]<=x<rect[2] and rect[1]<=y<rect[3]):assert before[at:at+2]==after[at:at+2],(name,x,y)
        assert set(changes)==allowed
        bc=get(old,'PICCH.ARC');nc=get(new,'PICCH.ARC');bci=index(bc);nci=index(nc);assert len(nci)==len(bci)+30==1920 and list(nci)==sorted(nci)
        for name,m in bci.items():assert value(bc,m)==value(nc,nci[name]),name
        new_names=set(nci)-set(bci);assert new_names=={f'VC41{i:02d}{side}{suffix}._TI' for i in range(1,6) for side in ['L','R'] for suffix in ['','K','M']}
        for name in new_names:
            t=parse(unpack(value(nc,nci[name])),0);suffix='K' if name.endswith('K._TI') else 'M' if name.endswith('M._TI') else ''
            expected={'':(168,224,8),'K':(24,48,8),'M':(8,16,8)}[suffix];assert (t['w'],t['h'],t['bpp'])==expected
            if suffix:assert not any(t['data'])
        bs=get(old,'SCRIPT.ARC');ns=get(new,'SCRIPT.ARC');bsi=index(bs);nsi=index(ns);assert bsi.keys()==nsi.keys()
        for name,m in bsi.items():
            if name!='BEGIN._SP':assert value(bs,m)==value(ns,nsi[name]),name
        before=unpack(value(bs,bsi['BEGIN._SP']));after=unpack(value(ns,nsi['BEGIN._SP']));_,start,length=next(script_chunks(before));end=start+length;base=start+6
        wrappers=report['script']['wrappers'];sites={int(r['source_ref'],16) for r in wrappers};allowed_code={p for ref in sites for p in range(ref-1,ref+4)}|set(range(4,8))|set(range(12,16));assert all(i in allowed_code or before[i]==after[i] for i in range(end))
        for row in wrappers:
            ref=int(row['source_ref'],16);assert after[ref-1]==0x11 and struct.unpack_from('<I',after,ref)[0]==row['block_pc']
        original=(ROOT/'work/source/scripts/BEGIN._SP').read_bytes()
        for lit in literals(original):
            def operand(raw):
                at=base+struct.unpack_from('<I',raw,lit.fixup)[0];return raw[at:raw.index(0,at)]
            assert operand(before)==operand(after)
        bf=function_refs(before,list(script_chunks(before)));nf=function_refs(after,list(script_chunks(after)));assert len(nf)==len(bf)+20
        assert all(nf.get(ref)==fn for ref,fn in bf.items() if ref not in sites)
        old_sections={tag:before[pos:pos+size] for tag,pos,size in script_chunks(before) if tag in [b'NVAR',b'SVAR']};new_sections={tag:after[pos:pos+size] for tag,pos,size in script_chunks(after) if tag in [b'NVAR',b'SVAR']};assert old_sections==new_sections
        exe=get(new,f'SLPS_008.4{d+3}');assert exe==get(old,f'SLPS_008.4{d+3}')
        r={'disc':d,'backgrounds':changes,'original_character_payloads_exact':len(bci),'new_caption_records':30,'only_BEGIN_changed':True,'old_literal_values_and_variables_exact':True,'original_unwrapped_calls_and_branches_exact':True,'executable_exact40':True,'changed_raw_sectors':len(report['discs'][d-1]['changed_sectors'])}
        if a.write:assert self_test(new,report['discs'][d-1]['changed_sectors'])==r['changed_raw_sectors'];r['EDC_ECC']='PASS'
        results.append(r)
    from verify import verify_vm_stack
    verify_vm_stack(exe,next(script_chunks(after))[2]-6)
    result={'version':'0.1.41','status':'PASS','discs':results,'native_VM_stack_alignment_and_push_pop':'PASS including intentional unaligned negative control','limits':'Native caption lifetime, pixels, input and peak resource checks are separate. No physical-console claim.'};out=ROOT/'work/source/timed41-static-v1/checks.json';print(json.dumps({'output':str(out),**result},indent=2),flush=True)
    if a.write:assert not out.exists();out.parent.mkdir(parents=True);out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
