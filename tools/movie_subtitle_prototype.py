"""Scratch-only native STR partial subtitle proof. Never edits an original movie."""
import argparse, hashlib, json, shutil, struct, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'work/source/movie-subtitles'
JAR=ROOT/'tools/vendor/jpsxdec-v2.1/jpsxdec_v2.1-beta/jpsxdec.jar'
OVERRIDE=ROOT/'tools/vendor/jpsxdec-v2.1/partial-ac-correction-v2/classes'
SOURCE=ROOT/'work/source/movies/XOPA.STR'
FRAME=BASE/'prototype-xopa/XOPA.STR[0][0080].png'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def run(args,log):
    command=['java','-cp',str(OVERRIDE)+';'+str(JAR),'jpsxdec.Main'] if USE_CORRECTION else ['java','-jar',str(JAR)]
    result=subprocess.run([*command,*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    log.write_text(result.stdout,encoding='utf-8')
    assert result.returncode==0, f'See {log}'
    return result.stdout

def main():
    global USE_CORRECTION
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');p.add_argument('--style',choices=['v1','crisp13'],default='v1');p.add_argument('--correct-ac',action='store_true');a=p.parse_args()
    USE_CORRECTION=a.correct_ac
    out=BASE/('partial-prototype-'+a.style+('-correct-ac' if a.correct_ac else ''))
    size,stroke=(12,1) if a.style=='v1' else (13,2)
    print(json.dumps(dict(scope='Scratch XOPA no-op then one diagnostic subtitle frame; no production integration',
        original_sha256=sha(SOURCE),frame=80,output=str(out),caption=['Subtitle layout test','Full wording stays readable.'],
        band=[16,176,288,48],font=f'Arial Bold {size}',stroke=stroke,crisp=a.style=='crisp13',correct_ac=a.correct_ac),indent=2),flush=True)
    if not a.write:return
    assert not out.exists();out.mkdir()
    original_sha=sha(SOURCE)
    scratch=out/'XOPA-test.STR';shutil.copyfile(SOURCE,scratch)
    index=out/'scratch.idx'
    run(['-f',scratch,'-x',index],out/'index.log')
    same=out/'same.png';shutil.copyfile(FRAME,same)
    noop=out/'noop.xml'
    noop.write_text(f'<str-replace version="0.3"><partial-replace frame="80" tolerance="0" rect="16,176,288,48">{same.as_posix()}</partial-replace></str-replace>',encoding='utf-8')
    nooplog=run(['-x',index,'-i','0','-replaceframes',noop],out/'noop.log')
    assert sha(scratch)==original_sha,'No-op comparison changed original coefficients'
    image=Image.open(FRAME).convert('RGB');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
    if a.style=='crisp13':draw.fontmode='1'
    for i,text in enumerate(['Subtitle layout test','Full wording stays readable.']):
        draw.text((160,183+i*15),text,font=font,fill='white',stroke_width=stroke,stroke_fill='black',anchor='mt')
    changed=out/'subtitle.png';image.save(changed)
    xml=out/'subtitle.xml'
    xml.write_text(f'<str-replace version="0.3"><partial-replace frame="80" tolerance="0" rect="16,176,288,48">{changed.as_posix()}</partial-replace></str-replace>',encoding='utf-8')
    run(['-x',index,'-i','0','-replaceframes',xml],out/'replace.log')
    run(['-x',index,'-i','0','-vf','png','-q','high','-up','Bicubic','-start','80','-end','80','-dir',out/'decoded','-noaud'],out/'decode.log')
    old=SOURCE.read_bytes();new=scratch.read_bytes();assert len(old)==len(new)
    sectors=[];frames=set()
    for offset in range(0,len(old),2352):
        before=old[offset:offset+2352];after=new[offset:offset+2352]
        if before==after:continue
        assert before[:24]==after[:24], 'Sector header/subheader changed'
        assert struct.unpack_from('<I',after,24)[0]==0x80010160,'Nonvideo sector changed'
        number=struct.unpack_from('<I',after,32)[0];frames.add(number)
        assert number==81
        sectors.append(offset//2352)
    assert frames=={81} and sha(SOURCE)==original_sha
    report=dict(status='PASS scratch partial/no-op checks only; CPU/native decode and coefficient review pending',
        original_sha256=original_sha,scratch_sha256=sha(scratch),no_op_byte_exact=True,
        changed_sectors=sectors,changed_header_frames=sorted(frames),source_preserved=True)
    (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':main()
