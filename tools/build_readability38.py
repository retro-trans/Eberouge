"""Build38 in existing disc extents, compacting archive directory offsets."""
import argparse,json,struct,math
from pathlib import Path
from build_ui33 import get,digest
from build import update_disc
from formats import members,unpack,pack
from disc import file_table
from tim import parse,to_image
from ui_art38 import weekday,introduction,DAYS
from intro_layer import cues
import font_art34,title_refresh33
ROOT=Path(__file__).resolve().parents[1]
def compact(old,changes):
 rows=list(members(old));table_end=(8+28*len(rows)+2047)&~2047;out=bytearray(old[:table_end]);out[8+28*len(rows):]=bytes(table_end-8-28*len(rows))
 for m in rows:
  blob=changes.get(m.name,old[m.offset:m.offset+m.size]);offset=(len(out)+2047)&~2047;out+=bytes(offset-len(out));out+=blob;out+=bytes(-len(out)%2048)
  struct.pack_into('<I',out,m.table_offset+16,len(blob));struct.pack_into('<I',out,m.table_offset+24,offset)
 assert len(out)<=len(old),('Archive exceeds prior extent',len(out),len(old))
 out+=bytes(len(old)-len(out));result=bytes(out);new=list(members(result));assert [m.name for m in rows]==[m.name for m in new]
 for x,y in zip(rows,new):assert result[y.offset:y.offset+y.size]==changes.get(x.name,old[x.offset:x.offset+x.size])
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
 oldreview=json.loads((ROOT/'docs/reviews/v0.1.37.json').read_text());images={n:ROOT/f'work/output/Eberouge (En) v0.1.37 (Disc {n}).bin' for n in (1,2)}
 for r in oldreview['validation']['image_checksums']:assert digest(images[r['disc']])==r['patched_sha256']
 wi=get(images[1],'PICWI.ARC');edits={};art=[]
 for m in members(wi):
  if m.name in DAYS:
   raw=weekday(unpack(wi[m.offset:m.offset+m.size]),m.name);edits[m.name]=pack(raw,wi[m.offset+4:m.offset+8]);art.append((m.name,raw))
 windows=compact(wi,edits)
 ch=get(images[1],'PICCH.ARC');edits={};intro=[];index={m.name:m for m in members(ch)}
 for n,r in enumerate(cues(),1):
  name=f'SB{n:04d}._TI';m=index[name];raw,lines=introduction(unpack(ch[m.offset:m.offset+m.size]),r['english']);edits[name]=pack(raw,ch[m.offset+4:m.offset+8]);art.append((name,raw));intro.append({'resource':name,'text':r['english'],'lines':lines})
 portraits=compact(ch,edits)
 bg=get(images[1],'PICBG.ARC');m=next(m for m in members(bg) if m.name=='T_DES._TI');original=title_refresh33.source('PICBG.ARC','T_DES._TI');title=font_art34.scope(title_refresh33)['background'](original,'0.1.38');backgrounds=compact(bg,{'T_DES._TI':pack(title,bg[m.offset+4:m.offset+8])})
 scripts=(ROOT/'work/source/readability38-scripts-v2/SCRIPT.ARC').read_bytes();oldscript=get(images[1],'SCRIPT.ARC');scripts=compact(scripts,{})
 assert len(scripts)==len(oldscript)
 exe=(ROOT/'work/source/readability38-menus-v8/engine.exe').read_bytes();assert len(exe)==len(get(images[1],'SLPS_008.44'))
 movies={r['clip']:r for r in json.loads((ROOT/'work/source/movie-font38-v1/manifest.json').read_text())};assert len(movies)==11
 report={'version':'0.1.38','base':'Verified delivered37','weekday_cards':list(DAYS.values()),'intro_captions':intro,'archive_compaction':'All packed records preserved except declared edits; offsets reassigned inside unchanged ISO file extents. No disc growth.','discs':[]}
 print(json.dumps({'output':str(a.output),'version':'0.1.38','scope':'All eight readability requests: subtitle font, native literals, full weekday labels, ASCII reflow/tile composition, adaptive choice geometry, centered VWF and full status names.','archive_bytes':{'PICBG':len(backgrounds),'PICWI':len(windows),'PICCH':len(portraits),'SCRIPT':len(scripts)},'subtitled_movies':len(movies),'selected_intro_cards':len(intro)},indent=2),flush=True)
 if not a.write:return
 assert not a.output.exists();a.output.mkdir(parents=True)
 preview=ROOT/'work/ui/readability38/selected-v3';assert not preview.exists();preview.mkdir(parents=True)
 for name,raw in art:
  im=to_image(parse(raw,0));im.resize((im.width*3,im.height*3)).save(preview/(name+'.png'))
 (preview/'introduction-layout.json').write_text(json.dumps(intro,indent=2)+'\n')
 for n,source in images.items():
  for name,expected in [('PICBG.ARC',bg),('PICWI.ARC',wi),('PICCH.ARC',ch),('SCRIPT.ARC',oldscript)]:assert get(source,name)==expected
  target=a.output/f'Eberouge (En) v0.1.38 (Disc {n}).bin';updates={'PICBG.ARC':backgrounds,'PICWI.ARC':windows,'PICCH.ARC':portraits,'SCRIPT.ARC':scripts,f'SLPS_008.4{n+3}':exe};update_disc(source,target,updates)
  kept=[];movie_rows=[]
  with source.open('rb') as before,target.open('r+b') as after:
   bt={r['path']:r for r in file_table(before)};at={r['path']:r for r in file_table(after)};assert bt==at and source.stat().st_size==target.stat().st_size
   for name,row in bt.items():
    if name in updates:continue
    size=math.ceil(row['size']/2048)*2352;before.seek(row['lba']*2352);after.seek(row['lba']*2352)
    if name.endswith('.STR'):
     clip=Path(name).stem;path=ROOT/'work/source/movie-font38-v1'/clip/(clip+'.STR');data=path.read_bytes();assert len(data)==size and digest(path)==movies[clip]['sha256'];after.write(data);after.seek(row['lba']*2352);assert after.read(size)==data;movie_rows.append({'clip':clip,'sha256':movies[clip]['sha256'],'extent_unchanged':True})
    else:
     for off in range(0,size,1048576):
      span=min(1048576,size-off);assert before.read(span)==after.read(span),name
     kept.append(name)
  for name,data in updates.items():assert get(target,name)==data
  target.with_suffix('.cue').write_text(f'FILE "{target.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
  report['discs'].append({'disc':n,'image':target.name,'sha256':digest(target),'all_ISO_extents_and_disc_length_unchanged':True,'unchanged_raw_files':kept,'movies':movie_rows});(a.output/'readability-build.json').write_text(json.dumps(report,indent=2)+'\n');print('Disc',n,'native extents and all readbacks PASS',flush=True)
if __name__=='__main__':main()
