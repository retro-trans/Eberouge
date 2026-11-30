"""Preview Ferdene's original three letter pages through native DEBUG entry.

Uses a restored explicit nine-form player-name fixture. No story-PC, disc or save
edit. Stops at original letter page pauses before the confession choices.
"""
import argparse
import hashlib
import json
import os
import struct
from contextlib import ExitStack
from pathlib import Path

from build import VERSION, load_english
from debug import Remote, PC, PAD_RETURN, VM_CALL_ENTRY, VM_PREFETCH, MESSAGE, TEXT_OUT, DIALOGUE_GP
from dsstate import vram16_png
from extract_text import literals
from letter_smoke import context, cstring
from live_capture import capture
from story_fixture import install_player_fixture
from story_smoke import specification, enter
from story_state_fixture import install_ferdene_affection
from vwf import FONT_SIZE,patched_exe

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'ceb466e200a89293a5f60b32455b0afb6c4e7339ccbb9f8f44dd4d2f666cc3c5'
VM_OPCODE_FETCH = 0x8004E9D0  # Before lbu opcode; preceding sw has no pending load.
PAUSES = (0x992, 0xC42, 0xF43)
WAITS = (0x9B1, 0xC61, 0xF62)
SAFE = {'cls','statclose','mainclose','itemclose','playsound','waittime','color','message',
        'playcd','shcha','delcha','monologue','fadeout','messclose','loadbg','fadein',
        'textcolor','textout','fadetime','textclr','messopen','select'}


def argc(target, call):
    raw = target['raw']
    assert raw[call-6] == 0x29 and raw[call-1] == 0x80
    return struct.unpack_from('<I', raw, call-5)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--player-name', required=True)
    parser.add_argument('--affection',type=int,default=80,choices=range(71,101))
    parser.add_argument('--pages', type=int, choices=(1,2,3), default=3)
    parser.add_argument('--port', type=int, default=int(os.environ.get('EBER_GDB_PORT',24643)))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.output.exists(): parser.error('choose a new evidence folder')
    if not args.player_name.isascii() or not args.player_name.isalnum() or not 1<=len(args.player_name)<=12:
        parser.error('explicit1-12 ASCII letter/digit fixture required')
    english = load_english(ROOT/'work/translation/en')
    target = specification('FER_KOKU', english)
    assert target['source_sha256'] == SOURCE
    assert not set(target['functions'].values()) - SAFE
    rows = json.loads((ROOT/'work/translation/en/FER_KOKU.working.json').read_text(encoding='utf-8'))
    assert {row['id'] for row in rows} == set(target['english'])
    assert target['functions'][0x37]=='cls' and argc(target,0x37)==0
    for pause, wait in zip(PAUSES,WAITS):
        assert target['functions'][pause] == target['functions'][wait] == 'message'
        assert argc(target,pause)==3 and argc(target,wait)==1
    names = [slot.text for slot in literals((ROOT/'work/source/scripts/DEB2._SP').read_bytes())]
    assert len(names)==len(set(names))
    spec = {'START':specification('START',english,'l_demo2'),
            'DEBUG':specification('DEBUG',english,'deb1'),
            'table':dict(count=len(names),index=names.index('FER_KOKU'))}
    plan = dict(build=VERSION, program='FER_KOKU', source_sha256=SOURCE,
                native_payload_sha256=hashlib.sha256(patched_exe((ROOT/'work/source/d1/SLPS_008.44').read_bytes())[-FONT_SIZE:]).hexdigest(),
                pages_requested=args.pages, pauses=[hex(v) for v in PAUSES[:args.pages]],
                player_fixture=args.player_name, fixture_forms=9,affection_fixture=args.affection,textout_events=[], captures=[],
                limits='Controlled native DEBUG entry and explicit equal-name forms; no ordinary name/save/route/audio/hardware claim.')
    print(json.dumps({key:value for key,value in plan.items() if key not in ('textout_events','captures')},indent=2),flush=True)
    if not args.write: return
    with Remote(args.port) as remote, ExitStack() as cleanup:
        remote.socket.settimeout(45)
        args.output.mkdir(parents=True)
        plan['scene_control'] = enter(remote,spec,'FER_KOKU')
        assert remote.regs()[28] == DIALOGUE_GP
        # Halt after target binding but before its genuine affection guard.
        # A failed guard calls cls and returns; it is not a loader failure.
        remote.breakpoint(VM_PREFETCH);remote.breakpoint(PAD_RETURN)
        for _ in range(10000):
            loader=remote.run()
            if loader[PC]==PAD_RETURN:continue
            assert loader[PC]==VM_PREFETCH
            pointer=loader[4]
            try:state=context(remote,target,pointer)
            except ValueError:continue
            if state['pc']!=0:raise ValueError('missed original target entry before guard')
            assert remote.read(VM_OPCODE_FETCH-8,12)==bytes.fromhex('0780013cd0ad26ac00004290')
            remote.unbreak(VM_PREFETCH);remote.unbreak(PAD_RETURN)
            # VM_PREFETCH immediately follows lw a1: calling native code there
            # loses a live MIPS load delay. Advance through original instructions
            # to the opcode fetch, still before source opcode0 executes.
            remote.breakpoint(VM_OPCODE_FETCH)
            fetch=remote.run()
            remote.unbreak(VM_OPCODE_FETCH)
            if (fetch[PC]!=VM_OPCODE_FETCH or fetch[4]!=pointer or fetch[5]!=pointer
                    or fetch[6]!=0 or fetch[2]!=state['code'] or context(remote,target,pointer)['pc']!=0):
                raise ValueError('original opcode-fetch safe halt differs')
            _,plan['runtime_player_fixture']=install_player_fixture(remote,target,args.player_name,cleanup,forms=9,context_pointer=pointer)
            plan['runtime_affection_fixture']=install_ferdene_affection(remote,target,pointer,args.affection,cleanup)
            plan['fixture_halt']=hex(VM_OPCODE_FETCH)
            (args.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
            print('Installed bounded name/affection fixtures before original opcode0.',flush=True)
            break
        else:raise TimeoutError('bound target entry was not reached')
        remote.breakpoint(VM_CALL_ENTRY); remote.breakpoint(PAD_RETURN)
        first=True; tick=0
        for _ in range(50000):
            registers=remote.run()
            if registers[PC]==PAD_RETURN:
                if tick%16<4: remote.setreg(2,registers[2]|0x20)
                tick+=1
                if tick%600==0:print('Letter input polls:',tick,flush=True)
                continue
            if registers[PC]!=VM_CALL_ENTRY: raise ValueError('unexpected letter observation stop')
            try:
                state=context(remote,target)
            except ValueError:
                parent=context(remote,spec['DEBUG'])
                if parent['function'] in ('select','select2'):
                    raise ValueError('DEBUG returned to its menu before target activation')
                continue
            call=state['pc']+target['base']-4
            function=target['functions'].get(call)
            print('Letter callback:',hex(call),function,flush=True)
            plan['last_callback']=dict(call=hex(call),function=function,argc=registers[4],context=state)
            (args.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
            if function is None or registers[4]!=argc(target,call):
                raise ValueError('source callback/argument-count guard failed: '+str(plan['last_callback']))
            if first:
                if call!=0x49 or function!='statclose':
                    raise ValueError('original affection guard did not enter body: '+str(plan['last_callback']))
                first=False
            if function=='textout':
                assert registers[19]==TEXT_OUT and registers[4]==1
                pointer,=struct.unpack('<I',remote.read(registers[5],4))
                value=cstring(remote,pointer,512)
                plan['textout_events'].append(dict(call=hex(call),ids=target['ids_by_call'].get(call,[]),
                                                   bytes=len(value),sha256=hashlib.sha256(value).hexdigest()))
            page=len(plan['captures'])
            if call not in PAUSES:
                continue
            assert call==PAUSES[page] and registers[19]==MESSAGE
            remote.unbreak(VM_CALL_ENTRY);remote.unbreak(PAD_RETURN)
            raw=capture(remote,[0,0,1024,512])
            after=context(remote,target)
            after_call=after['pc']+target['base']-4
            if after_call not in (PAUSES[page],WAITS[page]):
                raise ValueError('letter page advanced past its original input pause during capture')
            filename=f'page{page+1}-vram.png'
            vram16_png(raw,str(args.output/filename))
            plan['captures'].append(dict(file=filename,call=hex(call),after_call=hex(after_call),
                                         raw_sha256=hashlib.sha256(raw).hexdigest()))
            (args.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
            print('Captured',filename,flush=True)
            if len(plan['captures'])==args.pages:
                plan['stop']='Requested original letter pages captured before later choices; no later-state claim.'
                break
            remote.breakpoint(VM_CALL_ENTRY);remote.breakpoint(PAD_RETURN)
        else:
            raise TimeoutError('original letter pauses were not all reached')
    plan['restoration']='Name record restored and native allocation freed by ExitStack; capture scratch/registers restored; owned breakpoints cleared and CPU resumed.'
    (args.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    print('Captured',len(plan['captures']),'original letter pages.',flush=True)


if __name__=='__main__': main()
