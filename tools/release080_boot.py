"""Fresh muted native title check using the unchanged43 engine's FWF6 guard."""
import argparse,json,os,struct
from pathlib import Path
from PIL import Image
from meadow43_runtime import configure
from debug import Remote,PAD_RETURN,PC,TITLE_SELECT
from boot_smoke import reach
from tim import rgb
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args();print(json.dumps({'output':str(a.output),'scope':'Fresh native title/footer in both buffers; unchanged43 engine guard; no user emulator or saves.'},indent=2))
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True);scope=configure()
    with Remote(int(os.environ.get('EBER_GDB_PORT',24653))) as r:
        r.socket.settimeout(45)
        reach(r,TITLE_SELECT,0x800);scope['preflight'](r);r.unbreak(PAD_RETURN);data=scope['capture']['capture'](r,[0,0,1024,512]);im=Image.new('RGB',(1024,512));im.putdata([rgb(v[0]) for v in struct.iter_unpack('<H',data)])
        for n,y in [(1,0),(2,240)]:im.crop((0,y,320,y+224)).save(a.output/f'title-{n}.png')
    (a.output/'checks.json').write_text(json.dumps({'version':'0.8.0','fresh_boot':True,'engine_exact43_FWF6':True,'captured_displayed_buffers':2,'scope':'Title/footer only. Other VRAM is uncaptured, no gameplay/save claim.'},indent=2)+'\n')
if __name__=='__main__':main()
