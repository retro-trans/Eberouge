"""Actual encoded subtitle readback, every cue midpoint and hardest compression."""
import argparse,json,re,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from movie_subtitles import ROOT,EXPECTED,sha,run,dump,layout
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--clips',nargs='*');p.add_argument('--wait-ready',action='store_true');p.add_argument('--write',action='store_true');a=p.parse_args()
    a.output=a.output.resolve();a.candidate_root=a.candidate_root.resolve();clips=a.clips or sorted(EXPECTED)
    print(json.dumps(dict(clips=clips,output=str(a.output),scope='Decode actual modified STRs with pinned jPSXdec high/Bicubic; no movie edits. Label every cue midpoint, both transition edges and highest internal quantization trials.'),indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    report=[];font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12)
    for clip in clips:
        folder=a.candidate_root/clip;receipt=folder/'receipt.json'
        if a.wait_ready:
            started=time.monotonic()
            while not receipt.exists():
                assert time.monotonic()-started<600,'No completed candidate receipt: '+clip
                time.sleep(1)
        r=json.loads(receipt.read_text(encoding='utf-8'));assert sha((folder/(clip+'.STR')).read_bytes())==r['sha256']
        plan=json.loads((folder/'cue-plan.json').read_text(encoding='utf-8'))
        rows=[]
        for c in plan['pages']:
            rows.append(dict(label=c['id']+f' p{c["page"]}',index=(c['start_frame']+c['end_frame_exclusive']-1)//2,english=c['lines'],role='cue midpoint'))
        quant={};last=None
        for line in (folder/'jpsxdec-logs/replace/replace.log').read_text(encoding='utf-8').splitlines():
            match=re.search(r'Trying quantization scale (\d+)',line)
            if match:last=int(match[1])
            match=re.search(r'New frame (\d+) replacement size (\d+) fits',line)
            if match:quant[int(match[1])]=dict(trial=last,used=int(match[2]))
        if r.get('encoding')=='full':
            actual_frames=layout((folder/(clip+'.STR')).read_bytes())
            quant={i:dict(trial=actual_frames[i]['header'][9],used=actual_frames[i]['header'][4])
                for c in plan['pages'] for i in range(c['start_frame'],c['end_frame_exclusive'])}
        assert len(quant)==r['changed_frames']
        for i,q in sorted(quant.items(),key=lambda x:x[1]['trial'],reverse=True)[:6]:
            rows.append(dict(label=f'Compression q{q["trial"]} ({q["used"]} bytes)',index=i,role='highest internal compression'))
        for c in (plan['pages'][0],plan['pages'][-1]):
            for i in (c['start_frame']-1,c['start_frame'],c['end_frame_exclusive']-1,c['end_frame_exclusive']):
                if 0<=i<plan['frame_count']:rows.append(dict(label=f'Edge {c["id"]}',index=i,role='first/last cue boundary'))
        dest=a.output/clip;dest.mkdir();frames=dest/'decoded'
        run(['-x',folder/'movie.idx','-i','0','-vf','png','-q','high','-up','Bicubic','-num','index',
            '-start',min(x['index'] for x in rows),'-end',max(x['index'] for x in rows),'-dir',frames,'-noaud'],dest/'readback.log')
        images={int(re.search(r'\[(\d+)\]\.png$',x.name)[1]):x for x in frames.glob('*.png')}
        sheets=[]
        for start in range(0,len(rows),6):
            selected=rows[start:start+6];sheet=Image.new('RGB',(960,498),(22,22,26));d=ImageDraw.Draw(sheet)
            for j,row in enumerate(selected):
                x=(j%3)*320;y=(j//3)*249
                d.text((x+4,y+4),f'{row["label"]} | frame {row["index"]}',font=font,fill='white')
                with Image.open(images[row['index']]) as image:sheet.paste(image,(x,y+25))
            path=dest/f'{clip}-sheet-{start//6+1:02}.png';sheet.save(path);sheets.append(str(path.relative_to(ROOT)))
        record=dict(clip=clip,STR_sha256=r['sha256'],cue_pages=len(plan['pages']),samples=rows,sheets=sheets,
            max_internal_quantization=max(x['trial'] for x in quant.values()),
            median_internal_quantization=sorted(x['trial'] for x in quant.values())[len(quant)//2],
            trials_above63=sum(x['trial']>63 for x in quant.values()),
            subtitle_band=dict(x=16,y=160,width=288,height=64),font=plan['font'],
            method='Actual native STR high/Bicubic readback; no on-screen readability assertion until manual visual review.')
        dump(dest/'samples.json',record);report.append(record);dump(a.output/'manifest.json',report)
        print(clip,len(plan['pages']),'cue midpoints and',len(rows)-len(plan['pages']),'stress/edge images exported',flush=True)
if __name__=='__main__':main()
