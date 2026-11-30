"""Carry source coverage forward without relabeling old font-fit findings as current."""
import argparse,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    path=ROOT/'work/output/fit-report.json';old=json.loads(path.read_text());assert old['version']=='0.1.33'
    backup=ROOT/'work/source/fit-report-v0.1.33-retained.json';assert not backup.exists()
    review=json.loads((ROOT/'docs/reviews/v0.1.34.json').read_text());assert review['validation']['native_birthday']==[12,8]
    new=dict(old);new['version']='0.1.34';new['font']='Fusion Pixel proportional Latin 2026.11.10'
    new['historical_render_checks']=new.pop('render_checks')
    new['historical_render_check_note']='Frozen0.1.30 metrics retained for provenance; these are not fresh measurements or approvals under Fusion Pixel. Broad route/timing review remains open.'
    new['render_checks']=[]
    new['scoped_font_validation']={key:review['validation'][key] for key in ['questionnaire_fields','maximum_question_field_pixels','glyph_converter_cases','date_numeric_cases','native_birthday','native_questionnaire_answer','movie_readback_samples']}
    new['remaining_font_route_review']='Complete gameplay layout/timing, physical hardware and save/reload remain unverified; see docs/reviews/v0.1.34.json.'
    print(json.dumps({'output':str(path),'preserve_old_report':str(backup),'scope':'Source counts unchanged; separate fresh scoped font checks from historical0.1.30 metrics.','scoped_font_validation':new['scoped_font_validation']},indent=2),flush=True)
    if a.write:
        shutil.copy2(path,backup);path.write_text(json.dumps(new,indent=2)+'\n')

if __name__=='__main__':main()
