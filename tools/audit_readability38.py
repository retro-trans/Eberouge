"""Independently compare source-call boundaries, wording and frozen disc layout."""
import argparse,json,struct,hashlib
from pathlib import Path
from bisect import bisect_right
from build_ui33 import get
from formats import members,unpack,script_chunks
from extract_text import literals
from build import function_refs,load_english
from readability_scripts38 import DAYS,PRINT
from vwf import dialogue_pair
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def unpacked(arc):return {m.name:unpack(arc[m.offset:m.offset+m.size]) for m in members(arc)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 old=ROOT/'work/output/Eberouge (En) v0.1.37 (Disc 1).bin';new=ROOT/'work/source/readability38-candidate-v5/Eberouge (En) v0.1.38 (Disc 1).bin'
 before=unpacked(get(old,'SCRIPT.ARC'));after=unpacked(get(new,'SCRIPT.ARC'));assert before.keys()==after.keys()
 english=load_english(ROOT/'work/translation/en');operands=0;changed=0;protected=0;codes=0
 for name,b in before.items():
  n=after[name];src=ROOT/'work/source/scripts'/name
  if not src.exists():assert b==n;continue
  raw=src.read_bytes();ch=list(script_chunks(raw));base=ch[0][1]+6;source_end=ch[0][1]+ch[0][2]
  bp=bytearray(b[:source_end]);np=bytearray(n[:source_end]);bp[4:8]=np[4:8]=bytes(4);bp[ch[0][1]-4:ch[0][1]]=np[ch[0][1]-4:ch[0][1]]=bytes(4)
  funcs=function_refs(raw,ch);offsets=sorted(funcs);program=Path(name).stem
  for lit in literals(raw):
   bp[lit.fixup:lit.fixup+4]=np[lit.fixup:lit.fixup+4]=bytes(4)
   def value(data):
    pos=base+struct.unpack_from('<I',data,lit.fixup)[0];return data[pos:data.index(0,pos)]
   prior=value(b);value_new=value(n);key=f'{program}:{lit.offset:05X}';text=english.get(program,{}).get(key);i=bisect_right(offsets,lit.offset);fn=funcs[offsets[i]] if i<len(offsets) else ''
   if key=='COMRUN:00C06':assert value_new==''.join(d.ljust(9) for d in DAYS).encode()
   elif text and fn in PRINT|{'select'}:
    # Only line-boundary whitespace and literal-percent encoding may differ.
    decoded=value_new.replace(dialogue_pair('%'),b'%').decode('ascii')
    assert decoded.replace('\n',' ')==text,(key,fn)
    operands+=1
   else:assert value_new==prior,key;protected+=1
  if program=='COMRUN':
   needle=bytes.fromhex('350002000000280029020000002903000000');at=b.index(needle);expected=bytes.fromhex('350009000000280029090000002903000000');assert n[at:at+len(expected)]==expected
   bp[at:at+len(needle)]=np[at:at+len(needle)]=bytes(len(needle))
  assert bp==np,('Source CODE instructions changed',name)
  bend=list(script_chunks(b))[0];nend=list(script_chunks(n))[0];assert b[bend[1]+bend[2]:]==n[nend[1]+nend[2]:],name
  changed+=b!=n;codes+=1
 # Independently allow only the specified bitmap resources in each archive.
 artwork={}
 for archive,allowed in [('PICWI.ARC',{'TAROT'+d+'._TI' for d in ['MO','TU','WE','TH','FR','SA']}),('PICCH.ARC',{f'SB{i:04d}._TI' for i in range(1,17)}),('PICBG.ARC',{'T_DES._TI'})]:
  ba=unpacked(get(old,archive));na=unpacked(get(new,archive));assert ba.keys()==na.keys();changes={k for k in ba if ba[k]!=na[k]};assert changes==allowed,(archive,changes)
  from tim import parse
  for k in changes:
   bt=parse(ba[k],0);nt=parse(na[k],0)
   for field in ['w','h','bpp','data_off']:assert bt[field]==nt[field],(k,field)
   assert ba[k][:bt['data_off']]==na[k][:nt['data_off']],k
  artwork[archive]=sorted(changes)
 from disc import file_table
 layout=[]
 for disc in (1,2):
  bpath=ROOT/f'work/output/Eberouge (En) v0.1.37 (Disc {disc}).bin';npath=ROOT/f'work/source/readability38-candidate-v5/Eberouge (En) v0.1.38 (Disc {disc}).bin'
  with bpath.open('rb') as bf,npath.open('rb') as nf:assert file_table(bf)==file_table(nf)
  assert bpath.stat().st_size==npath.stat().st_size
  layout.append({'disc':disc,'bytes':npath.stat().st_size,'sha256':sha(npath),'ISO_table_byte_values_unchanged':True})
 report={'version':'0.1.38','status':'PASS','source_instruction_prefixes':codes,'scripts_reflowed':changed,'full_wording_operands':operands,'protected_operands_exact':protected,'artwork_changes':artwork,'discs':layout,'limits':'Source call/operand and static bitmap geometry proof. Native scheduling and visual evidence are separate.'}
 print(json.dumps(report,indent=2),flush=True)
 if a.write:
  out=ROOT/'work/source/readability38-static-v4';assert not out.exists();out.mkdir(parents=True);(out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
