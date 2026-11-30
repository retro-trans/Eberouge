"""Restore one source-bound affection cell for an isolated native letter preview."""
import hashlib
import struct

from build import named_refs
from debug import VM_NUMERIC_COUNT, VM_NUMERIC_RECORDS
from formats import script_chunks
from letter_smoke import context
from story_fixture import VM_HEAP

SOURCE='ceb466e200a89293a5f60b32455b0afb6c4e7339ccbb9f8f44dd4d2f666cc3c5'


def install_ferdene_affection(remote,spec,pointer,value,cleanup):
    if not 71<=value<=100:raise ValueError('explicit passing fixture must be71..100')
    assert hashlib.sha256(spec['raw']).hexdigest()==SOURCE
    state=context(remote,spec,pointer)
    if state['pc']!=0:raise ValueError('affection fixture requires original prefetch before opcode0')
    refs=[offset for offset,name in named_refs(spec['raw'],list(script_chunks(spec['raw'])),b'NVAR').items()
          if name=='koukando']
    assert min(refs)==0x1D
    indices={struct.unpack('<H',remote.read(state['code']+offset-spec['base'],2))[0] for offset in refs}
    count,=struct.unpack('<H',remote.read(VM_NUMERIC_COUNT,2))
    if len(indices)!=1:raise ValueError('affection bindings disagree')
    index=indices.pop()
    if not index<count<=1024:raise ValueError('affection registry index outside native bounds')
    record=VM_NUMERIC_RECORDS+index*8
    original_record=remote.read(record,8)
    elements,array=struct.unpack('<II',original_record)
    if elements!=13 or array%4 or not 0x80000000<=array<array+elements*4<=0x80200000:
        raise ValueError('expected initialized13-element native affection array')
    heap,=struct.unpack('<I',remote.read(VM_HEAP,4))
    if heap%4 or not 0x80000000<=heap<heap+16<=0x80200000:raise ValueError('invalid native heap handle')
    size,=struct.unpack('<I',remote.read(heap,4))
    end=heap+size
    if size<16 or end>0x80200000:raise ValueError('native heap extent outside2MB RAM')
    cursor=heap+8;owned=False;blocks=0
    while cursor<end:
        header,=struct.unpack('<I',remote.read(cursor,4))
        extent=header&~3;blocks+=1
        if extent<8 or extent%4 or cursor+extent>end:raise ValueError('malformed native heap block')
        if cursor+8==array:
            if not header&1 or elements*4>extent-8:raise ValueError('affection array allocation not owned/bounded')
            owned=True;break
        cursor+=extent
    if not owned:raise ValueError('affection pointer is not an allocated native heap payload')
    original_array=remote.read(array,elements*4);cell=array+8*4
    before=original_array[32:36];replacement=struct.pack('<i',value)
    metadata=dict(variable='koukando',element=8,source_threshold=70,explicit_fixture=value,
                  original_value=struct.unpack('<i',before)[0],index=index,record=hex(record),
                  array=hex(array),heap=hex(heap),validated_heap_blocks=blocks,
                  method='Original entry guard executes against one restored numeric-array cell; no story-PC/code edit.',
                  limit='DEBUG fixture only; not proof of an ordinary route, player state or save.')
    def restore():
        if remote.running:remote.interrupt()
        if remote.read(record,8)!=original_record:
            raise ValueError('affection record changed; refusing to write an unowned old cell')
        current=remote.read(array,elements*4)
        if current[32:36] not in (before,replacement):
            raise ValueError('affection fixture cell changed unexpectedly')
        if current[:32]+current[36:]!=original_array[:32]+original_array[36:]:
            raise ValueError('other affection cells changed before preview stop')
        remote.write(cell,before)
        if remote.read(array,elements*4)!=original_array:raise ValueError('affection array restoration failed')
        metadata['original_cell_and_array_restored']=True
    cleanup.callback(restore)
    remote.write(cell,replacement)
    if remote.read(cell,4)!=replacement:raise ValueError('affection fixture write did not verify')
    return metadata
