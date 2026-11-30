"""Observe first native movie to completion, capture RGB24 VRAM, then title.

Use only the project's muted portable emulator, already launched and ready.
Default previews; capture restores the existing proven scratch/register state.
"""
import argparse,hashlib,json,os,struct,time
from pathlib import Path
from PIL import Image
from debug import Remote,PC,TITLE_SELECT
from live_capture import capture
from boot_smoke import reach
from movie_subtitles import ROOT,layout,sha,dump
VLC=0x8001E7CC;END=0x8001EAC4
def rgb24(raw,out,label):
    # Native320x224 MDEC RGB24 occupies480 16-bit VRAM words per scanline.
    stride=480*2
    for base in (8,248):
        pcm=b''.join(raw[(base+y)*stride:(base+y+1)*stride] for y in range(224))
        Image.frombytes('RGB',(320,224),pcm).save(out/f'{label}-buffer-{base}.png')
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--port',type=int,default=int(os.environ.get('EBER_GDB_PORT',24643)));p.add_argument('--write',action='store_true');a=p.parse_args()
    data=a.candidate.read_bytes();frames=layout(data);targets={70,2410}
    print(json.dumps(dict(candidate=str(a.candidate),sha256=sha(data),output=str(a.output),header_frames_to_capture=sorted(targets),
        scope='Read native STR header/VLC input, capture real RGB24 VRAM, observe natural movie completion and title. No skip button or story/VM jump.'),indent=2),flush=True)
    if not a.write:return
    assert len(frames)==2598 and not a.output.exists();a.output.mkdir(parents=True)
    observations=[];captured=set();last=0;first_time=None
    with Remote(a.port) as remote:
        remote.socket.settimeout(45);remote.breakpoint(VLC);remote.breakpoint(END)
        try:
            while True:
                regs=remote.run()
                if regs[PC]==END:
                    assert last>=len(frames)-8,('Movie ended early',last)
                    observations.append(dict(stage='natural-end',last_header=last,elapsed_seconds=time.monotonic()-first_time))
                    dump(a.output/'opening-progress.json',dict(candidate_sha256=sha(data),observations=observations))
                    print('Natural movie playback completed at header',last,flush=True);break
                assert regs[PC]==VLC,hex(regs[PC])
                if first_time is None:first_time=time.monotonic()
                ptr,=struct.unpack('<I',remote.read(regs[29]+0x1c,4));h=struct.unpack('<IHHIIHHHHHHI',remote.read(ptr,32));number=h[3]
                if not observations:
                    first=dict(pc=hex(regs[PC]),stack=hex(regs[29]),header_pointer=hex(ptr),header_fields=list(h),
                        bs_pointer=hex(regs[4]),bs_first32=remote.read(regs[4],32).hex())
                    dump(a.output/'first-native-header.json',first);print('First native header:',json.dumps(first),flush=True)
                # StGetNext stores ring state4 over the low id. The callback's
                # final scratch word is not a source transport field in mode1.
                assert h[0]==0x80010004 and h[5:7]==(320,224) and 1<=number<=len(frames)
                assert number>last,(last,number);last=number
                expected=frames[number-1]
                assert all(h[i]==expected['header'][i] for i in (2,3,4,5,6,7,8,9,10))
                if number==1 or number in targets:
                    bs=b''.join(data[s*2352+56:s*2352+2072] for s in expected['sectors'])
                    prefix=remote.read(regs[4],min(h[4],2048));assert prefix==bs[:len(prefix)],'Loaded movie input differs from candidate'
                    observations.append(dict(stage='native-VLC',header_frame=number,used_bytes=h[4],qscale=h[9],prefix_sha256=sha(prefix)))
                if number in targets:
                    remote.unbreak(VLC);remote.unbreak(END)
                    raw=capture(remote,[0,0,480,480]);(a.output/f'frame-{number}-VRAM.rgb16').write_bytes(raw)
                    rgb24(raw,a.output,f'frame-{number}');captured.add(number)
                    remote.breakpoint(VLC);remote.breakpoint(END)
                    print('Captured real movie RGB24 near header',number,flush=True)
                if number%300==0:print('Native movie header',number,'of',len(frames),flush=True)
            remote.unbreak(VLC);remote.unbreak(END)
            assert captured==targets
            # The title waits for normal Start input after the movie has ended.
            reach(remote,TITLE_SELECT,0x800,polls=1800)
            raw=capture(remote,[0,0,1024,512])
            from dsstate import vram16_png
            vram16_png(raw,str(a.output/'title-vram.png'))
            observations.append(dict(stage='title',callback=hex(TITLE_SELECT)))
        finally:
            remote.unbreak(VLC);remote.unbreak(END)
    dump(a.output/'checks.json',dict(status='Observed natural opening completion and title; actual captures require visual review.',
        candidate_sha256=sha(data),observations=observations,
        limits='Debugger/capture pauses alter wall time; original player can stop within its final31-sector tail. No original audio audition, hardware validation or exact DAC/display latency claim.'))
if __name__=='__main__':main()
