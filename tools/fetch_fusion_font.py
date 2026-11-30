"""Fetch pinned official Fusion Pixel Font releases; default is read-only."""
import argparse,hashlib,json,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION='2026.11.10'
ASSETS={12:('aa6b4da3f80d95af45f41d74b37db0fa3a832d7f428adeb7234b4758d50bbae9',51250684),
        10:('cccdaef5abca366b014895981c1856e7831e617a0cff7f2326515848fd5c0935',28616860),
        8:('b77e3921c88a16d476cd4f3fd89ba12ddf13c2122d3bc03890fcfcd9ca05e67c',25611893)}
OUT=ROOT/'tools/fonts/fusion-pixel'

def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    plan=[]
    for size,(sha,length) in ASSETS.items():
        name=f'fusion-pixel-font-{size}px-proportional-ttf-v{VERSION}.zip'
        plan.append({'size':size,'url':f'https://github.com/TakWolf/fusion-pixel-font/releases/download/{VERSION}/{name}',
                     'zip':str(ROOT/'incoming/fusion-pixel'/name),'sha256':sha,'bytes':length})
    print(json.dumps({'assets':plan,'target':str(OUT),'scope':'Official fonts and licenses only; no game data changes.'},indent=2),flush=True)
    if not a.write:return
    OUT.mkdir(parents=True,exist_ok=True);receipt=[]
    for row in plan:
        dest=Path(row['zip']);dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():
            temp=dest.with_suffix('.zip.part');assert not temp.exists()
            with urllib.request.urlopen(row['url']) as response,temp.open('wb') as f:
                while True:
                    b=response.read(1048576)
                    if not b:break
                    f.write(b)
            assert temp.stat().st_size==row['bytes'] and hashlib.sha256(temp.read_bytes()).hexdigest()==row['sha256']
            temp.replace(dest)
        assert hashlib.sha256(dest.read_bytes()).hexdigest()==row['sha256']
        with zipfile.ZipFile(dest) as z:
            names=z.namelist();selected=[n for n in names if n.endswith('.ttf') and 'latin' in n.lower()]
            assert len(selected)==1,selected
            for source in selected+[n for n in names if not n.endswith('/') and ('license' in n.lower() or Path(n).name.lower().startswith('ofl'))]:
                assert not Path(source).is_absolute() and '..' not in Path(source).parts
                target=OUT/str(row['size'])/source;target.resolve().relative_to(OUT.resolve())
                target.parent.mkdir(parents=True,exist_ok=True);data=z.read(source)
                if target.exists():assert target.read_bytes()==data
                else:target.write_bytes(data)
            receipt.append(dict(row,font=Path(selected[0]).name,font_sha256=hashlib.sha256(z.read(selected[0])).hexdigest()))
        print('Fetched',row['size'],'px proportional Latin font',flush=True)
    (OUT/'upstream.json').write_text(json.dumps({'repository':'https://github.com/TakWolf/fusion-pixel-font','version':VERSION,'assets':receipt},indent=2)+'\n')

if __name__=='__main__':main()
