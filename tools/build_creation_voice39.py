"""Caption the five creation instructions using existing native background bands."""
import argparse,hashlib,json,math,struct
from pathlib import Path
from PIL import ImageDraw,ImageFont
from build_ui33 import get,digest
from build import update_disc
from formats import members,unpack,pack,replace_members
from build_readability38 import compact
from disc import file_table
from tim import parse,to_image
import creation,fusion_font,font_art34,title_refresh33
ROOT=Path(__file__).resolve().parents[1]
FIELDS={'OPNAMEA._TI':('v11711','Surname'),'OPNAMEB._TI':('v11712','Given name'),'OPNAMEC._TI':('v11713','Nickname'),'OPBIRTH._TI':('v11710','Birthday'),'OPDECIDE._TI':('v11714','Confirmation')}
def caption(raw,voice,title,text):
 font=ImageFont.truetype(str(ROOT/'tools/fonts/noto-sans/NotoSans-SemiBold.ttf'),12);assert font.getlength(text)<=300
 rect=(90,136,230,164) if voice=='v11714' else (0,0,320,36)
 def edit(im):
  d=ImageDraw.Draw(im)
  if voice=='v11714':
   d.rounded_rectangle((90,136,229,163),radius=3,fill=(14,18,37),outline=(105,88,118));d.text((160,145),text,font=font,fill=(255,249,234),anchor='mt',stroke_width=1,stroke_fill=(0,0,0))
  else:
   d.rectangle((0,0,319,35),fill=(14,18,37));d.line((0,35,319,35),fill=(105,88,118));d.text((160,3),title,font=fusion_font.native(12),fill=(239,181,211),anchor='mt');d.text((160,20),text,font=font,fill=(255,249,234),anchor='mt',stroke_width=1,stroke_fill=(0,0,0))
 revised=creation._background(raw,edit);a=parse(raw,0);b=parse(revised,0);assert a['w']==b['w']==320 and a['h']==b['h']==224 and a['bpp']==b['bpp']==16 and raw[:a['data_off']]==revised[:b['data_off']]
 changed=0
 for y in range(224):
  for x in range(320):
   at=a['data_off']+(y*320+x)*2
   if raw[at:at+2]!=revised[at:at+2]:assert rect[0]<=x<rect[2] and rect[1]<=y<rect[3];changed+=1
   assert raw[at+1]&128==revised[at+1]&128
 return revised,{'voice':voice,'title':title,'english':text,'caption_rectangle':rect,'font':'Noto Sans SemiBold12','caption_width':round(font.getlength(text),3),'changed_pixels':changed,'all_other_pixels_and_STP_exact':True}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=ROOT/'work/source/creation-voice39-candidate-v2';review=json.loads((ROOT/'docs/reviews/v0.1.38.json').read_text());images={d:ROOT/f'work/output/Eberouge (En) v0.1.38 (Disc {d}).bin' for d in (1,2)}
 for r in review['validation']['image_checksums']:assert digest(images[r['disc']])==r['patched_sha256']
 language=ROOT/'work/source/creation-voice39/language-review.json';assert language.exists();text=json.loads((ROOT/'work/translation/en/ui/creation-voice39.en.json').read_text());old=get(images[1],'PICBG.ARC');edits={};layouts=[];previews=[]
 for m in members(old):
  if m.name in FIELDS:
   voice,title=FIELDS[m.name];raw,layout=caption(unpack(old[m.offset:m.offset+m.size]),voice,title,text[voice]);edits[m.name]=pack(raw,old[m.offset+4:m.offset+8]);layouts.append({'resource':m.name,**layout});previews.append((m.name,raw))
  elif m.name=='T_DES._TI':
   raw=font_art34.scope(title_refresh33)['background'](title_refresh33.source('PICBG.ARC','T_DES._TI'),'0.1.39');edits[m.name]=pack(raw,old[m.offset+4:m.offset+8])
 revised=replace_members(old,edits)
 if len(revised)>len(old):revised=compact(old,edits)
 assert len(revised)==len(old),'Caption archive must fit existing extent';report={'version':'0.1.39','base':'Verified delivered0.1.38','layouts':layouts,'changed_members':sorted(edits),'executable_scripts_voice_movies_and_other_archives_exact':True,'discs':[]}
 print(json.dumps({'output':str(out),'layouts':layouts,'changed_members':sorted(edits),'archive_bytes':len(revised),'scope':'Persistent full voice captions in existing entry-screen bands. No input waits, runtime code, voice, script or memory allocation changes.'},indent=2),flush=True)
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True);preview=ROOT/'work/ui/creation-voice39-v2';assert not preview.exists();preview.mkdir(parents=True)
 for name,raw in previews:to_image(parse(raw,0)).resize((960,672)).save(preview/(name+'.png'))
 (preview/'layout.json').write_text(json.dumps(layouts,indent=2)+'\n')
 for disc,src in images.items():
  assert get(src,'PICBG.ARC')==old;dest=out/f'Eberouge (En) v0.1.39 (Disc {disc}).bin';update_disc(src,dest,{'PICBG.ARC':revised});assert get(dest,'PICBG.ARC')==revised
  with src.open('rb') as before,dest.open('rb') as after:
   table=file_table(before);assert table==file_table(after);r=next(r for r in table if r['path']=='PICBG.ARC');lo=r['lba']*2352;hi=lo+math.ceil(r['size']/2048)*2352;before.seek(0);after.seek(0);offset=0
   while True:
    b=before.read(2352);n=after.read(2352)
    if not b:assert not n;break
    if not lo<=offset<hi:assert b==n,offset
    offset+=2352
  assert src.stat().st_size==dest.stat().st_size;dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii');report['discs'].append({'disc':disc,'sha256':digest(dest),'image':dest.name,'bytes':dest.stat().st_size,'all_other_raw_sectors_exact':True,'ISO_table_unchanged':True});print('Disc',disc,'unchanged raw files/ISO bounds PASS',flush=True)
 (out/'creation-voice-build.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
