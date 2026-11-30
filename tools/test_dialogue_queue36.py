"""Execute original parser over ASCII/CP932 headings, controls and ring wrap."""
import argparse,json,struct
from pathlib import Path
from test_font_engine34 import CPU
from plan_capture35 import configure
import dialogue_queue36 as fix
from vwf import dialogue_pair
ROOT=Path(__file__).resolve().parents[1];GP=0x80069E68;QUEUE=0x8008F11C

def run(exe,text,start=0,speed=0):
    cpu=CPU(exe);u=cpu.u
    def half(off,n):cpu.put(GP+off,struct.pack('<H',n))
    cpu.put(QUEUE,b'\0'*1024)
    stale=b'\x1d\0'+b''.join(dialogue_pair(c) for c in 'What should I do this week...?')+b'\n'
    cpu.put(QUEUE,stale)
    for i,c in enumerate(text):cpu.put(QUEUE+(start+i)%1024,bytes([c]))
    for off,n in [(0xC1C,0),(0xC20,0),(0xC24,0),(0xC28,0),(0xC34,speed),(0xC38,0),(0xC40,len(text)),(0xC44,(start+len(text))%1024),(0xC48,start),(0xC4C,2),(0xC60,0)]:half(off,n)
    cpu.put(GP+0xC2C,struct.pack('<I',0x00ff00));cpu.put(GP+0xC58,b'\0'*4)
    stages=[]
    for tick in range(120):
        cpu.run(0x8001D724)
        pending,writer,reader=struct.unpack('<HHH',cpu.read(GP+0xC40,6))[0],struct.unpack('<H',cpu.read(GP+0xC44,2))[0],struct.unpack('<H',cpu.read(GP+0xC48,2))[0]
        state=struct.unpack('<H',cpu.read(GP+0xC4C,2))[0]
        stages.append({'pending':pending,'writer':writer,'reader':reader,'state':state})
        if pending==0 or state==4:break
    return {'stages':stages,'uploads':len(cpu.uploads),'last':stages[-1]}

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'work/source/dialogue-queue36-cpu-v2');p.add_argument('--write',action='store_true');a=p.parse_args()
    old=configure()['executable'];new,plan=fix.patch(old)
    heading=b'\x1d\0Mo: Mart. Magic\n';baseline=run(old,heading)
    assert baseline['last']['pending']>1024 and baseline['last']['state']==4,baseline
    cases=[]
    texts=[b'A',b'ABC',b'\x1d\0Mo: Mart. Magic\n',b'A'+dialogue_pair('B')+b'C\n',dialogue_pair('A')+b'B'+dialogue_pair('C')+b'\n',b'\x1d\0Tu: Rest\n']
    alphabet=bytes(range(32,127))
    for first in range(0,95,40):
        part=alphabet[first:first+40];texts.append(b'\n'.join(part[i:i+15] for i in range(0,len(part),15)))
    for text in texts:
        for start in (0,1008,1023):
            for speed in (0,2):
                result=run(new,text,start,speed)
                assert result['last']=={'pending':0,'writer':(start+len(text))%1024,'reader':(start+len(text))%1024,'state':3},(text,start,speed,result)
                assert all(0<=s['pending']<=len(text) for s in result['stages'])
                cases.append({'bytes':text.hex(),'start':start,'speed':speed,**result})
    long_pages=[]
    for start in (0,1008,1023):
        page=run(new,b'A'*60,start)
        assert page['last']=={'pending':12,'writer':(start+60)%1024,'reader':(start+48)%1024,'state':4},page
        long_pages.append({'start':start,**page})
    report={'status':'PASS baseline reproduces underflow/page waits; corrected original parser drains54 ASCII/mixed/wrapped cases, all95 printable ASCII glyphs, at instant/timed speeds without false waits.',
        'patch':plan,'baseline_heading':baseline,'cases':cases,'intentional_page_wait_cases':long_pages,'output':str(a.output),'limits':'CPU GPU/BIOS leaves modeled; native automatic lessons and real captures are separate.'}
    print(json.dumps({k:v for k,v in report.items() if k!='cases'},indent=2),flush=True)
    if a.write:
        dest=a.output;assert not dest.exists();dest.mkdir(parents=True);(dest/'checks.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
