"""Observe, scroll and optionally confirm an original native SELECT menu."""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path
from contextlib import ExitStack, contextmanager

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from build import VERSION,load_english,named_refs
from choice_layout import encode_choice
from formats import script_chunks
from debug import Remote,PC,PAD_RETURN,SELECT,SELECT2,VM_PREFETCH,VM_NUMERIC_COUNT,VM_NUMERIC_RECORDS,VM_CALL_RETURN,VM_CONTEXT_PTR,DIALOGUE_GP,MENU_RESULT_DESCRIPTOR
from story_fixture import VM_HEAP,halt_at_entry
from dsstate import vram16_png
from extract_text import literals
from letter_smoke import context,choose,cstring
from live_capture import capture
from story_smoke import specification,enter,shared_menu_result,SAFE


@contextmanager
def record_run(output,plan):
    """Retain failed runs after restoration rather than leaving a Pending receipt."""
    try:
        yield
    except BaseException as error:
        plan['stop']='FAIL: '+type(error).__name__+': '+str(error)
        plan['result_limit']='No menu pass is claimed for this failed run.'
        raise
    finally:
        if output.exists():
            (output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')


def install_parameter(r,target,value,cleanup,variable='ParaGen'):
    if variable=='ParaGen':
        assert target['source_sha256']=='2eafcfd0e171679d23e9a5168612313955127a182a05867fb5648d0525806c30' and value==80
        expected_ref=0x691
    else:
        assert variable=='n_sex' and value==1
        assert target['source_sha256'] in {
            '6a0a3876d79b5879925d243c47a4dd8a5583562d8cd2e78c6cadd7bffd88074e',
            '36b54654c54837cfff7c7417d7fe0a8e6d584cdaa88654ec99b264537a45776f'}
        reference=(ROOT/'work/source/scripts/ESTN103A._SP').read_bytes()
        assert target['raw'][0x16:0x2D]==reference[0x16:0x2D]
        expected_ref=0x1D
    state=halt_at_entry(r,target)
    refs=[o for o,n in named_refs(target['raw'],list(script_chunks(target['raw'])),b'NVAR').items() if n==variable]
    expected_prefix='21010000000070' if variable=='ParaGen' else '21000000000070'
    assert refs==[expected_ref] and target['raw'][expected_ref-7:expected_ref]==bytes.fromhex(expected_prefix)
    index,=struct.unpack('<H',r.read(state['code']+refs[0]-target['base'],2))
    count,=struct.unpack('<H',r.read(VM_NUMERIC_COUNT,2));assert index<count<=1024
    record=VM_NUMERIC_RECORDS+index*8;original=r.read(record,8)
    elements,array=struct.unpack('<II',original);assert 0<=elements<=128
    if elements==0:
        assert array==0  # observed registered but uninitialized inline scalar
        replacement_record=struct.pack('<II',1,value)
        meta=dict(variable=variable,element=0,value=value,record=hex(record),index=index,
                  original_record=[0,0],active_record=[1,value],
                  method='Original getter initializes count0 to inline count1 for element0; native CPU cases prove this requires no heap allocation. Explicit DEBUG fixture only.')
        def restore_scalar():
            if r.running:r.interrupt()
            assert r.read(record,8) in (original,replacement_record)
            r.write(record,original);assert r.read(record,8)==original
            meta['original_record_restored']=True
        cleanup.callback(restore_scalar);r.write(record,replacement_record)
        assert r.read(record,8)==replacement_record
        return meta
    if elements==1:cell=record+4;before=original[4:];size=4
    else:
        assert array%4==0 and 0x80000000<=array<array+elements*4<=0x80200000
        heap,=struct.unpack('<I',r.read(VM_HEAP,4));assert heap%4==0 and 0x80000000<=heap<heap+16<=0x80200000
        extent,=struct.unpack('<I',r.read(heap,4));assert 16<=extent and heap+extent<=0x80200000
        cursor=heap+8
        while cursor<heap+extent:
            header,=struct.unpack('<I',r.read(cursor,4));block=header&~3
            assert block>=8 and block%4==0 and cursor+block<=heap+extent
            if cursor+8==array:
                assert header&1 and elements*4<=block-8
                break
            cursor+=block
        else:raise ValueError('Parameter is not an owned native heap payload')
        cell=array;size=elements*4;before=r.read(cell,size)
    replacement=struct.pack('<i',value)
    meta=dict(variable=variable,element=0,value=value,original_value=struct.unpack('<i',before[:4])[0],record=hex(record),elements=elements,cell=hex(cell),limit='Explicit restored DEBUG scalar fixture; original source predicate executes, no ordinary-route or gender interpretation claim.')
    def restore():
        if r.running:r.interrupt()
        current=r.read(cell,size)
        assert r.read(record,4 if elements==1 else 8)==original[:4 if elements==1 else 8]
        assert current[:4] in (before[:4],replacement) and current[4:]==before[4:]
        r.write(cell,before[:4]);assert r.read(cell,size)==before
        meta['original_cell_and_neighbors_restored']=True
    cleanup.callback(restore);r.write(cell,replacement)
    assert r.read(cell,size)==replacement+before[4:]
    return meta


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--program',required=True)
    p.add_argument('--label-id',required=True)
    p.add_argument('--choices',default='1,1')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--write',action='store_true')
    p.add_argument('--scroll-down',type=int,choices=range(0,7),default=0)
    p.add_argument('--scroll-up',type=int,choices=range(0,7),default=0)
    p.add_argument('--confirm-id',type=int,help='confirm the currently selected native option and observe the original GUI result writes')
    p.add_argument('--para-gen',type=int,choices=(80,),help='explicit source-bound restored ParaGen[0]=80 fixture')
    p.add_argument('--n-sex',type=int,choices=(1,),help='explicit source-bound restored n_sex[0]=1 fixture; no gender inference')
    a=p.parse_args()
    if a.output.exists():p.error('choose a new evidence directory')
    if a.para_gen is not None and a.n_sex is not None:p.error('choose only one source-bound scalar fixture')
    program=a.program.upper();english=load_english(ROOT/'work/translation/en')
    target=specification(program,english)
    # These additional effects are original UI/RNG operations, not save I/O.
    unknown=set(target['functions'].values())-(SAFE|{'itemopen','itemclose','rand','playsound','waittime'})
    if unknown:p.error('unreviewed source functions: '+', '.join(sorted(unknown)))
    rows=json.loads((ROOT/'work/translation/en'/(program+'.working.json')).read_text(encoding='utf-8'))
    assert set(target['english'])=={r['id'] for r in rows}
    wanted=[c for c,ids in target['ids_by_call'].items() if a.label_id in ids]
    assert len(wanted)==1 and target['functions'][wanted[0]]=='select'
    wanted=wanted[0]
    names=[v.text for v in literals((ROOT/'work/source/scripts/DEB2._SP').read_bytes())]
    assert len(names)==len(set(names)) and program in names
    spec={'START':specification('START',english,'l_demo2'),
          'DEBUG':specification('DEBUG',english,'deb1'),
          'table':dict(count=len(names),index=names.index(program))}
    choices=[int(v) for v in a.choices.split(',') if v]
    plan=dict(build=VERSION,program=program,source_sha256=target['source_sha256'],
              tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              label_id=a.label_id,target_call=hex(wanted),prior_choice_values=choices,
              expected_labels={key:target['english'][key] for key in target['ids_by_call'][wanted]},settle_polls=60,
              expected_native_labels=[encode_choice(target['english'][key])[0].decode('ascii') for key in target['ids_by_call'][wanted]],
              parameter_fixture=a.para_gen,
              n_sex_fixture=a.n_sex,
              scroll_down_presses=a.scroll_down,
              scroll_up_presses=a.scroll_up,
              confirm_id=a.confirm_id,
              prior_choices=[],captures=[],stop='Pending.',
              limits='Original DEBUG route, prior source-native choices; requested menu opens through original SELECT. Optional circle confirmation observes original GUI result writes before GUI close. No player-name fixture, source-PC/code/save edits or ordinary-route claim.')
    print(json.dumps(plan,indent=2),flush=True)
    if not a.write:return
    with record_run(a.output,plan), Remote(24643) as r, ExitStack() as cleanup:
        r.socket.settimeout(45);a.output.mkdir(parents=True)
        plan['scene_control']=enter(r,spec,program)
        if a.para_gen is not None:
            plan['runtime_parameter_fixture']=install_parameter(r,target,a.para_gen,cleanup)
            (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
        if a.n_sex is not None:
            plan['runtime_parameter_fixture']=install_parameter(r,target,a.n_sex,cleanup,variable='n_sex')
            (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
        for addr in (SELECT,SELECT2,PAD_RETURN):r.breakpoint(addr)
        tick=0;index=0
        for _ in range(50000):
            regs=r.run()
            if regs[PC]==PAD_RETURN:
                if tick%16<4:r.setreg(2,regs[2]|0x20)
                tick+=1
                if tick%600==0:print('Input polls',tick,flush=True)
                continue
            try:state=context(r,target)
            except ValueError:
                parent=context(r,spec['DEBUG'])
                if parent['function'] in ('select','select2'):
                    raise ValueError('Original route returned to DEBUG before requested menu; no menu pass.')
                raise
            call=state['pc']+target['base']-4
            assert target['functions'][call]==('select' if regs[PC]==SELECT else 'select2')
            if call==wanted:
                raw=target['raw']
                assert raw[call-6]==0x29 and raw[call-1]==0x80
                count,=struct.unpack_from('<I',raw,call-5)
                assert regs[4]==count and 1<=count<=32
                ptrs=struct.unpack('<'+'I'*count,r.read(regs[5],count*4))
                labels=[cstring(r,v,512).decode('ascii') for v in ptrs]
                assert labels==plan['expected_native_labels']
                if a.confirm_id is not None:
                    assert 1<=a.confirm_id<=count
                    assert regs[31]==VM_CALL_RETURN and regs[6]==state['code']+state['stack']
                    assert state['stack']%4==0
                    assert state['size']<=state['stack'] and state['stack']+4<=state['size']+state['stack_size']
                    output_pointer=regs[6]
                    assert output_pointer%4==0
                plan['native_argument_labels']=labels
                r.unbreak(SELECT);r.unbreak(SELECT2)
                for _ in range(plan['settle_polls']):
                    stopped=r.run()
                    if stopped[PC]!=PAD_RETURN:raise ValueError('Unexpected stop while original menu settles')
                r.unbreak(PAD_RETURN)
                pixels=capture(r,[0,0,1024,512])
                after=context(r,target,state['pointer'])
                if after['pc']!=state['pc'] or after['function']!='select':
                    raise ValueError('Requested SELECT advanced during capture; image is not a stable menu proof.')
                path=a.output/'menu-vram.png';vram16_png(pixels,str(path))
                plan['captures'].append(dict(file=path.name,raw_sha256=hashlib.sha256(pixels).hexdigest()))
                motions=[('down',0x4000,press) for press in range(a.scroll_down)]+[('up',0x1000,press) for press in range(a.scroll_up)]
                for direction,mask,press in motions:
                    r.breakpoint(PAD_RETURN)
                    for poll in range(16):
                        stopped=r.run()
                        assert stopped[PC]==PAD_RETURN
                        if poll<4:r.setreg(2,stopped[2]|mask)
                    r.unbreak(PAD_RETURN)
                    pixels=capture(r,[0,0,1024,512])
                    after=context(r,target,state['pointer'])
                    assert after['pc']==state['pc'] and after['function']=='select'
                    file=f'scroll{press+1}-vram.png' if direction=='down' else f'up{press+1}-vram.png'
                    path=a.output/file;vram16_png(pixels,str(path))
                    plan['captures'].append(dict(file=path.name,raw_sha256=hashlib.sha256(pixels).hexdigest(),direction=direction,direction_presses=press+1))
                if a.confirm_id is not None:
                    selected,=struct.unpack('<H',r.read(DIALOGUE_GP+0xDE8,2))
                    assert selected==a.confirm_id-1, 'native selected index differs before confirm'
                    native_count,=struct.unpack('<H',r.read(DIALOGUE_GP+0xDD8,2))
                    labels_pointer,ids_pointer=struct.unpack('<II',r.read(DIALOGUE_GP+0xDD0,8))
                    assert native_count==count
                    copied_pointers=struct.unpack('<'+'I'*count,r.read(labels_pointer,count*4))
                    assert [cstring(r,v,512).decode('ascii') for v in copied_pointers]==labels
                    native_ids=list(struct.unpack('<'+'h'*count,r.read(ids_pointer,count*2)))
                    assert native_ids==list(range(1,count+1))
                    confirm_entry=0x800244DC;confirm_return=0x80027CD4
                    original_exe=(ROOT/'work/source/d1/SLPS_008.44').read_bytes()
                    from vwf import BASE
                    for address,size in ((confirm_entry,0x38),(0x80027CB8,0x20)):
                        assert r.read(address,size)==original_exe[address-BASE:address-BASE+size]
                    r.breakpoint(confirm_entry);r.breakpoint(PAD_RETURN)
                    confirm_polls=0
                    for _ in range(1000):
                        stopped=r.run()
                        if stopped[PC]==PAD_RETURN:
                            assert confirm_polls<600, 'native GUI confirm input bound exhausted'
                            if confirm_polls%16<4:r.setreg(2,stopped[2]|0x20)
                            confirm_polls+=1
                            continue
                        assert stopped[PC]==confirm_entry
                        current_context,=struct.unpack('<I',r.read(VM_CONTEXT_PTR,4))
                        assert current_context==state['pointer'] and stopped[4]==a.confirm_id
                        assert stopped[31]==confirm_return
                        saved_output,=struct.unpack('<I',r.read(0x8006ADA4,4))
                        assert saved_output==output_pointer
                        confirm_stack=stopped[29]
                        after=context(r,target,state['pointer'])
                        assert after['pc']==state['pc'] and after['function']=='select'
                        r.unbreak(confirm_entry);r.unbreak(PAD_RETURN);r.breakpoint(confirm_return)
                        returned=r.run()
                        assert returned[PC]==confirm_return and returned[29]==confirm_stack
                        after=context(r,target,state['pointer'])
                        assert after['pc']==state['pc'] and after['function']=='select'
                        native_id,=struct.unpack('<i',r.read(output_pointer,4))
                        assert native_id==a.confirm_id
                        descriptor_name,record=struct.unpack('<II',r.read(MENU_RESULT_DESCRIPTOR,8))
                        registry_count,=struct.unpack('<H',r.read(VM_NUMERIC_COUNT,2))
                        assert cstring(r,descriptor_name)==b'result' and 0<registry_count<=1024
                        assert VM_NUMERIC_RECORDS<=record<VM_NUMERIC_RECORDS+registry_count*8 and (record-VM_NUMERIC_RECORDS)%8==0
                        shared_count,shared_value=struct.unpack('<Ii',r.read(record,8))
                        assert shared_count==1 and shared_value==native_id
                        plan['native_confirmation']=dict(selected_index=selected,output_pointer=hex(output_pointer),
                            actual_id=native_id,native_id_table=native_ids,shared_result_record=hex(record),shared_result=shared_value,
                            context=hex(current_context),source_pc=hex(after['pc']),input_polls=confirm_polls,
                            confirm_entry=hex(confirm_entry),confirm_return=hex(confirm_return),
                            method='Circle input through original GUI244DC. Saved output pointer and copied label/ID table validated; native output and shared result observed at27CD4 before GUI close. No target result/output write or PC skip.')
                        break
                    else:raise TimeoutError('Original native GUI confirmation not reached')
                    r.unbreak(confirm_return);r.unbreak(PAD_RETURN)
                    plan['stop']='Original requested menu captured and native confirmation ID verified; no later-branch/save claim.'
                else:
                    plan['stop']='Original requested menu captured, no confirm input or later-state claim.'
                break
            if index>=len(choices):raise ValueError('Explicit prior choice list exhausted')
            value=choices[index];index+=1
            function='select' if regs[PC]==SELECT else 'select2'
            if function=='select':assert 1<=value<=regs[4]
            shared=shared_menu_result(r,target,value)
            record=choose(r,target,function,regs[4],value);record['shared_result']=shared
            plan['prior_choices'].append(record)
            print('Prior choice',index,'=',value,'at',hex(call),flush=True)
        else:raise TimeoutError('Native menu observation bound exhausted')
    plan['restoration']='Native capture verified scratch/register restoration; owned breakpoints cleared and CPU resumed. Stop the isolated emulator after this test.'
    (a.output/'checks.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    print('Captured original native menu.',flush=True)


if __name__=='__main__':main()
