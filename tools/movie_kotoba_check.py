"""Japanese-specialist local ASR evidence; no English or media modifications."""
import argparse,hashlib,json,os,sysconfig,time
from pathlib import Path
from movie_transcribe import ROOT,AUDIO
REPO='kotoba-tech/kotoba-whisper-v2.0-faster'
REVISION='f44edd35eaeb2274e85ac7b31fb2c6f59ff1c4bc'
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    out=ROOT/'work/source/movie-subtitles/asr-kotoba-v2'
    print(json.dumps(dict(repo=REPO,revision=REVISION,output=str(out),scope='Download pinned public model, process audio locally; unapproved ASR evidence only.'),indent=2),flush=True)
    if not a.write:return
    assert not out.exists();out.mkdir()
    from huggingface_hub import snapshot_download
    modelpath=snapshot_download(REPO,revision=REVISION,allow_patterns=['*.json','model.bin','README.md'])
    dirs=sorted({x.parent for x in (Path(sysconfig.get_paths()['purelib'])/'nvidia').glob('*/bin/*.dll')})
    handles=[os.add_dll_directory(str(x)) for x in dirs]
    os.environ['PATH']=os.pathsep.join(map(str,dirs))+os.pathsep+os.environ.get('PATH','')
    from faster_whisper import WhisperModel
    model=WhisperModel(modelpath,device='cuda',compute_type='int8_float16',local_files_only=True)
    sources=[(x.stem,x,0) for x in sorted(AUDIO.glob('*.wav'))]
    sources += [(x.stem,x,float(x.stem.split('-')[1])) for x in sorted((ROOT/'work/source/movie-subtitles/targeted-asr-v2').glob('*.wav'))]
    for name,source,offset in sources:
        started=time.monotonic()
        segments,info=model.transcribe(str(source),language='ja',chunk_length=15,condition_on_previous_text=False,
            word_timestamps=False,vad_filter=False,beam_size=5,temperature=0)
        rows=[dict(start=s.start+offset,end=s.end+offset,text=s.text,avg_logprob=s.avg_logprob,
            no_speech_prob=s.no_speech_prob,compression_ratio=s.compression_ratio) for s in segments]
        record=dict(repo=REPO,revision=REVISION,audio=str(source.relative_to(ROOT)),audio_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            source_time_offset=offset,segments=rows,status='Unapproved ASR evidence; no audio audition claimed.')
        (out/(name+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(name,len(rows),'segments',round(time.monotonic()-started,1),'seconds',flush=True)
if __name__=='__main__':main()
