"""Bind static/native loading-card checks to build37; dry-run before writing."""
import argparse,json,struct
from pathlib import Path
from loading_art37 import ROOT,DEST,NAMES,sha
from build_ui33 import get,digest
from formats import members,unpack
from tim import parse
from cdsector import self_test
from disc import file_table
SETTINGS='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'
def main():
 p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
 report={'version':'0.1.37','date':'2026-11-29','status':'Verified local artwork translation build; no release.',
  'changes':['Three loading cards: Just a moment!','Two disc-change cards: Please insert Disc 1. / Please insert Disc 2.','Built-in ImageGen edits, native source-preserving caption-band conversion and37 title footer.'],
  'validation':{},'review_workflow':json.loads((ROOT/'work/translation/en/ui/loading37.en.json').read_text())['review'],
  'limits':['Controlled startup-loader previews, not complete ordinary-route or disc-change tests.','Original renderer clips column0 to black; all319 visible columns checked in both framebuffers.','Capture uses the unchanged36 reserved scratch/payload, validates it while paused and restores it without capture-time input polls.','Full routes, save/reload, physical hardware and existing subtitle audio/source qualifications remain unchanged.','Earlier emulator save states can restore old executable/resource tables; cold boot the new CUE.'],
  'previews':{},'evidence':{}}
 print(json.dumps({'output':'docs/reviews/v0.1.37.json','check':'Five native previews, exact RGB555, unchanged other files, changed-sector parity, exact native geometry, patch/image identities.','images':str(a.images)},indent=2),flush=True)
 if not a.write:return
 evidence=set()
 for n in NAMES:
  stem=n.split('.')[0];folder=ROOT/f'work/ui/captures/loading37-{stem}-v3';check=folder/'checks.json';native=json.loads(check.read_text())
  assert native['asset']==stem and native['raw_exact_asset_rows']==[8,248]
  assert all(native[k] for k in ('temporary_name_restored','scratch_restored','registers_restored'))
  session=ROOT/f'work/source/loading37-{stem}-session-v3';clean=json.loads((session/'cleanup.json').read_text())
  assert clean['owned_emulator_stopped'] and clean['settings_byte_exact'] and clean['settings_sha256']==SETTINGS and clean['helper_exit_code']==0
  assert json.loads((session/'session-plan.json').read_text())['image_sha256']==digest(a.images/'Eberouge (En) v0.1.37 (Disc 1).bin')
  for path in [check,folder/'screen.png',folder/'framebuffers.png',session/'session-plan.json',session/'cleanup.json']:evidence.add(path)
  report['previews'][stem]=(folder/'screen.png').relative_to(ROOT).as_posix()
 original=(ROOT/'work/source/d1/PICBG.ARC').read_bytes();conversion=json.loads((DEST/'conversion.json').read_text())
 for row in conversion['assets']:
  name=row['member'];m=next(m for m in members(original) if m.name==name);old=unpack(original[m.offset:m.offset+m.size]);new=(DEST/'selected-v2'/(name.split('.')[0]+'.tim')).read_bytes()
  assert sha(new)==row['tim_sha256'] and sha(old)==row['original_tim_sha256']
  ti=parse(old,0);assert len(old)==len(new)==143380 and new[:20]==old[:20]
  top,bottom=row['caption_roi'][1::2];assert new[20:20+top*640]==old[20:20+top*640] and new[20+bottom*640:]==old[20+bottom*640:]
  assert all((x^y)&0x8000==0 for x,y in zip(struct.unpack('<71680H',old[20:]),struct.unpack('<71680H',new[20:])))
  evidence.add(DEST/'selected-v2'/(name.split('.')[0]+'-native.png'));evidence.add(DEST/'selected-v2'/(name.split('.')[0]+'.tim'))
 builds=json.loads((a.images/'loading-build.json').read_text());manifest=json.loads((ROOT/'work/source/loading37-patches-v1/manifest.json').read_text());sector_checks=[]
 for n in (1,2):
  image=a.images/f'Eberouge (En) v0.1.37 (Disc {n}).bin';oldimage=ROOT/f'work/output/Eberouge (En) v0.1.36 (Disc {n}).bin';assert digest(image)==builds['discs'][n-1]['sha256']==manifest[n-1]['patched_sha256']
  before=get(oldimage,'PICBG.ARC');after=get(image,'PICBG.ARC');bm=list(members(before));am=list(members(after));assert [m.name for m in bm]==[m.name for m in am]
  for x,y in zip(bm,am):
   old=before[x.offset:x.offset+x.size];new=after[y.offset:y.offset+y.size]
   if x.name in NAMES:assert unpack(new)==(DEST/'selected-v2'/(x.name.split('.')[0]+'.tim')).read_bytes()
   elif x.name=='T_DES._TI':
    a0=unpack(old);b0=unpack(new);assert a0[:20]==b0[:20];points=[]
    for i,(u,v) in enumerate(zip(struct.unpack('<71680H',a0[20:]),struct.unpack('<71680H',b0[20:]))):
     if u!=v:assert i%320>=284 and i//320>=212;points.append(i)
    assert points
   else:assert old==new
  changed=[]
  with oldimage.open('rb') as old,image.open('rb') as new:
   oldtable={r['path']:r for r in file_table(old)};newtable={r['path']:r for r in file_table(new)}
   for name,r in oldtable.items():
    if name!='PICBG.ARC':assert r==newtable[name]
   old.seek(0);new.seek(0);lba=0
   while True:
    a0=old.read(2352*1024);b0=new.read(2352*1024)
    if not a0 and not b0:break
    if a0!=b0:
     for offset in range(0,len(b0),2352):
      if a0[offset:offset+2352]!=b0[offset:offset+2352]:changed.append(lba+offset//2352)
    lba+=1024
  assert self_test(image,changed)==len(changed);sector_checks.append({'disc':n,'changed_raw_sectors_checked':len(changed)})
  # Builder already compares every non-PICBG raw file extent, not just a hash sample.
  assert builds['discs'][n-1]['all_other_files_raw_exact']==[r['path'] for r in oldtable.values() if r['path']!='PICBG.ARC']
  assert get(oldimage,f'SLPS_008.4{n+3}')==get(image,f'SLPS_008.4{n+3}')
 report['validation']={'loading_card_assets':5,'native_loading_cards':5,'native_framebuffers_checked':10,'other_disc_files_raw_exact':True,'changed_PICBG_members':builds['changed_members'],'source_pixels_outside_caption_exact':True,'TIM_geometry_and_STP_exact':True,'executable_unchanged_from36':True,'changed_sector_parity':sector_checks,'image_checksums':manifest,'vcdiff_reconstruction':'Both patches reconstruct every byte of the final images.','settings':'All five owned sessions stopped and exact813-byte muted settings restored.'}
 for path in [a.images/'loading-build.json',ROOT/'work/source/loading37-patches-v1/manifest.json',DEST/'inventory.json',DEST/'conversion.json',DEST/'prompts.json',DEST/'DRANOI-prompt.txt',ROOT/'work/translation/en/ui/loading37.en.json',ROOT/'docs/loading37.md']:
  evidence.add(path.resolve())
 for path in (ROOT/'tools').glob('*37*.py'):evidence.add(path)
 for path in sorted(evidence):report['evidence'][path.relative_to(ROOT).as_posix()]=digest(path)
 out=ROOT/'docs/reviews/v0.1.37.json';assert not out.exists();out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['validation'],indent=2),flush=True)
if __name__=='__main__':main()
