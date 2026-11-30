"""Local full-audio ASR draft for movie subtitles. Never promotes a transcript."""
import argparse,hashlib,json,time,os,sysconfig
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/'work/source/movie-subtitles/audio-original'
MODELS={'large-v3':'edaa852ec7e145841d8ffdb056a99866b5f0a478','large-v2':'f0fe81560cb8b68660e564f55dd99207059c092e','small':'536b0662742c02347bc0e980a01041f333bce120'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--model',choices=MODELS,default='large-v3');p.add_argument('--clips',nargs='*');p.add_argument('--output',type=Path);p.add_argument('--write',action='store_true');a=p.parse_args()
 modelpath=Path.home()/'.cache/huggingface/hub'/('models--Systran--faster-whisper-'+a.model)/'snapshots'/MODELS[a.model]
 assert (modelpath/'model.bin').stat().st_size>400000000
 manifest=json.loads((AUDIO/'manifest.json').read_bytes());by_name={r['clip']:r for r in manifest}
 order=a.clips or ['XOPA','OPB','OPC','OPD1','OPD2','OPD3','REND','SEND1','SEND2','SEND3','XEND']
 assert len(order)==len(set(order)) and set(order)<=by_name.keys()
 output=a.output or ROOT/'work/source/movie-subtitles'/('asr-'+a.model)
 dll_dirs=sorted({p.parent for p in (Path(sysconfig.get_paths()['purelib'])/'nvidia').glob('*/bin/*.dll')}) if os.name=='nt' else []
 plan=dict(model_path=str(modelpath),model_revision=MODELS[a.model],model_bytes=(modelpath/'model.bin').stat().st_size,
  clips=order,output=str(output),device='cuda',compute_type='int8_float16',language='ja',task='transcribe',
  vad_filter=False,condition_on_previous_text=False,word_timestamps=True,beam_size=5,cuda_dll_dirs=list(map(str,dll_dirs)),
  status='ASR draft only; speech/music classification, exact source listening, meaning, cue timing and independent review required. No production changes.')
 print(json.dumps(plan,indent=2),flush=True)
 if not a.write:return
 assert not output.exists();output.mkdir(parents=True)
 handles=[os.add_dll_directory(str(path)) for path in dll_dirs]
 if dll_dirs:os.environ['PATH']=os.pathsep.join(map(str,dll_dirs))+os.pathsep+os.environ.get('PATH','')
 from faster_whisper import WhisperModel
 model=WhisperModel(str(modelpath),device='cuda',compute_type='int8_float16',local_files_only=True,num_workers=1)
 for name in order:
  record=by_name[name];source=ROOT/record['output'];assert hashlib.sha256(source.read_bytes()).hexdigest()==record['decoded_wav_sha256']
  started=time.monotonic();segments,info=model.transcribe(str(source),language='ja',task='transcribe',beam_size=5,
   temperature=0.0,condition_on_previous_text=False,word_timestamps=True,vad_filter=False)
  rows=[]
  for s in segments:
   rows.append(dict(id=f'{name}:ASR:{len(rows)+1:04d}',start=s.start,end=s.end,text=s.text,
    avg_logprob=s.avg_logprob,no_speech_prob=s.no_speech_prob,compression_ratio=s.compression_ratio,temperature=s.temperature,
    words=[dict(start=w.start,end=w.end,word=w.word,probability=w.probability) for w in s.words or []]))
  result=dict(plan=plan,clip=name,original_str_sha256=record['source_sha256'],audio_sha256=record['decoded_wav_sha256'],
   audio_seconds=record['seconds'],model_reported_seconds=info.duration,elapsed_seconds=time.monotonic()-started,
   source_rows=len(rows),segments=rows,status='UNREVIEWED local ASR; not source-approved Japanese or English subtitles.')
  (output/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  print(name,len(rows),'draft segments;',round(result['elapsed_seconds'],1),'seconds; audio',round(record['seconds'],2),flush=True)
if __name__=='__main__':main()
