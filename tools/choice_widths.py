"""Audit approved SELECT text against the native three-line choice layout."""
import argparse
import json
from bisect import bisect_right
from pathlib import Path

from build import VERSION, function_refs, load_english
from extract_text import literals
from formats import script_chunks
from choice_layout import encode_choice,ASCII_COLUMNS,MAX_LINES

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    flags = []
    examined = 0
    for program, english in load_english(ROOT / 'work/translation/en').items():
        data = (ROOT / 'work/source/scripts' / (program + '._SP')).read_bytes()
        functions = function_refs(data, list(script_chunks(data)))
        calls = sorted(functions)
        for literal in literals(data):
            identity = f'{program}:{literal.offset:05X}'
            if identity not in english:
                continue
            index = bisect_right(calls, literal.offset)
            if index == len(calls) or functions[calls[index]] != 'select':
                continue
            text = english[identity]
            assert text.isascii()
            examined += 1
            if len(text) > ASCII_COLUMNS:
                encoded,lines,fits=encode_choice(text)
                flags.append(dict(id=identity, text=text, minimum_pixels=len(text) * 8,
                                  content_pixels=ASCII_COLUMNS*8, source_call=hex(calls[index]),
                                  native_text=encoded.decode('ascii'),lines=lines,
                                  line_pixels=[len(line)*8 for line in lines],fits_layout=fits))
    result = dict(build=VERSION, static_select_literals_examined=examined,
                  labels_requiring_wrap=len(flags),fit_count=sum(r['fits_layout'] for r in flags),max_lines=MAX_LINES,
                  triple_line_count=sum(len(r['lines'])==3 for r in flags),
                  unsupported_count=sum(not r['fits_layout'] for r in flags),flags=flags,
                  limits='This scans individual original literals associated with SELECT, as used by the build. The separate source-wide choice_source_probe audits all current SELECT argument shapes and confirms direct static literals without associated SVAR references. Only wrapping spaces become LF; frozen wording is unchanged. Other UI, future argument shapes and actual rendering require separate checks.')
    print('Static SELECT operands:', examined, 'require wrapping:', len(flags),'unsupported:',result['unsupported_count'])
    for row in flags[:5]:
        print(row['id'], repr(row['text']), row['minimum_pixels'])
    if args.write:
        path = ROOT / 'work/ui/choice-widths.json'
        path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
