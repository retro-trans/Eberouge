"""Plan and burn complete timed English cues into scratch native STR copies.

Default is preview. Original STRs are read-only. All wording is retained across
display pages; changing cue text requires a separate language review.
"""
import argparse,bisect,hashlib,json,math,os,re,shutil,struct,subprocess
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image,ImageChops,ImageDraw,ImageFont
from cdsector import make_form1
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'work/source/movies'
JAR=ROOT/'tools/vendor/jpsxdec-v2.1/jpsxdec_v2.1-beta/jpsxdec.jar'
OVERRIDE=ROOT/'tools/vendor/jpsxdec-v2.1/partial-ac-correction-v4/classes'
FONT=Path('C:/Windows/Fonts/arialbd.ttf')
EXPECTED={'XOPA','OPB','OPC','OPD1','OPD2','OPD3','REND','SEND1','SEND2','SEND3','XEND'}
STYLES={'crisp13':dict(size=13,stroke=2,crisp=True,matte=0),
        'aa12':dict(size=12,stroke=1,crisp=False,matte=0),
        'matte14':dict(size=14,stroke=1,crisp=True,matte=.65),
        'crisp14':dict(size=14,stroke=1,crisp=True,matte=0)}
MAGIC=0x80010160
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(path,data):
    temp=path.with_name(path.name+'.part')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');temp.replace(path)

def layout(data):
    assert len(data)%2352==0
    frames={}
    for sector in range(len(data)//2352):
        off=sector*2352
        if struct.unpack_from('<I',data,off+24)[0]!=MAGIC:continue
        h=struct.unpack_from('<IHHIIHHHHHHI',data,off+24)
        magic,chunk,count,number,used,w,height,words,cmd,q,version,zero=h
        assert (w,height,cmd,version,zero)==(320,224,0x3800,3,0)
        assert 0<=chunk<count and 8<=used<=count*2016 and used%4==0 and words<=17408 and 1<=q<=63
        record=frames.setdefault(number,dict(header=h,parts={}))
        assert record['header'][2:]==h[2:]
        assert chunk==len(record['parts']);record['parts'][chunk]=sector
    assert sorted(frames)==list(range(1,len(frames)+1))
    for record in frames.values():
        assert sorted(record['parts'])==list(range(record['header'][2]))
        parts=record.pop('parts');record['sectors']=[parts[i] for i in range(record['header'][2])]
        assert record['sectors']==sorted(record['sectors'])
        bs=b''.join(data[s*2352+56:s*2352+2072] for s in record['sectors'])
        assert struct.unpack_from('<4H',bs)==record['header'][7:11], 'Transport and demux codec headers differ'
    return list(frames.values())

def wrapped(text,font):
    lines=[];line=''
    for word in text.split():
        assert font.getlength(word)+4<=288,'Unbreakable word exceeds native caption width'
        test=(line+' '+word).strip()
        if font.getlength(test)+4>288:
            lines.append(line);line=word
        else:line=test
    if line:lines.append(line)
    return lines

def pages(text,font):
    lines=wrapped(text,font)
    # Pure layout pagination: no word is deleted, rewritten, or reordered.
    count=math.ceil(len(lines)/3);span=math.ceil(len(lines)/count)
    result=[lines[i:i+span] for i in range(0,len(lines),span)]
    assert ' '.join(' '.join(x) for x in result)==' '.join(text.split())
    return result

def cue_plan(clip,source,english,font,style):
    data=source.read_bytes();frames=layout(data);ends=[r['sectors'][-1] for r in frames]
    assert english['clip']==clip
    if 'original_str_sha256' in english:assert english['original_str_sha256']==sha(data)
    records=[];held=list(english.get('held_raw_rows',[]));previous=Fraction(0)
    for cue in english['cues']:
        text=cue.get('english')
        if not text:
            held.append(dict(id=cue['id'],status=cue.get('status'),notes=cue.get('notes')));continue
        assert isinstance(text,str) and text.isascii() and text.strip() and '\n' not in text
        start=Fraction(str(cue['start']));end=Fraction(str(cue['end']))
        assert 0<=start<end and end<=Fraction(len(data)//2352,150)+1
        assert start>=previous, f'Cue overlap: {clip} {cue["id"]}'
        previous=end
        display=pages(text,font);weights=[len(' '.join(x)) for x in display];total=sum(weights)
        cursor=start
        for index,(lines,weight) in enumerate(zip(display,weights)):
            finish=end if index==len(display)-1 else cursor+(end-start)*weight/total
            # Original frame-ready intervals overlap source XA speech interval.
            first=max(0,bisect.bisect_right(ends,31+150*cursor)-1)
            stop=bisect.bisect_left(ends,31+150*finish)
            assert first<len(frames) and stop<=len(frames) and stop>first
            if records and first<records[-1]['end_frame_exclusive']:
                first=records[-1]['end_frame_exclusive']
            assert stop>first, f'Cue shorter than a source frame: {cue["id"]}'
            records.append(dict(id=cue['id'],page=index+1,start=float(cursor),end=float(finish),
                start_frame=first,end_frame_exclusive=stop,lines=lines,
                characters_per_second=len(' '.join(lines))/float(finish-cursor),status=cue.get('status','unspecified')))
            cursor=finish
    return dict(clip=clip,original_str_sha256=sha(data),source_bytes=len(data),frame_count=len(frames),
        cue_file_sha256=None,pages=records,held=held,
        caption_frames=sum(r['end_frame_exclusive']-r['start_frame'] for r in records),
        timing='Raw XA PCM t maps to source sector31+150*t; overlapping original frame-ready intervals. No rescheduling.',
        font=dict(path=str(FONT),sha256=sha(FONT.read_bytes()),**STYLES[style],band=[16,160,288,64]))

def run(args,log):
    cmd=['java','-Xmx2g','-cp',str(OVERRIDE)+os.pathsep+str(JAR),'jpsxdec.Main',*map(str,args)]
    logs=log.parent.resolve()/'jpsxdec-logs'/log.stem;logs.mkdir(parents=True)
    result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,cwd=logs)
    log.write_text(result.stdout,encoding='utf-8')
    assert result.returncode==0,f'jPSXdec failed; see {log}'

def bcd(n):return 10*(n>>4)+(n&15)
def validate(old,new,allowed):
    assert len(old)==len(new)
    before=layout(old);after=layout(new);assert len(before)==len(after)
    changed=[];video_sectors={s for r in before for s in r['sectors']}
    allowed_sectors={s for i in allowed for s in before[i]['sectors']}
    for sector in range(len(old)//2352):
        start=sector*2352;a=old[start:start+2352];b=new[start:start+2352]
        if a==b:continue
        assert sector in allowed_sectors, f'Unexpected video/audio write at {sector}'
        assert a[:24]==b[:24] and not b[18]&32
        assert a[28:36]==b[28:36], 'Chunk index/count/frame number changed'
        lba=bcd(b[12])*4500+bcd(b[13])*75+bcd(b[14])-150
        assert make_form1(lba,b[16:20],b[24:2072])==b,f'EDC/ECC failure {sector}'
        changed.append(sector)
    changed_frames=[]
    for i,(a,b) in enumerate(zip(before,after)):
        assert a['sectors']==b['sectors']
        for field in (0,2,3,5,6,8,10,11):assert a['header'][field]==b['header'][field]
        if any(s in allowed_sectors and old[s*2352:(s+1)*2352]!=new[s*2352:(s+1)*2352] for s in a['sectors']):
            assert i in allowed;changed_frames.append(i)
    assert set(changed_frames)==allowed,'A requested caption frame was not replaced'
    return dict(source_bytes=len(old),changed_sectors=len(changed),changed_frames=len(changed_frames),
        changed_sector_sha256=sha(json.dumps(changed).encode()),
        native_max_declared_RLE_words=max(r['header'][7] for r in after),
        preserved_nonvideo_raw_sha256=sha(b''.join(old[s*2352:(s+1)*2352] for s in range(len(old)//2352) if s not in video_sectors)),
        nonvideo_audio_byte_exact=True,all_changed_EDC_ECC_pass=True,original_frame_chunk_scheduling_preserved=True)

def verify(plan,folder):
    clip=plan['clip'];source=SOURCE/(clip+'.STR');scratch=folder/(clip+'.STR')
    allowed={i for c in plan['pages'] for i in range(c['start_frame'],c['end_frame_exclusive'])}
    old=source.read_bytes();new=scratch.read_bytes();assert sha(old)==plan['original_str_sha256']
    receipt=validate(old,new,allowed)
    receipt.update(clip=clip,path=str(scratch.resolve().relative_to(ROOT)),sha256=sha(new),original_str_sha256=sha(old),
        cue_file_sha256=plan['cue_file_sha256'],caption_pages=len(plan['pages']),held=plan['held'],
        status='Structural pass only; native decoder, independent language and in-game visual/timing review still required.')
    receipt['encoding']=plan.get('encoding','partial')
    dump(folder/'receipt.json',receipt);return receipt

def build(plan,out,font,encoding):
    clip=plan['clip'];folder=out/clip;folder.mkdir()
    source=SOURCE/(clip+'.STR');scratch=folder/(clip+'.STR');shutil.copyfile(source,scratch)
    index=folder/'movie.idx';run(['-f',scratch,'-x',index],folder/'index.log')
    decoded=folder/'frames'
    first=min(c['start_frame'] for c in plan['pages']);stop=max(c['end_frame_exclusive'] for c in plan['pages'])
    run(['-x',index,'-i','0','-vf','png','-q','high','-up','Bicubic','-num','index','-start',first,'-end',stop-1,'-dir',decoded,'-noaud'],folder/'export.log')
    images={int(re.search(r'\[(\d+)\]\.png$',p.name)[1]):p for p in decoded.glob('*.png')}
    assert set(images)==set(range(first,stop))
    masks=folder/'masks';masks.mkdir()
    root=ET.Element('str-replace',version='0.3');allowed=set()
    for j,cue in enumerate(plan['pages']):
        stroke=plan['font']['stroke'];mode='1' if plan['font']['crisp'] else 'L'
        mask=Image.new('L',(320,224),0);d=ImageDraw.Draw(mask);d.fontmode=mode
        matte=plan['font']['matte'];large=plan['font']['size']>=14;step=16 if large else 15
        y=(201 if large else 202)-step*(len(cue['lines'])-1)
        top=192 if len(cue['lines'])==1 else 176 if len(cue['lines'])==2 else 160
        if matte:d.rectangle((16,top,303,223),fill=255)
        for k,line in enumerate(cue['lines']):d.text((160,y+step*k),line,font=font,anchor='mt',fill=255,stroke_width=stroke,stroke_fill=255)
        assert not mask.crop((0,0,320,160)).getbbox()
        maskpath=masks/f'{j:04}.png';mask.convert('RGB').save(maskpath)
        for i in range(cue['start_frame'],cue['end_frame_exclusive']):
            assert i not in allowed;allowed.add(i)
            path=images[i];image=Image.open(path).convert('RGB')
            if matte:
                region=image.crop((16,top,304,224));region=Image.blend(region,Image.new('RGB',region.size),matte);image.paste(region,(16,top))
            d=ImageDraw.Draw(image);d.fontmode=mode
            for k,line in enumerate(cue['lines']):d.text((160,y+step*k),line,font=font,anchor='mt',fill='white',stroke_width=stroke,stroke_fill='black')
            image.save(path)
            node=ET.SubElement(root,'replace',frame=str(i)) if encoding=='full' else ET.SubElement(root,'partial-replace',frame=str(i),tolerance='0',rect='16,160,288,64',mask=maskpath.as_posix())
            node.text=path.as_posix()
    ET.indent(root);xml=folder/'replace.xml';ET.ElementTree(root).write(xml,encoding='utf-8',xml_declaration=True)
    dump(folder/'cue-plan.json',plan)
    run(['-x',index,'-i','0','-replaceframes',xml],folder/'replace.log')
    return verify(plan,folder)

def main():
    p=argparse.ArgumentParser();p.add_argument('--cues',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--clips',nargs='*');p.add_argument('--write',action='store_true');p.add_argument('--allow-provisional',action='store_true')
    p.add_argument('--style',choices=list(STYLES),default='crisp14');p.add_argument('--encoding',choices=['full','partial'],default='full')
    p.add_argument('--verify-only',action='store_true');a=p.parse_args()
    a.output=a.output.resolve()
    font=ImageFont.truetype(str(FONT),STYLES[a.style]['size'])
    names=a.clips or sorted(EXPECTED);assert len(names)==len(set(names)) and set(names)<=EXPECTED
    plans=[]
    for clip in names:
        path=a.cues/(clip+'.en.json');english=json.loads(path.read_text(encoding='utf-8'))
        plan=cue_plan(clip,SOURCE/(clip+'.STR'),english,font,a.style);plan['cue_file_sha256']=sha(path.read_bytes());plan['encoding']=a.encoding;plans.append(plan)
    print(json.dumps(dict(mode='write' if a.write else 'preview',output=str(a.output),clips=[dict(clip=x['clip'],
        pages=len(x['pages']),frames=x['caption_frames'],held=x['held'],sample=x['pages'][:2]) for x in plans],
        warning='Provisional source rows remain; this cannot be promoted as fully reviewed subtitles.' if a.allow_provisional else None),indent=2),flush=True)
    if not a.write:return
    if not a.allow_provisional:
        assert all(not x['held'] and all(c['status']=='approved' for c in x['pages']) for x in plans)
    if a.verify_only:assert a.output.is_dir()
    else:
        assert not a.output.exists();a.output.mkdir(parents=True)
    receipts=[]
    for plan in plans:
        receipt=verify(plan,a.output/plan['clip']) if a.verify_only else build(plan,a.output,font,a.encoding)
        receipts.append(receipt);dump(a.output/'manifest.json',receipts)
        print(plan['clip'],receipt['changed_frames'],'frames /',receipt['changed_sectors'],'sectors pass',flush=True)
if __name__=='__main__':main()
