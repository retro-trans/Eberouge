"""Preview original Euross letter pages through the original native debug menu.

Default only reports the source-derived scene/control plan. --write uses a fresh
muted project boot, original menu IDs and original branch entries. No disc bytes
or saves are changed. DEBUG's ordinary stat/table setup affects ephemeral RAM;
the run stops before the letter script's final day/state updates.
"""
import argparse
import hashlib
import json
import os
import socket
import struct
import time
from pathlib import Path

from boot_smoke import reach
from build import VERSION, function_refs, load_english, relocate
from debug import (Remote, PC, PAD_RETURN, TITLE_SELECT, SELECT, SELECT2,
                   MESSAGE, MONOLOGUE, TEXT_OUT, VM_PREFETCH, VM_CALL_ENTRY, VM_CALL_RETURN,
                   VM_CONTEXT_PTR)
from extract_text import literals
from formats import script_chunks
from live_capture import capture, preflight, SCRATCH
from profile_smoke import vram16_png
from vwf import dialogue_pair

ROOT=Path(__file__).resolve().parents[1]


def cstring(remote,address,limit=96):
    if not 0x80000000 <= address < address+limit <= 0x80200000:
        raise ValueError('string pointer outside console RAM')
    data=remote.read(address,limit)
    if b'\0' not in data:
        raise ValueError('unterminated scene-control string')
    return data.split(b'\0',1)[0]


def specs():
    english=load_english(ROOT/'work/translation/en')
    result={}
    for program,marker in [('START','l_demo2'),('DEBUG','deb1'),('NK_YOU','letter4')]:
        raw=(ROOT/'work/source/scripts'/ (program+'._SP')).read_bytes()
        chunks=list(script_chunks(raw));base=chunks[0][1]+6
        built=relocate(raw,program,english[program])[0] if program in english else raw
        literal=next(l for l in literals(raw) if l.text==marker)
        result[program]=dict(raw=raw,base=base,size=next(script_chunks(built))[2]-6,
                             functions=function_refs(raw,chunks),marker=marker.encode()+b'\0',
                             marker_offset=literal.text_offset-base)
    raw=result['NK_YOU']['raw'];base=result['NK_YOU']['base']
    assert raw[0xE0:0xE8]==bytes.fromhex('2a00310f04000000')
    assert raw[0xFB:0x103]==bytes.fromhex('5c001200ed080000')
    assert raw[0x916:0x91E]==bytes.fromhex('5c001200ea0f0000')
    assert raw[0x103:0x105]==raw[0x91E:0x920]==b'\x21\0'
    result['branch']=dict(source_pc=0xE8-base,accept_pc=0x103-base,reject_pc=0x91E-base)
    table=(ROOT/'work/source/scripts/DEB2._SP').read_bytes()
    names=[l.text for l in literals(table)]
    assert len(names)==len(set(names)) and all(n.isascii() for n in names)
    result['table']=dict(count=len(names),index=names.index('NK_YOU'))
    return result


def context(remote,spec,pointer=None):
    if pointer is None:
        pointer,=struct.unpack('<I',remote.read(VM_CONTEXT_PTR,4))
    if not 0x80000000 <= pointer < pointer+0x80 <= 0x80200000:
        raise ValueError('VM context outside console RAM')
    data=remote.read(pointer,0x80)
    size,stack_size,code=struct.unpack_from('<III',data,0x20)
    pc,=struct.unpack_from('<I',data,0x3C)
    stack,=struct.unpack_from('<I',data,0x7C)
    if (size!=spec['size'] or not 0x80000000 <= code < code+size+stack_size <= 0x80200000
            or remote.read(code+spec['marker_offset'],len(spec['marker'])).lower()!=spec['marker']):
        raise ValueError('unexpected scene/code marker; no scene-control write')
    return dict(pointer=pointer,size=size,stack_size=stack_size,code=code,pc=pc,stack=stack,
                function=spec['functions'].get(pc+spec['base']-4))


def choose(remote,spec,function,count,value):
    registers=remote.regs();state=context(remote,spec)
    if (state['function']!=function or registers[4]!=count or registers[31]!=VM_CALL_RETURN
            or registers[6]!=state['code']+state['stack']
            or not state['size']<=state['stack']<state['size']+state['stack_size']):
        raise ValueError('native choice callback ABI/stack guard failed')
    previous,=struct.unpack('<I',remote.read(registers[6],4))
    remote.write(registers[6],struct.pack('<i',value))
    remote.setreg(2,1)  # One VM instruction-budget unit; the choice value is in RAM.
    remote.setreg(PC,registers[31])
    return dict(function=function,value=value,output=hex(registers[6]),prior=previous)


def enter(remote,spec,branch):
    records=[]
    reach(remote,TITLE_SELECT,0x800)
    records.append(choose(remote,spec['START'],'seltitle',1,99))
    preflight(remote)
    reach(remote,SELECT,0x20)
    state=context(remote,spec['DEBUG']);registers=remote.regs()
    # select assigns IDs1..N; Run Script is the14th of22 original options.
    assert state['function']=='select' and registers[4]==22
    records.append(choose(remote,spec['DEBUG'],'select',22,14))
    reach(remote,SELECT2,0x20)
    state=context(remote,spec['DEBUG']);registers=remote.regs()
    arguments=struct.unpack('<2I',remote.read(registers[5],8))
    if cstring(remote,arguments[0])!=b'scrname' or arguments[1]!=spec['table']['count']:
        raise ValueError('not the original complete script selector')
    records.append(choose(remote,spec['DEBUG'],'select2',2,spec['table']['index']))
    remote.breakpoint(VM_CALL_ENTRY)
    remote.breakpoint(PAD_RETURN)
    for _ in range(10000):
        registers=remote.run()
        if registers[PC]==PAD_RETURN:
            continue
        if registers[PC]!=VM_CALL_ENTRY:
            raise ValueError('unexpected stop before original scene exec')
        state=context(remote,spec['DEBUG'])
        if state['function']!='exec':
            continue
        arguments,=struct.unpack('<I',remote.read(registers[5],4))
        if registers[4]!=1 or cstring(remote,arguments).upper()!=b'NK_YOU':
            raise ValueError('selected script differs; refused to run it')
        remote.unbreak(VM_CALL_ENTRY);remote.unbreak(PAD_RETURN)
        break
    else:
        raise TimeoutError('original debug exec not reached')
    remote.breakpoint(VM_PREFETCH)
    for _ in range(2000):
        registers=remote.run()
        if registers[PC]!=VM_PREFETCH:
            raise ValueError('unexpected VM stop')
        pointer=registers[4]
        if not 0x80000000 <= pointer < 0x801FFF80:
            continue
        size,=struct.unpack('<I',remote.read(pointer+0x20,4))
        if size!=spec['NK_YOU']['size']:
            continue
        state=context(remote,spec['NK_YOU'],pointer)
        if state['pc']!=spec['branch']['source_pc']:
            continue
        target=spec['branch'][branch+'_pc']
        remote.write(pointer+0x3C,struct.pack('<I',target))
        remote.unbreak(VM_PREFETCH)
        print('Entered original NK_YOU %s branch before condition evaluation.'%branch,flush=True)
        return dict(menu_choices=records,table=spec['table'],branch=branch,
                    source_pc=hex(state['pc']),target_pc=hex(target),
                    method='Original DEBUG and DEB2 menu flow; VM PC moves to an original case before any condition operands are pushed.',
                    limits='Controlled debug RAM setup/branch choice; no disc or save edits. Stop before final day/state updates.')
    raise TimeoutError('guarded letter branch entry not reached')


def recipient_fixture(remote,name):
    """Supply a visible recipient to DEBUG's otherwise unset player-name value."""
    registers=remote.regs()
    if registers[4]!=1 or not 0x80000000<=registers[5]<0x801FFFFC:
        raise ValueError('unexpected textout argument vector')
    slot=registers[5]
    original,=struct.unpack('<I',remote.read(slot,4))
    prefix=b''.join(dialogue_pair(ch) for ch in 'To ')
    current=cstring(remote,original)
    inset=''
    if current.startswith(dialogue_pair(' ')+prefix):
        inset=' '
        prefix=dialogue_pair(' ')+prefix
    if not current.startswith(prefix):
        raise ValueError('recipient fixture would replace a non-address line')
    backup=remote.read(SCRATCH,128)
    if any(backup):
        raise ValueError('reserved recipient scratch is not empty')
    encoded=b''.join(dialogue_pair(ch) for ch in inset+'To '+name+',')+b'\0'
    assert len(encoded)<len(backup)
    remote.unbreak(TEXT_OUT)
    remote.breakpoint(VM_CALL_RETURN)
    try:
        remote.write(SCRATCH,encoded)
        remote.write(slot,struct.pack('<I',SCRATCH))
        for _ in range(1000):
            current_registers=remote.run()
            if current_registers[PC]==VM_CALL_RETURN:
                break
            if current_registers[PC]!=PAD_RETURN:
                raise ValueError('unexpected stop during synchronous textout copy')
        else:
            raise TimeoutError('textout did not return')
    finally:
        if remote.running:
            remote.interrupt()
        remote.write(slot,struct.pack('<I',original))
        remote.write(SCRATCH,backup)
        remote.unbreak(VM_CALL_RETURN)
        remote.breakpoint(TEXT_OUT)
        assert remote.read(slot,4)==struct.pack('<I',original)
        assert remote.read(SCRATCH,128)==backup
    return dict(value=name,method='Temporary native textout argument in previously proven reserved scratch; argument and RAM restored after synchronous queue copy.',
                limitation='Preview fixture for DEBUG unset player name; no name-editor/default-name/save claim.')


def narration_pages(remote,spec,output):
    """Wait for each text page and stop at the original final fade callback."""
    remote.unbreak(MESSAGE);remote.unbreak(MONOLOGUE);remote.unbreak(TEXT_OUT)
    remote.breakpoint(VM_CALL_ENTRY);remote.breakpoint(PAD_RETURN)
    result=[]
    for page in range(12):
        # Native default speed is bounded by an observed image check afterwards;
        # do not inject confirm while the page is filling.
        settled=0
        while settled<500:
            registers=remote.run()
            if registers[PC]==VM_CALL_ENTRY:
                state=context(remote,spec)
                if state['function']=='fadeout':
                    remote.unbreak(VM_CALL_ENTRY)
                    return result
                continue
            if registers[PC]!=PAD_RETURN:
                raise ValueError('unexpected narration stop')
            settled+=1
        remote.unbreak(VM_CALL_ENTRY);remote.unbreak(PAD_RETURN)
        raw=capture(remote,[0,0,1024,512])
        filename='narration%d-vram.png'%(page+1)
        vram16_png(raw,str(output/filename))
        result.append(dict(file=filename,raw_sha256=hashlib.sha256(raw).hexdigest(),settle_polls=500))
        print('Captured',filename,flush=True)
        remote.breakpoint(VM_CALL_ENTRY);remote.breakpoint(PAD_RETURN)
        pressed=0
        while pressed<8:
            registers=remote.run()
            if registers[PC]==VM_CALL_ENTRY:
                state=context(remote,spec)
                if state['function']=='fadeout':
                    remote.unbreak(VM_CALL_ENTRY)
                    return result
                continue
            if registers[PC]!=PAD_RETURN:
                raise ValueError('unexpected narration input stop')
            if pressed<4:
                remote.setreg(2,registers[2]|0x20)
            pressed+=1
    raise TimeoutError('narration did not reach original final fade')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--branch',choices=('accept','reject'),required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--port',type=int,default=int(os.environ.get('EBER_GDB_PORT',24643)))
    parser.add_argument('--recipient',default='Qualenac',help='explicit preview fixture; DEBUG leaves player name unset')
    parser.add_argument('--narration',action='store_true',help='also capture following native narration pages before original final fade')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.output.exists():
        parser.error('choose a new evidence folder')
    if not 1<=len(args.recipient)<=12 or not args.recipient.isascii() or not args.recipient.isalnum():
        parser.error('recipient fixture requires1-12 ASCII letters/digits')
    spec=specs()
    pages=([0x37F,0x58C,0x7A9] if args.branch=='accept' else [0xBA6,0xE31])
    print('Would choose original title99, DEBUG Run Script14, script index%d/%d.'%(spec['table']['index'],spec['table']['count']))
    print('Branch:',args.branch,spec['branch'],'page call offsets:',[hex(p) for p in pages],flush=True)
    print('Recipient fixture:',args.recipient,'narration:',args.narration,flush=True)
    if not args.write:
        return
    observation=dict(build=VERSION,branch=args.branch,pages=[],narration='Pending separate pagination review.')
    with Remote(args.port) as remote:
        remote.socket.settimeout(45)
        args.output.mkdir(parents=True)
        observation['scene_control']=enter(remote,spec,args.branch)
        (args.output/'checks.json').write_text(json.dumps(observation,indent=2)+'\n')
        remote.breakpoint(MESSAGE);remote.breakpoint(MONOLOGUE);remote.breakpoint(TEXT_OUT);remote.breakpoint(PAD_RETURN)
        tick=0
        for _ in range(30000):
            registers=remote.run()
            if registers[PC]==PAD_RETURN:
                if tick%16<4:
                    remote.setreg(2,registers[2]|0x20)
                tick+=1
                continue
            state=context(remote,spec['NK_YOU'])
            call=state['pc']+spec['NK_YOU']['base']-4
            if registers[PC]==TEXT_OUT:
                if call in (0x1CF,0x9EA):
                    observation['recipient_fixture']=recipient_fixture(remote,args.recipient)
                continue
            if registers[PC]==MONOLOGUE:
                assert len(observation['pages'])==len(pages),'not every letter page reached'
                if args.narration:
                    observation['narration']=narration_pages(remote,spec['NK_YOU'],args.output)
                    assert observation['narration'],'no narration page captured'
                    observation['stop']='Original final fade callback reached before execution; debug RAM can resume after detach. No save operation used.'
                else:
                    observation['stop']='Original final narration callback reached. Narration pagination not captured; debug RAM can resume after detach.'
                break
            if registers[PC]!=MESSAGE:
                raise ValueError('unexpected native stop while observing letters')
            if call not in pages:
                continue
            remote.unbreak(MESSAGE);remote.unbreak(MONOLOGUE);remote.unbreak(TEXT_OUT);remote.unbreak(PAD_RETURN)
            raw=capture(remote,[0,0,1024,512])
            filename='page%d-vram.png'%(len(observation['pages'])+1)
            vram16_png(raw,str(args.output/filename))
            observation['pages'].append(dict(call=hex(call),file=filename,raw_sha256=hashlib.sha256(raw).hexdigest()))
            (args.output/'checks.json').write_text(json.dumps(observation,indent=2)+'\n')
            print('Captured',filename,flush=True)
            remote.breakpoint(MESSAGE);remote.breakpoint(MONOLOGUE);remote.breakpoint(TEXT_OUT);remote.breakpoint(PAD_RETURN)
        else:
            raise TimeoutError('not all original letter pages completed')
    observation['restoration']='Each capture verified scratch/register restoration; breakpoints cleared and CPU resumed on detach. No save operation used.'
    (args.output/'checks.json').write_text(json.dumps(observation,indent=2)+'\n')
    print('Captured all%d original %s letter pages.'%(len(pages),args.branch),flush=True)


if __name__=='__main__':
    main()
