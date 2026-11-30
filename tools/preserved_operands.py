"""Source-locked technical literals that must retain their original bytes."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from extract_text import literals

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / 'work/ui/preserved-script-data.json'


def review_specs(policy):
    """Allow frozen older single-review policies and explicit current reviews."""
    if 'reviews' in policy:
        if 'peer_receipt' in policy or not policy['reviews']:
            raise ValueError('ambiguous preserved-data review policy')
        return policy['reviews']
    return [dict(path=policy['peer_receipt'], sha256=policy['peer_receipt_sha256'],
                 fields_key='fields')]


def review_paths():
    return [ROOT / spec['path'] for spec in review_specs(json.loads(POLICY.read_text(encoding='utf-8')))]


@lru_cache(maxsize=1)
def records():
    if not POLICY.exists():
        raise ValueError('missing preserved-data source policy')
    policy = json.loads(POLICY.read_text(encoding='utf-8'))
    approved = {}
    for spec in review_specs(policy):
        if spec['fields_key'] not in ('fields', 'proposed_preserved_technical_fields'):
            raise ValueError('preserved-data review collection is not technical')
        receipt = ROOT / spec['path']
        receipt.resolve().relative_to((ROOT / 'docs/reviews').resolve())
        if hashlib.sha256(receipt.read_bytes()).hexdigest() != spec['sha256']:
            raise ValueError('preserved-data source review differs')
        reviewed = json.loads(receipt.read_text(encoding='utf-8'))
        for field in reviewed[spec['fields_key']]:
            if field['id'] in approved:
                raise ValueError('duplicate preserved-data reviewed field')
            approved[field['id']] = (field, reviewed['inputs'])
    result = {}
    for row in policy['records']:
        if row['id'] in result or len(bytes.fromhex(row['encoded_hex'])) != row['bytes']:
            raise ValueError('invalid preserved-data record')
        field, inputs = approved.get(row['id'], (None, {}))
        source = 'work/source/scripts/' + row['id'].split(':')[0] + '._SP'
        if (field is None or field['data_bytes'] != row['bytes']
                or field['original_encoded_hex'] != row['encoded_hex']
                or inputs.get(source) != row['source_sha256']):
            raise ValueError('preserved-data policy differs from the reviewed classification')
        result[row['id']] = row
    if result.keys() != approved.keys():
        raise ValueError('preserved-data policy is missing reviewed fields')
    return result


def for_source(data, script):
    selected = {key: row for key, row in records().items() if key.split(':')[0] == script}
    if not selected:
        return selected
    digest = hashlib.sha256(data).hexdigest()
    slots = {f'{script}:{slot.offset:05X}': slot for slot in literals(data)}
    for key, row in selected.items():
        slot = slots.get(key)
        if (digest != row['source_sha256'] or slot is None or slot.length != row['bytes']
                or slot.text.encode('cp932').hex() != row['encoded_hex']):
            raise ValueError('preserved-data source bytes differ: ' + key)
    return selected
