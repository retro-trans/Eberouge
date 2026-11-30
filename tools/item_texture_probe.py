"""Compare the live original item-frame texture after a native choice test."""
import argparse
import hashlib
import json
from pathlib import Path
from debug import Remote
from formats import members, unpack
from live_capture import capture, preflight
from tim import parse, to_image

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    assert not a.output.exists(), 'retain earlier evidence'
    arc = (ROOT / 'work/source/d1/PICWI.ARC').read_bytes()
    member = next(m for m in members(arc) if m.name == 'WITEM._TI')
    original = unpack(arc[member.offset:member.offset + member.size])
    tim = parse(original, 0)
    assert (tim['w'], tim['h'], tim['bpp']) == (96, 96, 4)
    expected = tim['data']
    assert len(expected) == 4608
    rect = [808, 400, 24, 96]  # Original initializer/uploader, not TIM header XY.
    print('Compare all 4608 original WITEM pixel bytes at', rect)
    print('Output:', a.output)
    with Remote(24643) as r:
        r.socket.settimeout(45)
        if not a.write:
            preflight(r)
            return
        actual = capture(r, rect)
    result = dict(rectangle=rect, original_tim_sha256=hashlib.sha256(original).hexdigest(),
                  expected_pixels_sha256=hashlib.sha256(expected).hexdigest(),
                  actual_pixels_sha256=hashlib.sha256(actual).hexdigest(),
                  compared_bytes=len(expected), differing_bytes=sum(x != y for x, y in zip(expected, actual)),
                  status='PASS' if actual == expected else 'FAIL',
                  method='Live native StoreImage/DrawSync. All scratch RAM and CPU registers restored and verified.',
                  limit='Original cached item-frame pixels only; no item popup, heap-pressure or physical-console claim.')
    a.output.mkdir(parents=True)
    (a.output / 'checks.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    (a.output / 'actual.bin').write_bytes(actual)
    to_image(dict(tim, data=actual)).save(a.output / 'actual.png')
    print(json.dumps(result, indent=2))
    assert actual == expected, 'original item-frame VRAM pixels differ'


if __name__ == '__main__':
    main()
