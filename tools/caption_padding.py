"""Restore approved scene-caption alignment spaces; default previews only.

Only values with exactly the same stripped wording may change. Meaning/name
differences are rejected for review. Run after agent meaning corrections.
"""
import argparse
import json
from pathlib import Path


def normalize(directory,baseline,write=False):
    expected=json.loads((baseline/'scene-labels.en.json').read_text(encoding='utf-8'))
    plans=[]
    pending=[]
    for path in sorted(directory.glob('*.en.json')):
        if path.name in ('scene-labels.en.json','speaker-labels.en.json'):
            continue
        rows=json.loads(path.read_text(encoding='utf-8'))
        changes=[]
        for key,current in rows.items():
            if key not in expected or current==expected[key]:
                continue
            wanted=expected[key]
            if current.strip()!=wanted.strip():
                raise ValueError('caption wording differs; source review required: '+key)
            if not wanted.isascii() or len(wanted)>14:
                raise ValueError('approved caption exceeds native strip: '+key)
            change=dict(id=key,before=current,after=wanted,reason='Restore pre-reviewed leading alignment spaces; caption wording unchanged.')
            changes.append(change)
        plans.extend(changes)
        if changes:
            pending.append((path,rows,changes))
    for change in plans[:10]:
        print(change['id'],repr(change['before']),'->',repr(change['after']))
    print('Caption-only alignment corrections:',len(plans))
    if write:
        for path,rows,changes in pending:
            for change in changes:
                rows[change['id']]=change['after']
            path.write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    if write and plans:
        (directory/'caption-padding-fixes.json').write_text(json.dumps(plans,indent=2)+'\n')
    return plans


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--baseline',type=Path,default=Path('work/translation/en'))
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    normalize(args.directory,args.baseline,args.write)
