"""Copy ImageGen edits and convert caption bands to source-locked native TIMs."""
import argparse,json,shutil,struct
from pathlib import Path
from PIL import Image
from loading_art37 import ROOT,DEST,NAMES,sha
from formats import members,unpack
from tim import parse,to_image,rgb
FILES={
 'DRANOI':'E:/Projects/Eberouge/work/ui/loading-card-imagegen-v1/DRANOI-english-imagegen-v1.png',
 'HOLDEN1':'C:/Users/Binh/.codex/generated_images/01a21aeb-c884-7572-881c-63f9a525a8f9/exec-26dfb566-f5ed-474f-8bb7-06317a77715b.png',
 'HOLDEN2':'C:/Users/Binh/.codex/generated_images/01a21aeb-c884-7572-881c-63f9a525a8f9/exec-9343394e-92dd-4157-a6e1-2712b9316450.png',
 'HOLDEN3':'C:/Users/Binh/.codex/generated_images/01a21aeb-c884-7572-881c-63f9a525a8f9/exec-0084db3d-542e-4b24-87f9-a9b1b26d4284.png',
 'RABISIT':'C:/Users/Binh/.codex/generated_images/01a21aeb-c884-7572-881c-63f9a525a8f9/exec-94613cc1-2109-4109-8c89-8017b8686017.png'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 arc=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();rows=[];out=[]
 for name in NAMES:
  stem=name.split('.')[0];m=next(m for m in members(arc) if m.name==name);raw=unpack(arc[m.offset:m.offset+m.size]);t=parse(raw,0)
  src=Path(FILES[stem]);im=Image.open(src).convert('RGB');assert abs(im.width/im.height-320/224)<0.002
  native=im.resize((320,224),Image.Resampling.LANCZOS if hasattr(Image,'Resampling') else Image.LANCZOS)
  top,bottom=(154,207) if stem=='RABISIT' else (170,224)
  patched=bytearray(raw);count=0
  for y in range(top,bottom):
   for x in range(320):
    at=t['data_off']+2*(y*320+x);old=struct.unpack_from('<H',raw,at)[0]
    alpha=min(1,(y-top)/3,(bottom-1-y)/6)
    r,g,b=[round(v*alpha+s*(1-alpha)) for v,s in zip(native.getpixel((x,y)),rgb(old))]
    value=(old&0x8000)|((r*31+127)//255)|(((g*31+127)//255)<<5)|(((b*31+127)//255)<<10)
    # A zero RGB word is transparent on PS1; retain opaque-black semantics.
    if value==0 and old!=0:value=0x8000 if old&0x8000 else 1
    struct.pack_into('<H',patched,at,value);count+=value!=old
  assert patched[:t['data_off']]==raw[:t['data_off']]
  assert patched[t['data_off']:t['data_off']+top*640]==raw[t['data_off']:t['data_off']+top*640]
  assert patched[t['data_off']+bottom*640:]==raw[t['data_off']+bottom*640:]
  assert all(((x^y)&0x8000)==0 for x,y in zip(struct.unpack('<71680H',raw[20:]),struct.unpack('<71680H',patched[20:])))
  row={'member':name,'text':'Please insert Disc '+stem[-1]+'.' if stem in ('HOLDEN1','HOLDEN2') else 'Just a moment!',
   'caption_roi':[0,top,320,bottom],'edge_feather_rows':[3,6],'changed_pixels':count,'outside_roi_source_exact':True,'tim_header_exact':True,'stp_flags_exact':True,
   'generated_source':str(src),'generated_size':list(im.size),'generated_sha256':sha(src.read_bytes()),'tim_sha256':sha(patched),'original_tim_sha256':sha(raw)}
  rows.append(row);out.append((stem,src,bytes(patched)))
 print(json.dumps({'version':'0.1.37','method':'Built-in ImageGen edit; downsample to native RGB555 caption band, original source pixels elsewhere.','assets':rows},indent=2))
 if not a.write:return
 target=DEST/'selected-v2';assert not target.exists();target.mkdir()
 for stem,src,raw in out:
  shutil.copyfile(src,target/(stem+'-imagegen.png'));(target/(stem+'.tim')).write_bytes(raw)
  pic=to_image(parse(raw,0));pic.save(target/(stem+'-native.png'));pic.resize((960,672),Image.NEAREST).save(target/(stem+'-preview.png'))
 report={'version':'0.1.37','mode':'Built-in image_gen edit','assets':rows}
 (DEST/'conversion.json').write_text(json.dumps(report,indent=2)+'\n')
 shutil.copyfile(ROOT/'work/ui/loading-card-imagegen-v1/generation-prompt.txt',DEST/'DRANOI-prompt.txt')
if __name__=='__main__':main()
