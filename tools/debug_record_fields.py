"""Typed English aliases for three original fixed-width DEBUG card records.

The map separator before the five digits is metadata, not a twelfth glyph.
The original native consumer requires six nickname cells and five date cells.
"""
import hashlib

SOURCE_SHA256 = 'd4c77237a4c4a16238cae8eb3be8b5eb1037f79f1d0b7de24155e1293b1f4254'
FIELDS = {
    0x2E8B: ('Nack 1 11111', '83698362834e81698250816a82508250825082508250', '78800111dd2f0000210000000000'),
    0x2F1B: ('Nack 2 22222', '83698362834e81698251816a82518251825182518251', '78800111dd2f0000210000000000'),
    0x2FAB: ('Nack 3 33333', '83698362834e81698252816a82528252825282528252', '78800111dd2f000011dd2f000015'),
}


def encode(data, script, literal, text):
    if script != 'DEBUG' or literal.offset not in FIELDS:
        return None
    expected, original, tail = FIELDS[literal.offset]
    if (hashlib.sha256(data).hexdigest() != SOURCE_SHA256 or text != expected
            or literal.length != 22 or literal.text.encode('cp932').hex() != original
            or data[literal.fixup + 4:literal.fixup + 18].hex() != tail):
        raise ValueError(f'DEBUG:{literal.offset:05X}: typed card record differs from approved contract')
    nickname, digits = text[:6], text[7:]
    assert text[6] == ' ' and len(nickname) == 6 and len(digits) == 5
    fullwidth = ''.join('\u3000' if ch == ' ' else chr(ord(ch) + 0xFEE0) for ch in nickname)
    original_bytes = bytes.fromhex(original)
    encoded = fullwidth.encode('cp932') + original_bytes[12:]
    assert len(encoded) == 22
    assert original_bytes[12:].decode('cp932') == ''.join(chr(ord(ch) + 0xFEE0) for ch in digits)
    return encoded
