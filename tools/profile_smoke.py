"""Capture profile cards after their actual native attract-mode fade-in.

Start a muted project emulator at a fresh boot first. Default only previews.
Default observation sends no input. --from-title records guarded debug scene
control; scripts, save data and profile text are unchanged. Original voices
remain untranscribed. Introductory message callbacks precede the cards;
observe the timer reset after each LDBG load/fade-in instead.
"""

import argparse
import json
import os
import socket
import struct
import time
from pathlib import Path

from build import VERSION, function_refs
from debug import PC, PROFILE_TIMER, VM_CONTEXT_PTR, Remote
from dsstate import vram16_png
from extract_text import literals
from formats import members, script_chunks, unpack
from live_capture import capture
from profiles import load_cards

ROOT = Path(__file__).resolve().parents[1]


def card_sites():
    archive = (ROOT/'work/source/d1/SCRIPT.ARC').read_bytes()
    member = next(m for m in members(archive) if m.name == 'L_DEMO2._SP')
    source = unpack(archive[member.offset:member.offset+member.size])
    chunks = list(script_chunks(source))
    base = chunks[0][1]+6
    functions = sorted(function_refs(source, chunks).items())
    cards = {card['id']: card for card in load_cards()}
    sites = {}
    for literal in literals(source):
        name = literal.text.upper()+'._TI'
        if name not in cards:
            continue
        timer = next(offset for offset, function in functions
                     if offset > literal.offset and function == 'rsttimer')
        sites[timer+4-base] = dict(card=cards[name], marker=literal.text.encode('ascii')+b'\0',
                                  offset=literal.text_offset-base)
    if len(sites) != 16:
        raise ValueError('expected sixteen post-fade-in profile timer sites')
    return sites


def current_site(remote, sites, diagnostics=False):
    context, = struct.unpack('<I', remote.read(VM_CONTEXT_PTR, 4))
    if not 0x80000000 <= context < 0x801FFF80:
        return None
    data = remote.read(context, 0x80)
    size, = struct.unpack_from('<I', data, 0x20)
    code, = struct.unpack_from('<I', data, 0x28)
    pc, = struct.unpack_from('<I', data, 0x3C)
    site = sites.get(pc)
    if diagnostics:
        print('Timer context %08X code %08X size %X script-PC %X target %s' %
              (context, code, size, pc, site['card']['id'] if site else '-'), flush=True)
    if site and (site['offset']+len(site['marker']) <= size
                 and 0x80000000 <= code < code+size <= 0x80200000):
        actual = remote.read(code+site['offset'], len(site['marker']))
        if diagnostics:
            print('  Resource marker:', repr(actual), flush=True)
        if actual.lower() == site['marker'].lower():
            return site
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--port', type=int, default=int(os.environ.get('EBER_GDB_PORT', 24643)))
    parser.add_argument('--seconds', type=int, default=900)
    parser.add_argument('--diagnostics', action='store_true', help='print native timer contexts and candidate resource markers')
    parser.add_argument('--from-title', action='store_true', help='guarded debug scene preview through START, bypassing the opening wait')
    parser.add_argument('--group',type=int,choices=(0,1,2),help='preview one original cast group (requires --from-title)')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.group is not None and not args.from_title:
        parser.error('--group requires --from-title')
    if args.output.exists():
        parser.error('choose a new capture directory; existing evidence is retained')
    sites = card_sites()
    if args.group is not None:
        from demo_preview import group_parameters
        spec = group_parameters(args.group)
        selected = ((1,5),(6,11),(12,16))[args.group]
        sites = {pc:site for pc,site in sites.items() if selected[0] <= int(site['card']['id'][4:6]) <= selected[1]}
        print('Original group case:',spec,flush=True)
    expected_count = len(sites)
    print('Would capture %d LDBG cards at their verified post-fade-in timer resets.' % expected_count, flush=True)
    for pc, site in list(sites.items())[:3]:
        print(' ', site['card']['id'], 'script PC', hex(pc), 'marker', repr(site['marker']))
    print('Output:', args.output, flush=True)
    if args.from_title:
        print('Would use guarded native debug scene control to enter l_demo2 before observing cards.', flush=True)
    if not args.write:
        return
    observations = dict(build=VERSION, method='Native post-fade-in timer callback plus L_DEMO2 script-PC/resource checks; StoreImage/DrawSync with scratch/register restoration. Optional debug entry is recorded separately as scene_control.',
                        rectangle=[0, 0, 1024, 512], voice_transcription='Pending; no spoken wording inferred.', cards=[])
    deadline = time.monotonic() + args.seconds
    seen = set()
    connection_deadline = time.monotonic() + 45
    while True:
        try:
            remote = Remote(args.port)
            break
        except ConnectionRefusedError:
            if time.monotonic() >= connection_deadline:
                raise
            time.sleep(0.5)
    with remote:
        args.output.mkdir(parents=True, exist_ok=False)
        remote.socket.settimeout(40)
        if args.from_title:
            from demo_preview import enter_demo,select_group
            observations['scene_control'] = enter_demo(remote)
            if args.group is not None:
                observations['group_control'] = select_group(remote,args.group)
        remote.breakpoint(PROFILE_TIMER)
        callbacks = 0
        while len(seen) < len(sites) and time.monotonic() < deadline:
            try:
                registers = remote.run()
            except socket.timeout:
                registers = remote.interrupt()
                print('Waiting for profile timers; PC %08X, timer callbacks %d, cards %d/%d' % (registers[PC], callbacks, len(seen), expected_count), flush=True)
                continue
            if registers[PC] != PROFILE_TIMER:
                raise ValueError('unexpected native stop %08X' % registers[PC])
            callbacks += 1
            site = current_site(remote, sites, args.diagnostics)
            if not site or site['card']['id'] in seen:
                continue
            card = site['card']
            remote.unbreak(PROFILE_TIMER)
            print('Native text card:', card['id'], card['name'], flush=True)
            raw = capture(remote, [0, 0, 1024, 512])
            filename = card['id'][:-4]+'-vram.png'
            vram16_png(raw, str(args.output / filename))
            seen.add(card['id'])
            observations['cards'].append(dict(id=card['id'], name=card['name'], voice=card['voice'], file=filename))
            (args.output/'checks.json').write_text(json.dumps(observations, indent=2)+'\n', encoding='utf-8')
            remote.breakpoint(PROFILE_TIMER)
    if len(seen) != expected_count:
        raise TimeoutError('Only %d/%d profile cards observed; evidence retained' % (len(seen),expected_count))
    print('All %d requested profile cards captured; scratch/register restoration verified.'%expected_count, flush=True)


if __name__ == '__main__':
    main()
