"""Observe ordinary story dialogue through the original guarded debug selector.

Default previews only. --write uses a fresh muted project boot and original menu
choices; it does not jump a story PC or edit code/save files. Source-native choice
returns select one original branch. Captures establish only observed pages, not a
whole-route, voice or save result. Stop the isolated emulator after a run.
"""
import argparse
import hashlib
import json
import os
import struct
from bisect import bisect_right
from contextlib import ExitStack
from pathlib import Path

from boot_smoke import reach
from build import VERSION,function_refs,named_refs,load_english,relocate
from debug import (Remote,PC,PAD_RETURN,TITLE_SELECT,SELECT,SELECT2,MESSAGE,MONOLOGUE,VM_CALL_ENTRY,VM_CALL_RETURN,
                   DIALOGUE_GLYPH_STORE,DIALOGUE_COLUMN,DIALOGUE_ROW,DIALOGUE_QUEUE_COUNT,DIALOGUE_QUEUE_WRITE,DIALOGUE_QUEUE_READ,
                   DIALOGUE_ENQUEUE,DIALOGUE_QUEUE_RESET,DIALOGUE_STATE,DIALOGUE_VOICE,DIALOGUE_GP,
                   VM_NUMERIC_COUNT,VM_NUMERIC_RECORDS,MENU_RESULT_DESCRIPTOR)
from dsstate import vram16_png
from extract_text import literals
from formats import script_chunks
from letter_smoke import context,choose,cstring
from live_capture import preflight,capture
from story_fixture import install_player_fixture

ROOT=Path(__file__).resolve().parents[1]
SAFE={'cls','color','delcha','fadein','fadeout','fadetime','loadbg','mainclose','message','monologue',
      'sceneclose','sceneopen','select','select2','shcha','statclose','dateclose','waittime','playsound','playvoice','messopen','messclose',
      'itemopen','itemclose'}  # Original resource/GUI open-close, not inventory grants.
BREAKS=[MESSAGE,MONOLOGUE,PAD_RETURN,SELECT,SELECT2,DIALOGUE_GLYPH_STORE,DIALOGUE_ENQUEUE,DIALOGUE_QUEUE_RESET]

def queue_state(remote):
    values=struct.unpack('<6H',remote.read(DIALOGUE_QUEUE_COUNT,12))
    result=dict(pending=values[0],write=values[2],read=values[4])
    if result['pending']>1024 or result['write']>=1024 or result['read']>=1024:
        raise ValueError('native dialogue queue exceeds its original1024-byte bounds: '+str(result))
    return result

def page_state(remote):
    result=queue_state(remote)
    result['state'],=struct.unpack('<H',remote.read(DIALOGUE_STATE,2))
    result['voice_handle'],=struct.unpack('<I',remote.read(DIALOGUE_VOICE,4))
    result['column'],=struct.unpack('<H',remote.read(DIALOGUE_COLUMN,2))
    result['row'],=struct.unpack('<H',remote.read(DIALOGUE_ROW,2))
    return result

def shared_menu_result(remote,spec,value):
    """Mirror the scalar shared-result write in native GUI confirm0x800244DC."""
    state=context(remote,spec)
    registers=remote.regs()
    if (state['function'] not in ('select','select2') or registers[31]!=VM_CALL_RETURN
            or registers[4]==0 or registers[6]!=state['code']+state['stack']
            or not state['size']<=state['stack']<state['size']+state['stack_size']):
        raise ValueError('story choice ABI differs; no shared result write')
    refs=[offset for offset,name in named_refs(spec['raw'],list(script_chunks(spec['raw'])),b'NVAR').items() if name=='result']
    if not refs:raise ValueError('target has no verified shared result binding')
    indices={struct.unpack('<H',remote.read(state['code']+offset-spec['base'],2))[0] for offset in refs}
    count,=struct.unpack('<H',remote.read(VM_NUMERIC_COUNT,2))
    if len(indices)!=1:raise ValueError('shared result bindings disagree')
    index=indices.pop()
    if not index<count<=1024:raise ValueError('shared result index outside native registry')
    record=VM_NUMERIC_RECORDS+index*8
    name,cache=struct.unpack('<2I',remote.read(MENU_RESULT_DESCRIPTOR,8))
    if cstring(remote,name)!=b'result' or cache not in (0,record):raise ValueError('native result descriptor/binding differs')
    before=struct.unpack('<2I',remote.read(record,8))
    if before[0] not in (0,1):raise ValueError('shared result is not a native scalar')
    remote.write(record,struct.pack('<2I',1,value))
    if remote.read(record,8)!=struct.pack('<2I',1,value):raise ValueError('shared result write did not verify')
    return dict(index=index,record=hex(record),before=list(before),after=[1,value],
                method='Original GUI confirm writes both output slot and scalar shared result; controlled preview mirrors both. No event flag or story-PC edit.')

def specification(program,english,marker=None):
    raw=(ROOT/'work/source/scripts'/(program+'._SP')).read_bytes()
    chunks=list(script_chunks(raw));base=chunks[0][1]+6
    built=relocate(raw,program,english.get(program,{}))[0]
    size=next(script_chunks(built))[2]-6
    slots=list(literals(raw))
    if marker is None:
        slot=next(s for s in slots if s.text.isascii() and 3<=len(s.text)<=24
                  and not s.text.startswith('%') and base<=s.text_offset<base+chunks[0][2]-6)
    else:slot=next(s for s in slots if s.text==marker)
    functions=function_refs(raw,chunks);calls=sorted(functions);by_call={};name_calls={};name_arguments={};name_joins={}
    for offset,name in named_refs(raw,chunks,b'SVAR').items():
        index=bisect_right(calls,offset)
        if name=='p_name' and index<len(calls):
            call=calls[index];name_calls[call]=name_calls.get(call,0)+1
            previous=calls[index-1]+4 if index else base
            cleanup_bytes=raw[previous:offset-7]
            direct=(functions[call]=='message' and raw[offset-7:offset]==bytes.fromhex('21000000000071')
                    and raw[offset+2:offset+5]==bytes.fromhex('002880')
                    and len(cleanup_bytes)==8 and cleanup_bytes[:4]==bytes.fromhex('2a00310f')
                    and struct.unpack_from('<I',cleanup_bytes,4)[0]%4==0)
            if direct:
                if call in name_arguments:raise ValueError('ambiguous direct name header')
                name_arguments[call]=[0]
            else:name_joins.setdefault(call,[]).append(hex(offset))
    for literal in slots:
        identity=f'{program}:{literal.offset:05X}'
        index=bisect_right(calls,literal.offset)
        if identity in english.get(program,{}) and index<len(calls):
            by_call.setdefault(calls[index],[]).append(identity)
    return dict(raw=raw,base=base,size=size,functions=functions,marker=slot.text.lower().encode()+b'\0',
      marker_offset=slot.text_offset-base,source_sha256=hashlib.sha256(raw).hexdigest(),
      ids_by_call=by_call,player_name_calls=name_calls,player_name_arguments=name_arguments,unfilled_name_references=name_joins,
      english=english.get(program,{}))

def enter(remote,spec,program):
    choices=[]
    reach(remote,TITLE_SELECT,0x800)
    choices.append(choose(remote,spec['START'],'seltitle',1,99))
    preflight(remote)
    reach(remote,SELECT,0x20)
    choices.append(choose(remote,spec['DEBUG'],'select',22,14))
    reach(remote,SELECT2,0x20)
    registers=remote.regs()
    arguments=struct.unpack('<2I',remote.read(registers[5],8))
    if cstring(remote,arguments[0])!=b'scrname' or arguments[1]!=spec['table']['count']:
        raise ValueError('not the original complete script selector')
    choices.append(choose(remote,spec['DEBUG'],'select2',2,spec['table']['index']))
    remote.breakpoint(VM_CALL_ENTRY);remote.breakpoint(PAD_RETURN)
    for _ in range(10000):
        registers=remote.run()
        if registers[PC]==PAD_RETURN:continue
        state=context(remote,spec['DEBUG'])
        if state['function']!='exec':continue
        pointer,=struct.unpack('<I',remote.read(registers[5],4))
        if registers[4]!=1 or cstring(remote,pointer).upper()!=program.encode():
            raise ValueError('original exec differs from selected script')
        remote.unbreak(VM_CALL_ENTRY);remote.unbreak(PAD_RETURN)
        return dict(menu_choices=choices,table=spec['table'],method='Original DEBUG/DEB2 flow; no story-PC or code edit.',
          limit='Original DEBUG setup affects ephemeral stats. No ordinary playthrough/name/save claim.')
    raise TimeoutError('original exec not reached')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--program',required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--id',action='append',default=[],help='capture only callbacks associated with these stable targets')
    p.add_argument('--choices',default='',help='comma-separated original1-based select IDs (default1); select2 uses0-based values')
    p.add_argument('--player-name',help='explicit1-12letter/digit DEBUG fixture for all four p_name forms')
    p.add_argument('--player-forms',type=int,choices=(4,9,13),default=4,help='explicit source-validated p_name form count')
    p.add_argument('--max-captures',type=int,default=20);p.add_argument('--settle-polls',type=int,default=500)
    p.add_argument('--port',type=int,default=int(os.environ.get('EBER_GDB_PORT',24643)))
    p.add_argument('--write',action='store_true');a=p.parse_args()
    program=a.program.upper()
    if a.output.exists():p.error('choose a new evidence directory')
    if not 1<=a.max_captures<=100 or not 60<=a.settle_polls<=1000:p.error('capture/poll bounds invalid')
    if a.player_name and (not 1<=len(a.player_name)<=12 or not a.player_name.isascii() or not a.player_name.isalnum()):p.error('player fixture must be1-12 ASCII letters/digits')
    english=load_english(ROOT/'work/translation/en')
    target=specification(program,english)
    if a.player_name:
        refs=[offset for offset,name in named_refs(target['raw'],list(script_chunks(target['raw'])),b'SVAR').items() if name=='p_name']
        for offset in refs:
            raw=target['raw']
            if raw[offset-7:offset-5]!=b'\x21\x00' or raw[offset-1]!=0x71 or raw[offset+2]!=0:
                p.error('p_name source element is not a verified immediate')
            if struct.unpack_from('<I',raw,offset-5)[0]>=a.player_forms:
                p.error('source p_name element exceeds explicit --player-forms; refused before emulator connection')
    unknown=set(target['functions'].values())-SAFE
    if unknown:p.error('unreviewed native effects: '+', '.join(sorted(unknown)))
    rows=json.loads((ROOT/'work/translation/en'/(program+'.working.json')).read_text(encoding='utf-8'))
    if set(target['english'])!={r['id'] for r in rows}:p.error('target program is not fully translated in current main maps')
    if set(a.id)-target['english'].keys():p.error('unknown requested stable target')
    names=[s.text for s in literals((ROOT/'work/source/scripts/DEB2._SP').read_bytes())]
    if program not in names:p.error('program is absent from original DEBUG selector')
    assert len(names)==len(set(names))
    spec={'START':specification('START',english,'l_demo2'),'DEBUG':specification('DEBUG',english,'deb1'),
          'table':dict(count=len(names),index=names.index(program))}
    original_choices=[int(v) for v in a.choices.split(',') if v]
    plan=dict(build=VERSION,program=program,table=spec['table'],code_bytes=target['size'],marker=target['marker'][:-1].decode(),
      source_sha256=target['source_sha256'],requested_ids=a.id,choices=original_choices,
      captures=[],events=[],glyph_trace=[],player_fixture=a.player_name,player_fixture_forms=a.player_forms,stop='Pending.',limitations='Controlled debug branch; displayed words, pagination and names require independent visual review. Glyph ownership identifies a queued call, not every visible field. No audio/route/save claim.')
    print(json.dumps({k:v for k,v in plan.items() if k not in {'captures','events'}},indent=2),flush=True)
    if not a.write:return
    with Remote(a.port) as remote, ExitStack() as fixtures:
        remote.socket.settimeout(45);a.output.mkdir(parents=True)
        plan['scene_control']=enter(remote,spec,program)
        if remote.regs()[28]!=DIALOGUE_GP:raise ValueError('live native gp differs from guarded startup')
        plan['native_gp']=hex(DIALOGUE_GP)
        fixture_installed=False
        if a.player_name:
            from story_fixture import halt_at_entry
            entry=halt_at_entry(remote,target)
            _,metadata=install_player_fixture(remote,target,a.player_name,fixtures,forms=a.player_forms,context_pointer=entry['pointer'])
            metadata['installed_at_original_opcode_zero']=True
            plan['runtime_player_fixture']=metadata;fixture_installed=True
        for address in BREAKS:remote.breakpoint(address)
        event=None;pending_event=None;settled=0;advance=None;seen=set();choice_index=0;tick=0
        owners=[None]*1024
        (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n')
        for _ in range(100000):
            registers=remote.run();pc=registers[PC]
            if pc==DIALOGUE_QUEUE_RESET:
                owners=[None]*1024
                event=None;settled=0;advance=None
                continue
            if pc==DIALOGUE_ENQUEUE:
                q=queue_state(remote);length=registers[5]
                if length>1024 or q['pending']+length>1024:
                    raise ValueError('native enqueue would exceed its1024-byte FIFO; observation refused')
                owner=pending_event['sequence'] if pending_event is not None else None
                for index in range(length):owners[(q['write']+index)%1024]=owner
                if pending_event is not None:
                    pending_event['queue_bytes']+=length
                    pending_event['queue_chunks'].append(dict(start=q['write'],bytes=length))
                continue
            if pc==VM_CALL_RETURN:
                if pending_event is None:raise ValueError('unexpected native callback return')
                q=queue_state(remote)
                pending_event['queue_end']=q['write']
                pending_event['queue_after']=q
                pending_event=None;remote.unbreak(VM_CALL_RETURN)
                continue
            if pc==DIALOGUE_GLYPH_STORE:
                q=queue_state(remote);index=(q['read']-1)%1024
                owner_index=owners[index]
                if owner_index is None:continue  # Non-target setup text is not attributed.
                owner=plan['events'][owner_index]
                column,=struct.unpack('<H',remote.read(DIALOGUE_COLUMN,2))
                row,=struct.unpack('<H',remote.read(DIALOGUE_ROW,2))
                if not 0<=column<16 or not 0<=row<3:raise ValueError('glyph is outside original16x3 slots')
                settled=0
                if event is None or event['sequence']!=owner['sequence']:
                    event=owner;advance=None
                plan['glyph_trace'].append(dict(event=owner['sequence'],queue_index=index,column=column,row=row))
                continue
            if pc in (SELECT,SELECT2):
                try:state=context(remote,target)
                except ValueError:
                    state=context(remote,spec['DEBUG'])
                    if state['function'] not in ('select','select2'):raise ValueError('unexpected parent choice')
                    plan['stop']='Returned to original DEBUG selector before any further choice.';break
                function='select' if pc==SELECT else 'select2'
                count=registers[4]
                if original_choices and choice_index>=len(original_choices):
                    (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n')
                    raise ValueError('explicit story choices exhausted before another target choice')
                value=original_choices[choice_index] if choice_index<len(original_choices) else (1 if function=='select' else 0)
                if function=='select':assert 1<=value<=count
                else:
                    assert count==2
                    _,limit=struct.unpack('<2I',remote.read(registers[5],8));assert 0<=value<limit
                labels=[]
                if function=='select':
                    pointers=struct.unpack('<'+'I'*count,remote.read(registers[5],count*4))
                    labels=[cstring(remote,pointer).decode('ascii') for pointer in pointers]
                shared=shared_menu_result(remote,target,value)
                record=choose(remote,target,function,count,value)
                record.update(native_argument_labels=labels,source_pc=hex(state['pc']))
                record['shared_result']=shared
                plan.setdefault('story_choices',[]).append(record);choice_index+=1
                print('Original story choice',choice_index,'=',value,'at',hex(state['pc']),labels,flush=True)
                (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n')
                continue
            if pc in (MESSAGE,MONOLOGUE):
                state=context(remote,target);call=state['pc']+target['base']-4
                expected='message' if pc==MESSAGE else 'monologue'
                if state['function']!=expected:raise ValueError('native message source/ABI differs')
                raw=target['raw']
                if raw[call-6]!=0x29 or raw[call-1]!=0x80:
                    raise ValueError('message argument-count setup differs from original source')
                source_count,=struct.unpack_from('<I',raw,call-5)
                if registers[4]!=source_count or source_count>64:
                    raise ValueError('message argument count differs from bounded source operand')
                if source_count and not 0x80000000<=registers[5]<registers[5]+source_count*4<=0x80200000:
                    raise ValueError('message argument vector outside native CODE/stack RAM')
                if pending_event is not None:
                    repeated=(pending_event.get('heap_fixture_rehit_expected',False)
                              and pending_event['call']==hex(call) and pending_event['queue_bytes']==0
                              and registers[31]==VM_CALL_RETURN
                              and pending_event['callback_registers']==registers[4:7])
                    if not repeated:raise ValueError('nested target callback lacks a recorded return')
                    pending_event['heap_fixture_rehit_expected']=False
                    pending_event['heap_fixture_rehit_verified']=True
                    continue
                installed_here=False
                if a.player_name and not fixture_installed:
                    _,metadata=install_player_fixture(remote,target,a.player_name,fixtures,forms=a.player_forms)
                    plan['runtime_player_fixture']=metadata;fixture_installed=True
                    installed_here=True
                identities=target['ids_by_call'].get(call,[])
                pending_event=dict(sequence=len(plan['events']),call=hex(call),function=expected,associated_ids=identities,
                           targets={identity:target['english'][identity] for identity in identities},queue_start=queue_state(remote)['write'],
                           queue_bytes=0,queue_chunks=[],callback_registers=registers[4:7],heap_fixture_rehit_expected=installed_here)
                if registers[4] and registers[4]<=64:
                    pending_event['original_argument_pointers']=list(struct.unpack('<'+'I'*registers[4],remote.read(registers[5],registers[4]*4)))
                if call in target['unfilled_name_references']:
                    pending_event['inline_player_name_refs']=target['unfilled_name_references'][call]
                plan['events'].append(pending_event);seen.update(identities)
                pointers=pending_event.get('original_argument_pointers',[])
                invalid=[value for value in pointers if not (0x80000000<=value<0x80800000 or 0xA0000000<=value<0xA0800000)]
                if invalid:raise ValueError('message argument outside native RAM aliases: '+str(pointers))
                remote.breakpoint(VM_CALL_RETURN)
                (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n')
                continue
            if pc!=PAD_RETURN:raise ValueError('unexpected observation stop')
            tick+=1
            if event is None:
                if tick%16<4:remote.setreg(2,registers[2]|0x20)
                continue
            if advance is not None:
                if advance<4:remote.setreg(2,registers[2]|0x20)
                advance+=1
                if advance>=8:advance=None;settled=0
                continue
            settled+=1
            if settled<a.settle_polls or pending_event is not None:continue
            waiting=page_state(remote)
            if not (waiting['state']==4 or (waiting['state']==3 and waiting['pending']==0)):continue
            wanted=not a.id or bool(set(a.id)&set(event['associated_ids']))
            if wanted:
                for address in BREAKS:remote.unbreak(address)
                raw=capture(remote,[0,0,1024,512])
                after=page_state(remote)
                if any(after[key]!=waiting[key] for key in ('pending','write','read','state','column','row')):
                    raise ValueError('native page/queue changed during capture preflight; image not attributed')
                file=f'page{len(plan["captures"])+1}-vram.png';vram16_png(raw,str(a.output/file))
                plan['captures'].append(dict(file=file,raw_sha256=hashlib.sha256(raw).hexdigest(),event=dict(event),
                                            queue_at_capture=after,page_before_preflight=waiting,settle_polls=settled))
                print('Captured',file,event['call'],flush=True)
                (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n')
                if len(plan['captures'])>=a.max_captures:plan['stop']='Requested capture bound reached; no later-state claim.';break
                for address in BREAKS:remote.breakpoint(address)
            advance=0
        else:raise TimeoutError('story observation poll bound reached')
    plan['requested_ids_seen_at_callbacks']=sorted(set(a.id)&seen)
    plan['requested_ids_not_seen']=sorted(set(a.id)-seen)
    plan['restoration']='Native captures verified scratch/register restoration; owned breakpoints cleared and CPU resumed. No save callback is in the permitted target source effects.'
    (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n')
    assert plan['captures'],'no requested page captured'
    print('Observed',len(plan['captures']),'pages;',plan['stop'],flush=True)

if __name__=='__main__':main()
