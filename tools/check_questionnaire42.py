"""Independent42 archive/source-flow, VM alignment and CD parity checks."""
import argparse, hashlib, json, struct
from pathlib import Path
from build_ui33 import get
from formats import members, unpack, script_chunks
from build import function_refs
from extract_text import literals
from tim import parse
from cdsector import self_test
ROOT=Path(__file__).resolve().parents[1]
def index(a):return {m.name:m for m in members(a)}
def blob(a,m):return a[m.offset:m.offset+m.size]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();folder=ROOT/'work/source/questionnaire42-candidate-v1';report=json.loads((folder/'questionnaire-build.json').read_text());results=[]
    for d in (1,2):
        old=ROOT/f'work/output/Eberouge (En) v0.1.41 (Disc {d}).bin';new=folder/f'Eberouge (En) v0.1.42 (Disc {d}).bin';bc=get(old,'PICCH.ARC');nc=get(new,'PICCH.ARC');bi=index(bc);ni=index(nc);assert len(ni)==len(bi)+3==1923 and list(ni)==sorted(ni)
        for name,m in bi.items():assert blob(bc,m)==blob(nc,ni[name]),name
        assert set(ni)-set(bi)=={'VC4201._TI','VC4201K._TI','VC4201M._TI'}
        for suffix,geometry in [('',(248,224,8)),('K',(24,48,8)),('M',(8,16,8))]:
            t=parse(unpack(blob(nc,ni['VC4201'+suffix+'._TI'])),0);assert (t['w'],t['h'],t['bpp'])==geometry
            if suffix:assert not any(t['data'])
            else:
                for y in range(224):
                    for x in range(248):
                        if not(4<=x<244 and 28<=y<70):assert t['data'][y*248+x]==0
        bg=get(old,'PICBG.ARC');ng=get(new,'PICBG.ARC');bgi=index(bg);ngi=index(ng);assert bgi.keys()==ngi.keys()
        for name,m in bgi.items():
            if name!='T_DES._TI':assert blob(bg,m)==blob(ng,ngi[name]),name;continue
            before=unpack(blob(bg,m));after=unpack(blob(ng,ngi[name]));bt=parse(before,0);nt=parse(after,0);assert before[:bt['data_off']]==after[:nt['data_off']]
            for y in range(224):
                for x in range(320):
                    at=bt['data_off']+2*(y*320+x);assert before[at+1]&128==after[at+1]&128
                    if not(260<=x<320 and 200<=y<224):assert before[at:at+2]==after[at:at+2]
        bs=get(old,'SCRIPT.ARC');ns=get(new,'SCRIPT.ARC');bsi=index(bs);nsi=index(ns);assert bsi.keys()==nsi.keys()
        for name,m in bsi.items():
            if name!='CMAKE._SP':assert blob(bs,m)==blob(ns,nsi[name]),name
        before=unpack(blob(bs,bsi['CMAKE._SP']));after=unpack(blob(ns,nsi['CMAKE._SP']));_,start,size=next(script_chunks(before));base=start+6;end=start+size;sites={0x5e,0x9e};allowed=set(range(4,8))|set(range(12,16))|{p for ref in sites for p in range(ref-1,ref+4)}
        assert all(i in allowed or before[i]==after[i] for i in range(end));bf=function_refs(before,list(script_chunks(before)));nf=function_refs(after,list(script_chunks(after)));assert len(nf)==len(bf)+2 and all(nf.get(ref)==fn for ref,fn in bf.items() if ref not in sites);assert nf[0x87]=='playvoice'
        original=(ROOT/'work/source/scripts/CMAKE._SP').read_bytes();operands=0
        for lit in literals(original):
            def text(data):
                off=base+struct.unpack_from('<I',data,lit.fixup)[0];return data[off:data.index(0,off)]
            assert text(before)==text(after);operands+=1
            if lit.offset==0x6a:assert text(after)==b'v11715'
        def variables(data):return {k:data[p:p+s] for k,p,s in script_chunks(data) if k in [b'NVAR',b'SVAR']}
        assert variables(before)==variables(after)
        exe=get(new,f'SLPS_008.4{d+3}');assert exe==get(old,f'SLPS_008.4{d+3}')
        r={'disc':d,'original_character_payloads_exact':len(bi),'new_caption_records':3,'only_CMAKE_and_title_changed_besides_added_caption':True,'existing_script_literal_values_exact':operands,'question_answer_scoring_code_original_RNG_operands_and_branch_addresses_retained':True,'BEGIN_and_five_existing_caption_resources_exact41':True,'executable_exact41':True,'changed_raw_sectors':len(report['discs'][d-1]['changed_sectors'])}
        if a.write:assert self_test(new,report['discs'][d-1]['changed_sectors'])==r['changed_raw_sectors'];r['EDC_ECC']='PASS'
        results.append(r)
    from verify import verify_vm_stack
    verify_vm_stack(exe,next(script_chunks(after))[2]-6)
    out=ROOT/'work/source/questionnaire42-static-v1/checks.json';result={'version':'0.1.42','status':'PASS','discs':results,'native_VM_stack_alignment_and_push_pop':'PASS, including unaligned negative control','limits':'Native visibility/expiry/first-question and physical hardware are separate checks.'};print(json.dumps({'output':str(out),**result},indent=2),flush=True)
    if a.write:assert not out.exists();out.parent.mkdir(parents=True);out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
