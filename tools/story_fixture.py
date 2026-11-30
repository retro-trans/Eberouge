"""Source-bound temporary player-name array for controlled native previews.

The CLI runs isolated original-native CPU proofs. story_smoke uses the callable
helpers with an explicit player fixture; original records and allocations are restored.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from debug import PC, PAD_RETURN, VM_PREFETCH
from letter_smoke import context
from live_capture import SCRATCH,SCRATCH_SIZE,STUB,STACK_TOP
from build import named_refs
from formats import script_chunks
from vwf import dialogue_pair

ROOT=Path(__file__).resolve().parents[1]
STRING_COUNT=0x8017B88E
STRING_RECORDS=0x8017D890
VM_HEAP=0x8017B880
ALLOCATE=0x8004B7D0
FREE=0x8004B898

def halt_at_entry(remote,spec):
    """Reach the original opcode fetch before any target instruction executes."""
    fetch=0x8004E9D0
    remote.breakpoint(VM_PREFETCH);remote.breakpoint(PAD_RETURN)
    for _ in range(10000):
        registers=remote.run()
        if registers[PC]==PAD_RETURN:continue
        if registers[PC]!=VM_PREFETCH:raise ValueError('unexpected stop before target entry')
        try:state=context(remote,spec,registers[4])
        except ValueError:continue
        if state['pc']!=0:raise ValueError('target source has already executed; entry fixture refused')
        remote.unbreak(VM_PREFETCH);remote.unbreak(PAD_RETURN)
        if remote.read(fetch-8,12)!=bytes.fromhex('0780013cd0ad26ac00004290'):
            raise ValueError('original opcode-fetch prefix differs')
        remote.breakpoint(fetch);stopped=remote.run();remote.unbreak(fetch)
        if not (stopped[PC]==fetch and stopped[4]==stopped[5]==state['pointer']
                and stopped[6]==0 and stopped[2]==state['code']):
            raise ValueError('original opcode-fetch registers differ')
        return state
    raise TimeoutError('original target opcode-zero entry not reached')

def native_leaf_call(remote,address,a0,a1):
    """Invoke only the two inspected leaf heap functions at an existing halt."""
    if address not in (ALLOCATE,FREE) or remote.running:
        raise ValueError('only stopped-core native allocator/free calls are allowed')
    registers=remote.regs();backup=remote.read(SCRATCH,SCRATCH_SIZE)
    if any(backup):raise ValueError('reserved scratch is occupied')
    # Both original functions are leaf routines: no stack use, no nested calls.
    stub=struct.pack('<II',0x0C000000|((address>>2)&0x03FFFFFF),0)
    stop=STUB+len(stub)
    if stop in remote.breakpoints:raise ValueError('scratch return breakpoint already owned')
    remote.breakpoint(stop)
    try:
        remote.write(STUB,stub)
        remote.setreg(4,a0);remote.setreg(5,a1);remote.setreg(29,STACK_TOP)
        remote.setreg(PC,STUB)
        result=remote.run()
        if result[PC]!=stop:raise ValueError('native heap call did not reach scratch return')
        if remote.read(STUB,len(stub))!=stub:raise ValueError('native leaf call damaged stub')
        value=result[2]
    finally:
        if remote.running:remote.interrupt()
        remote.write(SCRATCH,backup)
        for index in range(1,35):remote.setreg(index,registers[index])
        remote.setreg(PC,registers[PC]);remote.unbreak(stop)
        restored=remote.regs()
        if restored[1:35]!=registers[1:35] or restored[PC]!=registers[PC]:
            raise ValueError('native heap call register restoration failed')
        if remote.read(SCRATCH,SCRATCH_SIZE)!=backup:raise ValueError('native heap call scratch restoration failed')
    return value

def install_player_fixture(remote,spec,name,cleanup,forms=4,context_pointer=None):
    """Install before first p_name access; caller retains cleanup for whole preview.

    All fixture forms intentionally equal the explicit name. Four is the ordinary
    preview default; nine covers formal form8 and thirteen covers source form12. This does not
    exercise native name input, derive a surname, or claim an ordinary save name.
    """
    if not name or not 1<=len(name)<=12 or not name.isascii() or not name.isalnum():
        raise ValueError('explicit1-12 ASCII alphanumeric player fixture required')
    if forms not in (4,9,13):raise ValueError('only native-proven four/nine/thirteen-form fixtures are supported')
    state=context(remote,spec,context_pointer) if context_pointer is not None else context(remote,spec)
    refs=[offset for offset,name in named_refs(spec['raw'],list(script_chunks(spec['raw'])),b'SVAR').items() if name=='p_name']
    if not refs:raise ValueError('source has no p_name binding')
    if state['pc']+spec['base']-4>=min(refs):
        raise ValueError('player fixture must be installed before any source p_name access')
    source_elements=[]
    for offset in refs:
        if (spec['raw'][offset-7:offset-5]!=b'\x21\x00' or spec['raw'][offset-1]!=0x71
                or spec['raw'][offset+2]!=0):
            raise ValueError('p_name source element expression is not a verified immediate')
        element,=struct.unpack_from('<I',spec['raw'],offset-5)
        if element>=forms:raise ValueError('p_name source reads beyond explicit fixture elements')
        source_elements.append(element)
    indices={struct.unpack('<H',remote.read(state['code']+offset-spec['base'],2))[0] for offset in refs}
    count,=struct.unpack('<H',remote.read(STRING_COUNT,2))
    if len(indices)!=1:raise ValueError('p_name live bindings disagree')
    index=indices.pop()
    if not index<count<=1024:raise ValueError('p_name binding outside string registry')
    record=STRING_RECORDS+index*8;original=remote.read(record,8)
    heap,=struct.unpack('<I',remote.read(VM_HEAP,4))
    if heap%4 or not 0x80000000<=heap<heap+16<=0x80200000:raise ValueError('VM heap handle outside2MB RAM')
    heap_size,=struct.unpack('<I',remote.read(heap,4))
    if heap_size<144 or heap+heap_size>0x80200000:raise ValueError('VM heap extent outside2MB RAM')
    pointer=native_leaf_call(remote,ALLOCATE,heap,128)
    if pointer%4 or not heap+16<=pointer<pointer+128<=heap+heap_size:
        raise ValueError('native allocation failed or returned outside2MB RAM')
    active=[True]
    replacement=struct.pack('<II',forms,pointer)
    metadata=dict(value=name,fixture_form_count=forms,all_forms_equal_explicit_fixture=True,source_offsets=[hex(x) for x in refs],
      source_elements=sorted(set(source_elements)),
      index=index,record=hex(record),original_record=list(struct.unpack('<II',original)),heap=hex(heap),allocation=hex(pointer),
      method='Temporary source-bound p_name shared STRING record; original native VM allocator/free; all CPU registers and reserved scratch restored after each leaf call.',
      limit='Controlled DEBUG fixture only. No native name-editor/default/save claim. Cleanup after a fault requires stopping the isolated project; no resumed-route claim.')
    def restore():
        if not active[0]:return
        if remote.running:remote.interrupt()
        current=remote.read(record,8)
        metadata['record_before_restore']=list(struct.unpack('<II',current))
        remote.write(record,original)
        if remote.read(record,8)!=original:raise ValueError('p_name original record restoration failed')
        if current not in (original,replacement):
            active[0]=False
            metadata['allocation_ownership_unverified']=True
            raise ValueError('player fixture record changed; original restored, uncertain allocation not freed')
        native_leaf_call(remote,FREE,heap,pointer)
        metadata['original_record_restored']=True;metadata['native_allocation_freed']=True
        active[0]=False
    cleanup.callback(restore)
    encoded=b''.join(dialogue_pair(character) for character in name)+b'\0'
    payload=struct.pack('<'+'I'*forms,*[pointer+forms*4]*forms)+encoded
    assert len(payload)<=128
    remote.write(pointer,payload+bytes(128-len(payload)))
    remote.write(record,replacement)
    if remote.read(record,8)!=replacement or remote.read(pointer,128)!=payload+bytes(128-len(payload)):
        raise ValueError('p_name array fixture write did not verify')
    metadata['active_record']=[forms,pointer]
    return restore,metadata

def cpu_proof():
    from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_GP,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_V0
    exe=(ROOT/'work/source/d1/SLPS_008.44').read_bytes()
    digest=hashlib.sha256(exe).hexdigest()
    assert digest=='db274371c852e3bf57d72cee770a8d9cd3824b73a0a8d534172fe105dda4cd5d'
    cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);cpu.mem_map(0,0x200000)
    address,length=struct.unpack_from('<II',exe,0x18);cpu.mem_write(address&0x1FFFFF,exe[2048:2048+length])
    def write(address,data):cpu.mem_write(address&0x1FFFFF,data)
    def read(address,size):return bytes(cpu.mem_read(address&0x1FFFFF,size))
    sentinel=0x80012300;heap=0x80090000;record=STRING_RECORDS+7*8
    cpu.reg_write(UC_MIPS_REG_GP,0x80069E68);cpu.reg_write(UC_MIPS_REG_SP,0x801F0000)
    visited=[]
    def hook(cpu,address,size,data):
        if address==sentinel:cpu.emu_stop()
        if address in (ALLOCATE,FREE,0x800501A0):visited.append(hex(address))
    cpu.hook_add(UC_HOOK_CODE,hook)
    def invoke(address,a0,a1):
        cpu.reg_write(UC_MIPS_REG_A0,a0);cpu.reg_write(UC_MIPS_REG_A1,a1);cpu.reg_write(UC_MIPS_REG_RA,sentinel)
        cpu.emu_start(address,sentinel+4,count=10000)
        return cpu.reg_read(UC_MIPS_REG_V0)
    # One original last free block in a synthetic4096-byte heap.
    write(heap,struct.pack('<4I',4096,heap+8,4090,0))
    write(record,struct.pack('<II',1,0xFFFFFFFF))
    cell=invoke(0x800501A0,record,0)
    assert cell==record+4 and read(cell,4)==bytes.fromhex('ffffffff')
    original=read(record,8);encoded=b''.join(dialogue_pair(c) for c in 'Qualenac')+b'\0'
    cases={}
    for forms in (4,9,13):
        pointer=invoke(ALLOCATE,heap,128)
        assert pointer==heap+16 and struct.unpack('<I',read(pointer-8,4))[0]&1
        write(pointer,struct.pack('<'+'I'*forms,*[pointer+forms*4]*forms)+encoded)
        write(record,struct.pack('<II',forms,pointer));elements=[]
        for index in range(forms):
            cell=invoke(0x800501A0,record,index)
            value=struct.unpack('<I',read(cell,4))[0]
            assert cell==pointer+index*4 and read(value,len(encoded))==encoded
            elements.append(dict(index=index,cell=hex(cell),value=hex(value)))
        write(record,original);invoke(FREE,heap,pointer)
        assert read(record,8)==original
        assert struct.unpack('<II',read(heap+8,8))==(4090,0)
        cases[forms]=elements
    return dict(status='Original native CPU proof passed.',original_exe_sha256=digest,
      unset_scalar=dict(getter_returns_cell=hex(record+4),preserved_value='0xFFFFFFFF'),
      native_heap_allocation=hex(pointer),fixture_elements=cases[4],nine_form_fixture_elements=cases[9],thirteen_form_fixture_elements=cases[13],
      restoration='Original8-byte record restored; native free coalesced allocation to original free block.',visited=visited,
      limits='Synthetic heap inside2MB RAM. Executes original allocator, generic getter and free. No emulator connection, source script, menu, renderer, name-editor or hardware pass.')

def binding_fixture_proof():
    from contextlib import ExitStack
    class Memory:
        def __init__(self):self.data={};self.running=False
        def read(self,address,size):return bytes(self.data.get(address+i,0) for i in range(size))
        def write(self,address,data):
            for i,byte in enumerate(data):self.data[address+i]=byte
    raw=(ROOT/'work/source/scripts/EVELT109._SP').read_bytes();base=list(script_chunks(raw))[0][1]+6
    code=0x801C1774;remote=Memory();index=9;record=STRING_RECORDS+index*8;pointer=0x80090010
    refs=[offset for offset,name in named_refs(raw,list(script_chunks(raw)),b'SVAR').items() if name=='p_name']
    for offset in refs:remote.write(code+offset-base,struct.pack('<H',index))
    remote.write(STRING_COUNT,struct.pack('<H',20));remote.write(VM_HEAP,struct.pack('<I',0x80090000))
    remote.write(0x80090000,struct.pack('<I',4096))
    original=struct.pack('<II',1,0xFFFFFFFF);remote.write(record,original)
    original_context=globals()['context'];original_call=globals()['native_leaf_call'];calls=[]
    globals()['context']=lambda remote,spec:dict(code=code,pc=0x14C)
    def invoke(remote,address,a0,a1):
        calls.append([hex(address),hex(a0),hex(a1)])
        return pointer if address==ALLOCATE else 0
    globals()['native_leaf_call']=invoke
    try:
        with ExitStack() as cleanup:
            restore,metadata=install_player_fixture(remote,dict(raw=raw,base=base),'Qualenac',cleanup)
            assert remote.read(record,8)==struct.pack('<II',4,pointer)
            assert metadata['source_elements']==[0,3]
            assert len(metadata['source_offsets'])==42
            for element in range(4):assert struct.unpack('<I',remote.read(pointer+element*4,4))[0]==pointer+16
        assert remote.read(record,8)==original
        assert calls==[[hex(ALLOCATE),'0x80090000','0x80'],[hex(FREE),'0x80090000',hex(pointer)]]
        return dict(status='Actual install/cleanup source-binding proof passed against fake RAM.',
          refs_checked=len(refs),source_elements=metadata['source_elements'],record_restored=True,heap_calls=calls,
          limits='Native leaf invocation stubbed in this Python-only case; native allocator/getter/free separately executed by CPU proof.')
    finally:globals()['context']=original_context;globals()['native_leaf_call']=original_call

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');parser.add_argument('--output',type=Path);args=parser.parse_args()
    if args.write and (args.output is None or args.output.exists()):parser.error('--write requires a new --output path')
    report=cpu_proof();report['actual_source_binding_proof']=binding_fixture_proof();print(json.dumps(report,indent=2))
    if args.write:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
