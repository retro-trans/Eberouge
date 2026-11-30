"""Encode six empty save-slot labels consumed as fixed 22-byte records.

SaveLoadInit splits these records at byte offsets 12, 14 and 18. Eleven ASCII
hyphens leave its later slices reading stale stack bytes. Preserve the original
eleven fullwidth minus glyphs; this is a display record, not ordinary prose.
"""

import hashlib

SOURCE_HASHES = {
    'SAVE': 'f37b9ed02c6bad2b7e0cc9b6ac978bc182900324ea908b403dabef02db5ac0b0',
    'LOAD': '8e0251f13dc6090b6b8936902d94c57ea78a401b0aef87eb087c266195b39414',
}
OFFSETS = {'SAVE': {0x86F, 0x8CA, 0x925}, 'LOAD': {0x42E, 0x4AA, 0x526}}


def encode(data, script, literal, text):
    """Return the original-width record only at the six source-locked sites."""
    if literal.offset not in OFFSETS.get(script, set()):
        return None
    if (hashlib.sha256(data).hexdigest() != SOURCE_HASHES[script]
            or text != '-----------' or literal.text != '\uff0d' * 11
            or literal.length != 22
            or data[literal.fixup + 4:literal.fixup + 7] != bytes.fromhex('788001')):
        raise ValueError(f'{script}:{literal.offset:05X}: fixed save-slot record differs from reviewed source')
    encoded = bytes.fromhex('817c') * 11
    if literal.text.encode('cp932') != encoded:
        raise ValueError('fixed save-slot glyph encoding differs')
    return encoded
