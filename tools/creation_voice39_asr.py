"""Local cached-model evidence for entry prompts; no translation approval or game edits."""
import argparse,gc,hashlib,json,os,sysconfig
from pathlib import Path
from movie_transcribe import MODELS
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();source=ROOT/'work/source/creation-voice39/audio-v1';out=ROOT/'work/source/creation-voice39/asr-v1';rows=[r for r in json.loads((source/'manifest.json').read_text()) if r['disc']==1]
 models={k:('Systran/faster-whisper-'+k,MODELS[k]) for k in ('large-v3','large-v2')};models['kotoba-v2']=('kotoba-tech/kotoba-whisper-v2.0-faster','f44edd35eaeb2274e85ac7b31fb2c6f59ff1c4bc')
 paths={k:Path.home()/'.cache/huggingface/hub'/('models--'+repo.replace('/','--'))/'snapshots'/rev for k,(repo,rev) in models.items()};assert all((v/'model.bin').exists() for v in paths.values())
 print(json.dumps({'output':str(out),'clips':[{'voice':r['voice'],'role':r['role'],'seconds':r['seconds']} for r in rows],'models':{k:str(v) for k,v in paths.items()},'scope':'Unapproved local Japanese transcription evidence; no game changes.'},indent=2),flush=True)
 if not a.write:return
 assert not out.exists();out.mkdir(parents=True);dirs=sorted({p.parent for p in (Path(sysconfig.get_paths()['purelib'])/'nvidia').glob('*/bin/*.dll')});handles=[os.add_dll_directory(str(p)) for p in dirs];os.environ['PATH']=os.pathsep.join(map(str,dirs))+os.pathsep+os.environ.get('PATH','')
 from faster_whisper import WhisperModel
 for key,path in paths.items():
  model=WhisperModel(str(path),device='cuda',compute_type='int8_float16',local_files_only=True,num_workers=1);results=[]
  for row in rows:
   wav=source/row['wav'];assert hashlib.sha256(wav.read_bytes()).hexdigest()==row['WAV_sha256'];segments,info=model.transcribe(str(wav),language='ja',beam_size=5,temperature=0,condition_on_previous_text=False,vad_filter=False,word_timestamps=key!='kotoba-v2',chunk_length=15)
   results.append({'voice':row['voice'],'role':row['role'],'audio_sha256':row['WAV_sha256'],'segments':[{'start':s.start,'end':s.end,'text':s.text,'avg_logprob':s.avg_logprob,'no_speech_prob':s.no_speech_prob} for s in segments]});print(key,row['voice'],'complete',flush=True)
  (out/(key+'.working.json')).write_text(json.dumps({'model':key,'revision':models[key][1],'status':'ASR evidence, not direct audition or approved text.','clips':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');del model;gc.collect()
if __name__=='__main__':main()
