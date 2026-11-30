"""Reflow English in existing relocated pools; keep source rows and VM flow."""
import argparse,json,struct
from bisect import bisect_right
from pathlib import Path
from formats import members,unpack,pack,replace_members,script_chunks
from extract_text import literals
from build import function_refs,load_english
from build_ui33 import get
from vwf import dialogue_pair
import fusion_font as fusion
ROOT=Path(__file__).resolve().parents[1]
PRINT={'message','monologue','monologue0','serifu','serifu0'}
DAYS=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
def tiles(text):
 count=0;used=0
 for c in text:
  if c=='%':count+=1;used=0;continue
  w=fusion.advance(c,12)
  if not used or used+w>16:count+=1;used=w
  else:used+=w
 return count
def wrap(text,menu=False):
 def fits(s):return fusion.width(s,10)<=152 if menu else tiles(s)<=16 and fusion.width(s,12)<=252
 if fits(text):return text
 # Replace only the selected boundary spaces; retain all wording and spaces.
 remaining=text;lines=[]
 while not fits(remaining):
  candidates=[i for i,c in enumerate(remaining) if c==' ' and i>0 and fits(remaining[:i])]
  assert candidates,('Unbreakable text',text)
  at=max(candidates);lines.append(remaining[:at]);remaining=remaining[at+1:]
 lines.append(remaining);assert ' '.join(lines)==text
 if menu:assert len(lines)<=3
 return '\n'.join(lines)
def patch(raw,source,program,english):
 chunks=list(script_chunks(raw));_,head,sz=chunks[0];base=head+6;end=head+sz;original_end=next(script_chunks(source))[1]+next(script_chunks(source))[2]
 funcs=function_refs(source,list(script_chunks(source)));offsets=sorted(funcs);edits={};changed=[];allrefs=[]
 for lit in literals(source):
  oldpos=struct.unpack_from('<I',raw,lit.fixup)[0]+base;assert base<=oldpos<end
  old=raw[oldpos:raw.index(0,oldpos,end)];key=f'{program}:{lit.offset:05X}'
  idx=bisect_right(offsets,lit.offset);fn=funcs[offsets[idx]] if idx<len(offsets) else ''
  text=english.get(key);new=old
  if text and fn in PRINT:new=b''.join(dialogue_pair(c) if c=='%' else c.encode('ascii') for c in wrap(text))
  elif text and fn=='select':new=wrap(text,True).encode('ascii')
  if program=='COMRUN' and key=='COMRUN:00C06':new=''.join(d.ljust(9) for d in DAYS).encode('ascii')
  if new!=old:edits[lit.fixup]=new;changed.append({'id':key,'function':fn,'text':text or 'Fixed-stride full weekday table','lines':new.count(b'\n')+1})
  allrefs.append((lit,oldpos,old,new))
 if not changed:return raw,[]
 # Check that the appended pool contains strings/padding only. START has
 # native intro wrappers in its appended CODE; preserve those instructions.
 covered=bytearray(end-original_end)
 for lit,pos,old,new in allrefs:
  if pos>=original_end:covered[pos-original_end:pos-original_end+len(old)+1]=b'\x01'*(len(old)+1)
 plain=all(flag or byte==0 for flag,byte in zip(covered,raw[original_end:end]))
 start=original_end if plain else end;prefix=bytearray(raw[:start]);pool=bytearray();locations={}
 for lit,pos,old,new in allrefs:
  if not plain and lit.fixup not in edits:continue
  if plain and pos<original_end and lit.fixup not in edits:continue
  if new not in locations:locations[new]=start+len(pool)-base;pool+=new+b'\0'
  struct.pack_into('<I',prefix,lit.fixup,locations[new])
 pool+=b'\0'*(-len(pool)%4);delta=start+len(pool)-end
 struct.pack_into('<I',prefix,4,len(raw)-8+delta);struct.pack_into('<I',prefix,head-4,sz+delta)
 if program=='COMRUN':
  # Original strmid(table,wday*2,2). Keep wday and control flow; widen its
  # stride and requested slice to nine fixed-width ASCII characters.
  needle=bytes.fromhex('350002000000280029020000002903000000');assert raw.count(needle)==1
  at=raw.index(needle);assert at<original_end
  replacement=bytes.fromhex('350009000000280029090000002903000000');prefix[at:at+len(needle)]=replacement
 result=bytes(prefix+pool+raw[end:]);assert list(script_chunks(result))
 for lit,pos,old,new in allrefs:
  target=struct.unpack_from('<I',result,lit.fixup)[0]+base
  assert result[target:result.index(0,target)]==new
 return result,changed
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 image=ROOT/'work/output/Eberouge (En) v0.1.37 (Disc 1).bin';arc=get(image,'SCRIPT.ARC');translations=load_english(ROOT/'work/translation/en');replacements={};rows=[];sizes=[]
 for m in members(arc):
  program=Path(m.name).stem;source=ROOT/'work/source/scripts'/m.name
  if not source.exists():continue
  packed=arc[m.offset:m.offset+m.size];raw=unpack(packed);new,changes=patch(raw,source.read_bytes(),program,translations.get(program,{}))
  if changes:replacements[m.name]=pack(new,packed[4:8]);rows+=changes;sizes.append({'script':program,'before':len(raw),'after':len(new)})
 print(json.dumps({'version':'0.1.38','scripts':len(replacements),'reflowed_operands':len(rows),'maximum_compiled_script_bytes':max(r['after'] for r in sizes),'sample':[r for r in rows if r['id'].startswith('EVSTN01:003')],'scope':'Frozen English wording and source row/call boundaries; replace only whitespace, pack dialog ASCII and full weekday lookup.'},indent=2),flush=True)
 if not a.write:return
 out=ROOT/'work/source/readability38-scripts-v2';assert not out.exists();out.mkdir(parents=True);(out/'SCRIPT.ARC').write_bytes(replace_members(arc,replacements));(out/'reflow.json').write_text(json.dumps({'rows':rows,'sizes':sizes},indent=2)+'\n')
if __name__=='__main__':main()
