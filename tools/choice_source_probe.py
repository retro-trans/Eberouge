"""Audit every original SELECT argument and current compiled choice bound."""
import argparse
import hashlib
import json
import struct
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from build import VERSION, function_refs, named_refs, load_english
from choice_layout import encode_choice
from extract_text import literals
from formats import script_chunks

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    english = load_english(ROOT / 'work/translation/en')
    programs = sorted((ROOT / 'work/source/scripts').glob('*._SP'))
    total = calls_count = translated = untranslated = max_source_units = 0
    lines_count = Counter()
    source_hashes = {}
    for path in programs:
        raw = path.read_bytes()
        chunks = list(script_chunks(raw))
        funcs = function_refs(raw, chunks)
        calls = sorted(funcs)
        associated = {c: [] for c in calls if funcs[c] == 'select'}
        for lit in literals(raw):
            index = bisect_right(calls, lit.offset)
            if index < len(calls) and calls[index] in associated:
                associated[calls[index]].append(lit)
        for offset in named_refs(raw, chunks, b'SVAR'):
            index = bisect_right(calls, offset)
            assert index == len(calls) or calls[index] not in associated, (path.name, hex(offset))
        for call, args in associated.items():
            assert raw[call-6] == 0x29 and raw[call-1] == 0x80
            argc, = struct.unpack_from('<I', raw, call-5)
            assert argc == len(args) and 1 <= argc <= 32
            # Complete contiguous literal/push sequence ends immediately at argc;
            # no concatenation, variable push or other operation intervenes.
            assert all(left.fixup+6 == right.offset for left,right in zip(args,args[1:]))
            assert args[-1].fixup+6 == call-6
            calls_count += 1
            for lit in args:
                assert raw[lit.fixup+4:lit.fixup+6] == b'\x28\x00'
                max_source_units = max(max_source_units, lit.length)
                total += 1
                key = f'{path.stem}:{lit.offset:05X}'
                text = english.get(path.stem, {}).get(key)
                if text is None:
                    untranslated += 1
                    assert lit.length <= 20
                else:
                    translated += 1
                    compiled, lines, fits = encode_choice(text)
                    assert fits and compiled.replace(b'\n', b' ') == text.encode('ascii')
                    lines_count[len(lines)] += 1
        source_hashes[path.name] = hashlib.sha256(raw).hexdigest()
    result = dict(build=VERSION, source_programs=len(programs), select_calls=calls_count,
                  static_direct_arguments=total, translated=translated, untranslated=untranslated,
                  translated_line_counts=dict(sorted(lines_count.items())), source_max_eight_pixel_units=max_source_units,
                  variable_references_associated_with_select=0, unsupported=0,
                  method='All original SELECT argument counts exactly match contiguous direct28/00 literal pushes ending immediately at argc setup, with no intervening join or variable operation. No SVAR reference is associated with SELECT. Original CP932 byte widths bound untranslated labels; every translated label preserves all characters through reversible space/LF compilation.',
                  limits='This audits current original SELECT arguments only. Other UI, future source changes, actual menu rendering, heap pressure and physical-console behavior remain separate checks.',
                  source_hashes=source_hashes)
    print(json.dumps({k:v for k,v in result.items() if k!='source_hashes'}, indent=2))
    if a.write:
        (ROOT / f'docs/reviews/v{VERSION}-choice-source-audit.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
