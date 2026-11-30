"""Preview/extract complete original STR audio for timed subtitle transcription."""
import argparse,hashlib,json,subprocess,wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'work/source/movies'
OUTPUT=ROOT/'work/source/movie-subtitles/audio-original'
EXPECTED={'OPB','OPC','OPD1','OPD2','OPD3','REND','SEND1','SEND2','SEND3','XEND','XOPA'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 files=sorted(SOURCE.glob('*.STR'));assert {f.stem for f in files}==EXPECTED
 plan=[]
 for source in files:
  target=OUTPUT/(source.stem+'.wav')
  command=['ffmpeg','-nostdin','-v','error','-n','-f','psxstr','-i',str(source),'-map','0:a:0','-vn','-c:a','pcm_s16le',str(target)]
  plan.append(dict(clip=source.stem,source=str(source.relative_to(ROOT)),source_bytes=source.stat().st_size,
   source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),output=str(target.relative_to(ROOT)),command=command))
 print(json.dumps(dict(mode='write' if a.write else 'preview',clips=len(plan),sample=plan[0],outputs=[r['output'] for r in plan],
  scope='Decode complete original embedded audio locally; preserve original sample rate/channel count. No source/image/emulator changes.'),indent=2),flush=True)
 if not a.write:return
 assert not OUTPUT.exists();OUTPUT.mkdir(parents=True)
 for record in plan:
  result=subprocess.run(record['command'],capture_output=True,text=True)
  record['decoder_exit_code']=result.returncode;record['decoder_messages']=result.stderr
  if result.returncode:raise RuntimeError(record['clip']+': '+result.stderr)
  target=ROOT/record['output']
  with wave.open(str(target),'rb') as audio:
   record.update(sample_rate=audio.getframerate(),channels=audio.getnchannels(),samples=audio.getnframes(),
    seconds=audio.getnframes()/audio.getframerate(),sample_width=audio.getsampwidth())
  record['decoded_wav_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
  (OUTPUT/'manifest.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
  print(record['clip'],round(record['seconds'],3),'seconds,',record['sample_rate'],'Hz',flush=True)
 print('Complete original audio extracted. Transcription/translation/review still required.',flush=True)
if __name__=='__main__':main()
