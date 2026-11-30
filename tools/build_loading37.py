"""Overlay five ImageGen captions and the title footer onto verified build36."""
import argparse,json,math
from pathlib import Path
from build import update_disc
from build_ui33 import get,digest
from disc import file_table
from formats import members,unpack
from title import patch_archives_members
from loading_art37 import ROOT,DEST,NAMES,sha
import font_art34,title_refresh33
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline-dir',type=Path,default=ROOT/'work/output');p.add_argument('--write',action='store_true');a=p.parse_args()
 review=json.loads((ROOT/'docs/reviews/v0.1.36.json').read_text());sources={n:a.baseline_dir/f'Eberouge (En) v0.1.36 (Disc {n}).bin' for n in (1,2)}
 for row in review['validation']['image_checksums']:assert digest(sources[row['disc']])==row['patched_sha256']
 original=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();m=next(m for m in members(original) if m.name=='T_DES._TI')
 replacements={n:(DEST/'selected-v2'/(n.split('.')[0]+'.tim')).read_bytes() for n in NAMES}
 art=json.loads((DEST/'conversion.json').read_text());assert [r['member'] for r in art['assets']]==NAMES
 for r in art['assets']:assert sha(replacements[r['member']])==r['tim_sha256']
 replacements['T_DES._TI']=font_art34.scope(title_refresh33)['background'](unpack(original[m.offset:m.offset+m.size]),'0.1.37')
 bg=get(sources[1],'PICBG.ARC');newbg=patch_archives_members(bg,{n:lambda _,v=v:v for n,v in replacements.items()})
 before=list(members(bg));after=list(members(newbg));assert [m.name for m in before]==[m.name for m in after]
 changed=[]
 for x,y in zip(before,after):
  old=bg[x.offset:x.offset+x.size];new=newbg[y.offset:y.offset+y.size]
  if x.name in replacements:assert unpack(new)==replacements[x.name];changed.append(x.name)
  else:assert old==new
 report={'version':'0.1.37','base':'Delivered0.1.36','scope':'Five loading/disc-change caption TIMs plus title footer only. Executable, scripts, gameplay, movies and audio unchanged.','changed_members':changed,'art':art,'discs':[]}
 print(json.dumps({k:v for k,v in report.items() if k not in ('art','discs')},indent=2),flush=True)
 if not a.write:return
 assert not a.output.exists();a.output.mkdir(parents=True)
 for n,source in sources.items():
  assert get(source,'PICBG.ARC')==bg
  target=a.output/f'Eberouge (En) v0.1.37 (Disc {n}).bin';update_disc(source,target,{'PICBG.ARC':newbg});assert get(target,'PICBG.ARC')==newbg
  kept=[]
  with source.open('rb') as sf,target.open('rb') as tf:
   bt={r['path']:r for r in file_table(sf)};at={r['path']:r for r in file_table(tf)};assert bt.keys()==at.keys()
   for path,row in bt.items():
    if path=='PICBG.ARC':continue
    assert row==at[path];size=math.ceil(row['size']/2048)*2352;sf.seek(row['lba']*2352);tf.seek(row['lba']*2352)
    for offset in range(0,size,1048576):
     count=min(1048576,size-offset);assert sf.read(count)==tf.read(count),path
    kept.append(path)
  target.with_suffix('.cue').write_text(f'FILE "{target.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
  report['discs'].append({'disc':n,'image':target.name,'sha256':digest(target),'all_other_files_raw_exact':kept})
  (a.output/'loading-build.json').write_text(json.dumps(report,indent=2)+'\n');print('Disc',n,'readback and unchanged other files PASS',flush=True)
if __name__=='__main__':main()
