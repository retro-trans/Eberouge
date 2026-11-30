"""Bounded six-frame test of larger native captions and contrast backing."""
import argparse,json,shutil,re
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
from movie_subtitles import ROOT,SOURCE,run,sha,dump,wrapped,validate
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');p.add_argument('--fixture',choices=['opb','send1'],default='opb');p.add_argument('--full-frame',action='store_true');a=p.parse_args()
    clip='OPB' if a.fixture=='opb' else 'SEND1'
    out=ROOT/('work/source/movie-subtitles/style-test-'+a.fixture+('-full' if a.full_frame else '')+'-v1');source=SOURCE/(clip+'.STR')
    examples=[(922,'Take care of yourself!'),(1331,"The room is for two, and my roommate's supposed to arrive today.")]
    if a.fixture=='send1':
        cues=json.loads((ROOT/'work/translation/en/movies/provisional-v2/SEND1.en.json').read_text(encoding='utf-8'))['cues']
        examples=[(725,next(x['english'] for x in cues if x['id']=='MOVIE:SEND1:0009'))]
    print(json.dumps(dict(output=str(out),examples=examples,styles=['crisp14 outline1','crisp14 dark65percent','crisp14 opaque backing'],
        encoding='full-frame' if a.full_frame else 'partial-macroblocks',
        scope=f'{len(examples)*3} video frames only, scratch native STR; no production image writes.'),indent=2),flush=True)
    if not a.write:return
    assert not out.exists();folder=out/clip;folder.mkdir(parents=True)
    scratch=folder/(clip+'.STR');shutil.copyfile(source,scratch);index=folder/'movie.idx'
    run(['-f',scratch,'-x',index],folder/'index.log')
    frames=folder/'original'
    begin=min(x[0] for x in examples);end=max(x[0]+2 for x in examples)
    run(['-x',index,'-i','0','-vf','png','-q','high','-up','Bicubic','-start',begin,'-end',end,'-dir',frames,'-noaud'],folder/'decode-original.log')
    files={int(re.search(r'\[(\d+)\]\.png$',x.name)[1]):x for x in frames.glob('*.png')}
    font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',14);xml=ET.Element('str-replace',version='0.3');rows=[]
    for first,text in examples:
        lines=wrapped(text,font);assert len(lines)<=3
        for step,alpha in enumerate([0,.65,1]):
            i=first+step;image=Image.open(files[i]).convert('RGB');y=201-16*(len(lines)-1)
            if alpha:
                top=192 if len(lines)==1 else 176 if len(lines)==2 else 160
                region=image.crop((16,top,304,224));region=Image.blend(region,Image.new('RGB',region.size),alpha);image.paste(region,(16,top))
            draw=ImageDraw.Draw(image);draw.fontmode='1'
            for j,line in enumerate(lines):draw.text((160,y+j*16),line,font=font,anchor='mt',fill='white',stroke_width=1,stroke_fill='black')
            target=folder/f'style-{i}.png';image.save(target)
            node=ET.SubElement(xml,'replace',frame=str(i)) if a.full_frame else ET.SubElement(xml,'partial-replace',frame=str(i),tolerance='0',rect='16,160,288,64')
            node.text=target.as_posix()
            rows.append(dict(index=i,lines=lines,alpha=alpha))
    path=folder/'replace.xml';ET.ElementTree(xml).write(path,encoding='utf-8',xml_declaration=True)
    run(['-x',index,'-i','0','-replaceframes',path],folder/'replace.log')
    receipt=validate(source.read_bytes(),scratch.read_bytes(),{x['index'] for x in rows})
    run(['-x',index,'-i','0','-vf','png','-q','high','-up','Bicubic','-start',begin,'-end',end,'-dir',folder/'actual','-noaud'],folder/'decode-actual.log')
    actual={int(re.search(r'\[(\d+)\]\.png$',x.name)[1]):x for x in (folder/'actual').glob('*.png')}
    sheet=Image.new('RGB',(960,498),(20,20,25));draw=ImageDraw.Draw(sheet);label=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12)
    for j,row in enumerate(rows):
        x=j%3*320;y=j//3*249;draw.text((x+4,y+4),f'frame {row["index"]} | backing {row["alpha"]}',font=label,fill='white')
        with Image.open(actual[row['index']]) as image:sheet.paste(image,(x,y+25))
    sheet.save(out/'comparison.png');dump(out/'receipt.json',dict(**receipt,rows=rows,sha256=sha(scratch.read_bytes())))
    print('Six-frame native style test complete',flush=True)
if __name__=='__main__':main()
