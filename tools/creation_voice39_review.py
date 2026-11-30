"""Freeze the five source-bound entry instructions after three language passes."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();source=ROOT/'work/source/creation-voice39/asr-v1';models={k:json.loads((source/(k+'.working.json')).read_text(encoding='utf-8')) for k in ('large-v3','large-v2','kotoba-v2')};text=json.loads((ROOT/'work/translation/en/ui/creation-voice39.en.json').read_text());records=[]
 for voice,english in text.items():
  readings={k:''.join(s['text'] for r in v['clips'] if r['voice']==voice for s in r['segments']) for k,v in models.items()};assert all(readings.values());hashes={r['audio_sha256'] for v in models.values() for r in v['clips'] if r['voice']==voice};assert len(hashes)==1
  records.append({'voice':voice,'english':english,'audio_sha256':hashes.pop(),'source_readings':readings})
 print(json.dumps({'entries':5,'output':'work/source/creation-voice39/language-review.json','English':text,'scope':'Accuracy, editorial and proofreading review; local ASR/context evidence, direct audition not claimed.'},indent=2),flush=True)
 if not a.write:return
 out=ROOT/'work/source/creation-voice39/language-review.json';assert not out.exists()
 report={'version':'0.1.39','rows_examined':7,'rows_subtitled':5,'entries':records,'accuracy':'All three recognizers and source BEGIN call sequence examined. Name follows surname, so name means given name here. Aisho is nickname. Birthday explicitly requests month and day, without a year. Confirmation refers to the complete entered details. All polite instructions retain Please; confirmation retains its natural English question.','editorial':'Full spoken wording first, then measured against the available caption band. Short field titles identify context; separate complete captions carry the instructions. No abbreviations or omitted instructions.','proofreading':'Five complete captions checked for spelling, punctuation, polite tone and glossary/UI terminology; given name/surname/nickname remain consistent with existing fields.','excluded_context':{'v11715':'Personality-questionnaire preamble, a separate screen after confirmation; not an entry-field instruction.','v11716':'Story handoff before the next movie, outside the requested information-entry screens.'},'limits':'Three local recognizers and original script/field context; no direct audio audition claimed. Native layout/control verification follows.'}
 out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
