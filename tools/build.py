"""Build patched Eberouge PlayStation images from both original BINs."""

import argparse
import hashlib
import json
import shutil
import struct
import textwrap
from bisect import bisect_right
from pathlib import Path

from cdsector import make_form1
from creation import active_tabs, background_edits
from choice_layout import talk_skin, encode_choice
from disc import PAYLOAD, SECTOR, file_table, read_form1
from extract_text import literals, write_json
from formats import members, pack, replace_members, script_chunks, unpack
from profiles import background_edits as profile_edits
from letter_layout import apply as apply_letter_layout, lines as letter_lines
from title import patch_archives_members, title_background, title_buttons
from vwf import dialogue_pair, patched_exe, width
from textout_pairs import encode as pair_textout
from save_slot_fields import encode as save_slot_field
from debug_record_fields import encode as debug_record_field
from preserved_operands import for_source as preserved_for_source

VERSION = '0.1.30'
ARCHIVE_SHA256 = '6d06cedfffca38d38b4bdfff35274a8431b7d8ef5daad330b74ccadc88529aab'
DOUBLE_BYTE_TEXT = {'message', 'monologue', 'monologue0', 'serifu', 'serifu0', 'textout'}
ENDING_NAME_TABLE_LAST = 0x226
GENERATED_LABEL_MAPS = frozenset({'speaker-labels.en.json', 'scene-labels.en.json'})


def direct_latin_lines(data, literal, function, text, columns):
    """Break direct printed operands at spaces while retaining source row boundaries."""
    indent = text[:len(text) - len(text.lstrip(' '))]
    # Concatenated script values and the suffix of a runtime name splice need
    # their boundary spaces. A direct argument is pushed using opcode 28 00.
    push = data[literal.fixup + 4:literal.fixup + 6]
    if (len(text) <= columns or push != b'\x28\x00' or text.endswith(' ')
            or (function == 'textout' and 0 < len(indent) < 4)):
        return [text]
    return textwrap.wrap(text, width=columns, subsequent_indent=indent,
                         break_long_words=False, break_on_hyphens=False)


def named_refs(data, chunks, section):
    """Map bytecode references from a terminated name-and-offset table."""
    refs = {}
    for tag, position, size in chunks:
        if tag != section:
            continue
        end = position + size
        while position < end:
            terminator = data.index(0, position, end)
            name = data[position:terminator].decode('ascii')
            position = terminator + 1
            while position + 4 <= end:
                reference, = struct.unpack_from('<I', data, position)
                position += 4
                if not reference:
                    break
                refs[reference + 22] = name
        if position != end:
            raise ValueError(f'incomplete {section!r} record')
    return refs


def function_refs(data, chunks):
    return named_refs(data, chunks, b'FUNC')


def is_scene_caption(data, literal, shared):
    return (shared.get(literal.offset - 5) == 'scene'
            and data[literal.offset - 2:literal.offset] == b'\x79\x80'
            and data[literal.fixup + 4:literal.fixup + 7] == b'\x78\x80\x01')


def load_english(folder, *, exclude_names=()):
    english = {}
    # Public source releases keep one strip_jp export in public/. Local reviewed
    # slices remain the preferred source when available, without duplicate rows.
    if not any(folder.glob('*.en.json')) and (folder/'public').is_dir():
        folder=folder/'public'
    for path in sorted(folder.glob('*.en.json')):
        if path.name in exclude_names:
            continue
        rows = json.loads(path.read_text(encoding='utf-8'))
        for row, text in rows.items():
            script, _, _ = row.partition(':')
            translations = english.setdefault(script, {})
            if row in translations or not isinstance(text, str) or not text or not text.isascii():
                raise ValueError(f'invalid or duplicate translation {row} in {path.name}')
            translations[row] = text
    return english


def relocate(data, script, translations):
    """Append encoded strings to CODE and update their native pointer operands."""
    preserved = preserved_for_source(data, script)
    if preserved.keys() & translations.keys():
        raise ValueError(f'{script}: original-width technical data cannot be translated as prose')
    chunks = list(script_chunks(data))
    _, code_offset, code_size = chunks[0]
    if (code_size - 6) % 4:
        raise ValueError(f'{script} has an unaligned original CODE payload')
    base = code_offset + 6
    end = code_offset + code_size
    result = bytearray(data)
    pool = bytearray()
    locations = {}
    functions = function_refs(data, chunks)
    shared = named_refs(data, chunks, b'SVAR')
    call_offsets = sorted(functions)
    fit = []
    pending = set(translations)
    for literal in literals(data):
        if literal.text.startswith(('%v:', '%V:')) and len(literal.text.encode('cp932')) >= 40:
            raise ValueError(f'{script}: voice metadata exceeds the native inspection buffer')
        key = f'{script}:{literal.offset:05X}'
        if key not in translations:
            continue
        pending.remove(key)
        text = translations[key]
        index = bisect_right(call_offsets, literal.offset)
        function = functions[call_offsets[index]] if index < len(call_offsets) else ''
        if any(ord(ch) < 32 for ch in text):
            raise ValueError(f'invalid control byte in {key}')
        if key == 'COMRUN:00C06' and len(text) != 14:
            raise ValueError('the weekday lookup requires seven two-byte entries')
        ending_name = script == 'AFTER' and literal.offset <= ENDING_NAME_TABLE_LAST
        scene_caption = is_scene_caption(data, literal, shared)
        if scene_caption and len(text) > 14:
            raise ValueError(f'{key} exceeds the 112-pixel scene caption strip')
        packed = pair_textout(data, script, literal, function, text, translations)
        fixed_record = save_slot_field(data, script, literal, text)
        if fixed_record is None:
            fixed_record = debug_record_field(data, script, literal, text)
        if fixed_record is not None:
            encoded = fixed_record
        elif packed is not None:
            encoded, lines = packed
            fit.append(dict(id=key, function=function, glyphs=len(text), pixels=max(map(len,lines))*8,
                            lines=len(lines), detail=f'{len(lines)} packed narrow lines; native page/voice fit requires review'))
        elif not scene_caption and (function in DOUBLE_BYTE_TEXT or ending_name):
            columns = 18 if function == 'textout' else 16
            lines = letter_lines(data,script,literal,function,text)
            if key == 'ENEL104A:00461':
                if text != ' is right here!' or data[literal.fixup + 4:literal.fixup + 8] != bytes.fromhex('78010028'):
                    raise ValueError('Nelt runtime-name continuation differs from reviewed layout')
                # Keep the runtime name and complete predicate on separate rows.
                lines = ['', text[1:]]
            if key == 'FER104B:00681':
                if (text != 'This comic is really good. ' or function != 'message'
                        or data[literal.fixup+4:literal.fixup+6] != b'\x28\x00'):
                    raise ValueError('Ferdene native-argument layout differs from reviewed source')
                lines = direct_latin_lines(data,literal,function,text[:-1],columns)
                lines[-1] += ' '  # Preserve the frozen padding without splitting really.
            if lines is None:
                lines = direct_latin_lines(data, literal, function, text, columns)
            encoded = b'\n'.join(b''.join(dialogue_pair(ch) for ch in line) for line in lines)
            if len(text) > columns:
                fit.append(dict(id=key, function=function, glyphs=len(text), pixels=width(text),
                                lines=len(lines), detail=(f'{len(lines)} wrapped lines need timing review'
                                    if len(lines) > 1 else f'native renderer wraps after {columns} glyphs')))
        else:
            encoded = text.encode('ascii')
            if function == 'select':
                encoded, choice_rows, fits = encode_choice(text)
                if not fits:
                    raise ValueError(f'{key}: full choice exceeds the native bank; retain wording and extend the reviewed layout before building')
                if not fits or len(choice_rows)>1:
                    fit.append(dict(id=key,function=function,glyphs=len(text),pixels=max(map(len,choice_rows))*8,
                                    lines=len(choice_rows),detail=(f'{len(choice_rows)}-line choice requires native review' if fits
                                         else 'complete choice exceeds three-line layout; retain wording and review')))
            if script == 'CMAKE' and len(text) > 32:
                fit.append(dict(id=key, function=function, glyphs=len(text), pixels=len(text) * 8,
                                detail='exceeds provisional 256-pixel questionnaire text width'))
        if encoded not in locations:
            locations[encoded] = end + len(pool) - base
            pool.extend(encoded + b'\0')
        struct.pack_into('<I', result, literal.fixup, locations[encoded])
        # Opcode 10 skips these bytes. Zero the superseded string so built-image
        # coverage can tell replaced strings from the remaining source strings.
        result[literal.text_offset:literal.text_offset + literal.length] = b'\0' * literal.length
    if pending:
        raise ValueError(f'{script} has unknown translation IDs: {sorted(pending)[:5]}')
    # The VM puts its word stack directly after CODE, without rounding its
    # length. Every original payload is word aligned. Keep that invariant after
    # adding variable-length strings or native sw/lw instructions will fault.
    pool.extend(b'\0' * (-len(pool) % 4))
    struct.pack_into('<I', result, 4, len(data) - 8 + len(pool))
    struct.pack_into('<I', result, code_offset - 4, code_size + len(pool))
    compiled = bytes(result[:end] + pool + result[end:])
    return apply_letter_layout(data, compiled, script), fit


def script_archive(data, english):
    if hashlib.sha256(data).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('unrecognized SCRIPT.ARC revision')
    replacements = {}
    fit = []
    pending = set(english)
    for row in members(data):
        stem = Path(row.name).stem
        if stem not in english:
            continue
        pending.remove(stem)
        blob = data[row.offset:row.offset + row.size]
        original = unpack(blob)
        relocated, warnings = relocate(original, stem, english[stem])
        packed = pack(relocated, blob[4:8])
        if unpack(packed) != relocated:
            raise ValueError(f'compression round trip failed for {stem}')
        list(script_chunks(relocated))
        replacements[row.name] = packed
        fit.extend(warnings)
    if pending:
        raise ValueError(f'unknown translated files: {sorted(pending)}')
    return replace_members(data, replacements), fit


def update_disc(source, destination, replacements):
    """Write replacement files and update ISO extents and Mode 2 integrity bytes."""
    temporary = destination.with_suffix('.bin.part')
    shutil.copyfile(source, temporary)
    try:
        with temporary.open('r+b') as stream:
            rows = {entry['path']: entry for entry in file_table(stream)}
            stream.seek(0, 2)
            end = stream.tell() // SECTOR
            touched = {}
            for name, blob in replacements.items():
                entry = rows[name]
                lba = entry['lba'] if len(blob) <= entry['size'] else end
                count = (len(blob) + PAYLOAD - 1) // PAYLOAD
                if lba == end:
                    end += count
                for i in range(count):
                    existing_lba = entry['lba'] + min(i, (entry['size'] - 1) // PAYLOAD)
                    stream.seek(existing_lba * SECTOR + 16)
                    subheader = stream.read(4)
                    offset = i * PAYLOAD
                    payload = blob[offset:offset + PAYLOAD].ljust(PAYLOAD, b'\0')
                    if lba == entry['lba'] and read_form1(stream, lba + i, PAYLOAD) == payload:
                        continue
                    stream.seek((lba + i) * SECTOR)
                    stream.write(make_form1(lba + i, subheader, payload))
                if lba != entry['lba'] or len(blob) != entry['size']:
                    sector = entry['record_sector']
                    if sector not in touched:
                        touched[sector] = bytearray(read_form1(stream, sector, PAYLOAD))
                    record = entry['record_offset']
                    _dual(touched[sector], record + 2, lba)
                    _dual(touched[sector], record + 10, len(blob))
            if end != source.stat().st_size // SECTOR:
                touched[16] = bytearray(read_form1(stream, 16, PAYLOAD))
                _dual(touched[16], 80, end)
            for sector, payload in touched.items():
                stream.seek(sector * SECTOR + 16)
                subheader = stream.read(4)
                stream.seek(sector * SECTOR)
                stream.write(make_form1(sector, subheader, payload))
            patched = {entry['path']: entry for entry in file_table(stream)}
            for name, blob in replacements.items():
                entry = patched[name]
                if read_form1(stream, entry['lba'], entry['size']) != blob:
                    raise ValueError(f'image readback failed for {name}')
        temporary.replace(destination)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def _dual(data, offset, value):
    struct.pack_into('<I', data, offset, value)
    struct.pack_into('>I', data, offset + 4, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bin', nargs=2, type=Path)
    parser.add_argument('--translation', type=Path, default=Path('work/translation/en'))
    parser.add_argument('--output', type=Path, default=Path('work/output'))
    parser.add_argument('--write', action='store_true', help='write both patched BIN/CUEs')
    args = parser.parse_args()
    english = load_english(args.translation)
    with args.bin[0].open('rb') as stream:
        rows = {entry['path']: entry for entry in file_table(stream)}

        def file(name):
            entry = rows[name]
            return read_form1(stream, entry['lba'], entry['size'])

        scripts, fit = script_archive(file('SCRIPT.ARC'), english)
        backgrounds = background_edits()
        backgrounds['T_DES._TI'] = lambda data: title_background(data, VERSION)
        original_backgrounds = file('PICBG.ARC')
        backgrounds.update(profile_edits(original_backgrounds))
        picture_bg = patch_archives_members(original_backgrounds, backgrounds)
        picture_window = patch_archives_members(file('PICWI.ARC'),
                                                {'T_BTN._TI': title_buttons, 'ISELNAME._TI': active_tabs,
                                                 'WSELTALK._TI': talk_skin})
        exe = patched_exe(file('SLPS_008.44'))
    report = dict(version=VERSION, translated_operands=sum(map(len, english.values())),
                  translated_scripts=len(english), localized_profile_cards=16, render_checks=fit)
    print(json.dumps({key: val for key, val in report.items() if key != 'render_checks'}, indent=2))
    print(f'{len(fit)} rows require display-fit verification')
    for row in fit[:5]:
        print(row['id'], row['function'], row['glyphs'], row['detail'])
    if not args.write:
        return
    args.output.mkdir(parents=True, exist_ok=True)
    for number, original in enumerate(args.bin, 1):
        target = args.output / f'Eberouge (En) v{VERSION} (Disc {number}).bin'
        update_disc(original, target, {'SCRIPT.ARC': scripts, 'PICBG.ARC': picture_bg,
                                      'PICWI.ARC': picture_window, f'SLPS_008.4{3 + number}': exe})
        target.with_suffix('.cue').write_text(
            f'FILE "{target.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n', encoding='ascii')
        print(target)
    write_json(args.output / 'fit-report.json', report)


if __name__ == '__main__':
    main()
