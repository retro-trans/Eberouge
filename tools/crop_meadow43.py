"""Extract observed native framebuffers for visual review; preview by default."""
import argparse,json
from pathlib import Path
from PIL import Image
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();folder=ROOT/'work/ui/captures/meadow43-v2';source=folder/'page1-vram.png'
    plan={'source':str(source),'rectangles':{'frame1.png':[0,0,320,224],'frame2.png':[0,240,320,464],'banner.png':[0,0,128,32]},'banner_display_scale':'Nearest-neighbor3x in banner-large.png; native crop retained.'}
    print(json.dumps(plan,indent=2),flush=True)
    if not a.write:return
    image=Image.open(source);assert image.size==(1024,512)
    for name,rect in plan['rectangles'].items():
        target=folder/name;assert not target.exists();crop=image.crop(tuple(rect));crop.save(target)
        if name=='banner.png':crop.resize((384,96),Image.NEAREST).save(folder/'banner-large.png')
    (folder/'crop-scope.json').write_text(json.dumps({**plan,'source_sha256':digest(source),'scope':'Only displayed320x480 was observed. Other VRAM in source container is blank padding, not captured evidence.'},indent=2)+'\n')
if __name__=='__main__':main()
