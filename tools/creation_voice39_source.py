"""Extract only the original character-entry voice prompts as local review evidence."""
import argparse,collections,hashlib,json,struct,subprocess,wave
from pathlib import Path
from disc import file_table
ROOT=Path(__file__).resolve().parents[1]
VOICES={11711:'surname',11712:'given-name',11713:'nickname',11710:'birthday',11714:'confirmation',11715:'adjacent-prompt',11716:'creation-handoff'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();out=ROOT/'work/source/creation-voice39/audio-v1';rows=[];blobs={}
 for disc in (1,2):
  table=(ROOT/f'work/source/d{disc}/VOICE/VOICE{disc}.TBL').read_bytes();assert table[:4]==b'VTBL';count=struct.unpack_from('<I',table,4)[0];assert len(table)==8+12*count
  by_id={struct.unpack_from('<H',table,o)[0]:(o,struct.unpack_from('<HHII',table,o)) for o in range(8,len(table),12)}
  with (ROOT/f'Eberouge (Japan) (Disc {disc}).bin').open('rb') as f:
   xa=next(r for r in file_table(f) if r['path']==f'VOICE/VOICE{disc}.XAM')
   for number,role in VOICES.items():
    if number not in by_id:
     rows.append({'disc':disc,'voice':f'v{number}','role':role,'absent':True});continue
    off,(key,channel,start,span)=by_id[number];assert start%32==channel and span%32==0;f.seek((xa['lba']+start)*2352);raw=f.read(span*2352);selected=[raw[i*2352:(i+1)*2352] for i in range(span) if raw[i*2352+17]==channel and raw[i*2352+18]&4];assert len(selected)==span//32;blob=b''.join(selected)
    rows.append({'disc':disc,'voice':f'v{number}','role':role,'table_record':table[off:off+12].hex(),'selected_sectors':len(selected),'XA_sha256':hashlib.sha256(blob).hexdigest(),'ADPCM_sha256':hashlib.sha256(b''.join(s[24:2328] for s in selected)).hexdigest()})
    if disc==1:blobs[f'v{number}']=blob
 assert len(blobs)==len(VOICES)
 print(json.dumps({'output':str(out),'clips':list(VOICES.values()),'records':rows,'scope':'Original Disc1 XA packets only; record absent Disc2 prompts without fabricating audio. Local evidence, no game edits.'},indent=2),flush=True)
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True)
 for name,blob in blobs.items():
  src=out/(name+'.xa');dst=out/(name+'.wav');src.write_bytes(blob);subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-f','psxstr','-i',str(src),'-map','0:a:0','-c:a','pcm_s16le',str(dst)],check=True)
  with wave.open(str(dst),'rb') as w:seconds=w.getnframes()/w.getframerate()
  record=next(r for r in rows if r['disc']==1 and r['voice']==name);record.update(wav=dst.name,seconds=seconds,WAV_sha256=hashlib.sha256(dst.read_bytes()).hexdigest())
 (out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()
