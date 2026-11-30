"""Batch original PSX VLC execution and outside-subtitle coefficient comparison."""
import argparse,hashlib,importlib.util,json,struct,time
from pathlib import Path
from movie_subtitles import ROOT,SOURCE,layout,sha,dump
HELPER=ROOT/'work/source/movie-subtitles-peer/native_vlc_probe.py'

def canonical(decoded):
    words=struct.unpack('<'+'H'*(len(decoded)//2),decoded)
    assert words[1]==0x3800
    at=2;blocks=[];codes=0
    for mb in range(280):
        normalized=bytearray()
        for block in range(6):
            dc=words[at];at+=1;assert 1<=dc>>10<=63
            normalized.extend(struct.pack('<H',dc));pos=0
            while words[at]!=0xFE00:
                v=words[at];at+=1;pos+=(v>>10)+1;assert pos<64
                if v&1023:normalized.extend(struct.pack('<BH',pos,v&1023))
            at+=1;normalized.extend(b'\xff')
        blocks.append(sha(normalized))
    assert all(x==0xFE00 for x in words[at:])
    assert ((at-2+63)//64)*32==words[0]<=17408
    return blocks,dict(actual_codes=at-2,declared_words=words[0],output_bytes=len(decoded),padding_codes=len(words)-at)

def demux(data,frame):return b''.join(data[s*2352+56:s*2352+2072] for s in frame['sectors'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate-root',type=Path,required=True);p.add_argument('--clips',nargs='*')
    p.add_argument('--output',type=Path,required=True);p.add_argument('--limit',type=int);p.add_argument('--write',action='store_true')
    p.add_argument('--wait-ready',action='store_true');p.add_argument('--allow-full-frame',action='store_true');a=p.parse_args()
    clips=a.clips or sorted(x.name for x in a.candidate_root.iterdir() if (x/(x.name+'.STR')).exists())
    print(json.dumps(dict(mode='write' if a.write else 'preview',clips=clips,output=str(a.output),limit=a.limit,
        helper_sha256=sha(HELPER.read_bytes()),scope='Original80031244 execution; full captioned frame reencoding allowed.' if a.allow_full_frame else 'Original80031244 execution; unchanged outside x16..303/y160..223; no hardware claim.'),indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    spec=importlib.util.spec_from_file_location('movie_vlc_peer',HELPER);peer=importlib.util.module_from_spec(spec);spec.loader.exec_module(peer)
    results=[];cache={}
    def decode(bs):
        key=sha(bs)
        if key not in cache:
            decoded,execution=peer.native_decode(bs)
            blocks,info=canonical(decoded);cache[key]=(blocks,info)
        return cache[key]
    for clip in clips:
        source=SOURCE/(clip+'.STR');candidate=a.candidate_root/clip/(clip+'.STR')
        receipt_path=candidate.with_name('receipt.json')
        if a.wait_ready:
            waiting=time.monotonic()
            while not receipt_path.exists():
                if time.monotonic()-waiting>600:raise TimeoutError('No completed candidate receipt: '+clip)
                time.sleep(1)
        original=source.read_bytes();changed=candidate.read_bytes();assert len(original)==len(changed)
        if receipt_path.exists():
            receipt=json.loads(receipt_path.read_text(encoding='utf-8'));assert sha(changed)==receipt['sha256']
            assert (receipt.get('encoding','partial')=='full')==a.allow_full_frame
        old=layout(original);new=layout(changed);assert len(old)==len(new)
        rows=[];started=time.monotonic()
        for index,(before,after) in enumerate(zip(old,new)):
            assert before['sectors']==after['sectors']
            bs=demux(changed,after);source_bs=demux(original,before)
            if bs==source_bs:continue
            base,base_info=decode(source_bs);current,info=decode(bs)
            modified=[i for i,(x,y) in enumerate(zip(base,current)) if x!=y]
            outside=[i for i in modified if not (1<=i//14<19 and 10<=i%14<14)]
            if not a.allow_full_frame:assert not outside,(clip,index,outside)
            assert info['declared_words']==after['header'][7]
            assert info['output_bytes']<=0x13880
            rows.append(dict(index=index,header_frame=index+1,source_bitstream_sha256=sha(source_bs),
                candidate_bitstream_sha256=sha(bs),changed_macroblocks=modified,outside_band_changed_macroblocks=len(outside),**info))
            if len(rows)%100==0:print(clip,len(rows),'frames CPU pass;',round(time.monotonic()-started,1),'seconds',flush=True)
            if a.limit and len(rows)>=a.limit:break
        record=dict(clip=clip,original_sha256=sha(original),candidate_sha256=sha(changed),frames_checked=len(rows),
            partial_limit=a.limit,all_native_return_and_canaries_pass=True,
            encoding='full-captioned-frames' if a.allow_full_frame else 'partial-macroblocks',
            outside_band_coefficients_unchanged=all(x['outside_band_changed_macroblocks']==0 for x in rows),
            max_declared_words=max((r['declared_words'] for r in rows),default=0),
            max_actual_output_bytes=max((r['output_bytes'] for r in rows),default=0),frames=rows,
            helper_sha256=sha(HELPER.read_bytes()),audit_sha256=sha(Path(__file__).read_bytes()),
            limitations='CPU-only native VLC/state/canary proof, with native input plus16 zero prefetch bytes. No physical drive/MDEC/DMA/display/timing proof. English review remains separate.')
        dump(a.output/(clip+'.json'),record);results.append({k:v for k,v in record.items() if k!='frames'});dump(a.output/'manifest.json',results)
        print(clip,len(rows),'changed frames pass',round(time.monotonic()-started,1),'seconds',flush=True)
if __name__=='__main__':main()
