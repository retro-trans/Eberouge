"""Keep cropped local ASR checks as evidence; never approve or insert subtitles."""
import argparse, hashlib, json, os, sysconfig, time, wave
from pathlib import Path
from movie_transcribe import ROOT, AUDIO, MODELS

CHECKS = [('XOPA', 69, 79), ('OPB', 0, 32), ('OPB', 122, 145.49),
          ('REND', 5, 14), ('REND', 19, 27), ('XEND', 85, 94)]

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--write', action='store_true')
    p.add_argument('--models',nargs='+',choices=list(MODELS),default=['large-v3','large-v2'])
    p.add_argument('--tag',default='v1')
    a = p.parse_args()
    assert a.tag.replace('-','').isalnum()
    output = ROOT / ('work/source/movie-subtitles/targeted-asr-'+a.tag)
    print(json.dumps(dict(output=str(output), checks=CHECKS,
        models=a.models, status='Unapproved cropped ASR evidence only'), indent=2), flush=True)
    if not a.write:
        return
    assert not output.exists()
    output.mkdir(parents=True)
    crops = []
    for name, start, end in CHECKS:
        source = AUDIO / (name + '.wav')
        with wave.open(str(source), 'rb') as w:
            rate = w.getframerate()
            params = w.getparams()
            w.setpos(round(start * rate))
            pcm = w.readframes(round((end-start) * rate))
        target = output / f'{name}-{start:g}-{end:g}.wav'
        with wave.open(str(target), 'wb') as w:
            w.setparams(params)
            w.writeframes(pcm)
        crops.append(dict(clip=name,start=start,end=end,path=str(target),
            original_audio_sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    dirs = sorted({x.parent for x in (Path(sysconfig.get_paths()['purelib'])/'nvidia').glob('*/bin/*.dll')})
    handles = [os.add_dll_directory(str(x)) for x in dirs]
    os.environ['PATH'] = os.pathsep.join(map(str, dirs)) + os.pathsep + os.environ.get('PATH','')
    from faster_whisper import WhisperModel
    for name in a.models:
        modelpath = Path.home()/'.cache/huggingface/hub'/('models--Systran--faster-whisper-'+name)/'snapshots'/MODELS[name]
        model = WhisperModel(str(modelpath),device='cuda',compute_type='int8_float16',local_files_only=True)
        rows = []
        for crop in crops:
            segments, _ = model.transcribe(crop['path'],language='ja',beam_size=8,
                condition_on_previous_text=False,word_timestamps=True,temperature=0, vad_filter=False)
            rows.append(dict(**crop,segments=[dict(start=s.start+crop['start'],end=s.end+crop['start'],
                text=s.text,logprob=s.avg_logprob,no_speech_prob=s.no_speech_prob,
                words=[dict(start=w.start+crop['start'],end=w.end+crop['start'],word=w.word,probability=w.probability) for w in s.words or []]) for s in segments]))
            print(name, crop['clip'], crop['start'], 'complete',flush=True)
        (output/(name+'.json')).write_text(json.dumps(dict(model=name,revision=MODELS[name],checks=rows),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        del model

if __name__ == '__main__':
    main()
