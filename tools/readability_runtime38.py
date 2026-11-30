"""Use existing source-bound preview routes with build38 sizes and FWF5 guards."""
import sys,types
from pathlib import Path
from formats import members,unpack
from build_ui33 import get
import story_smoke,letter_smoke,plan_runtime35,readability_capture38
ROOT=Path(__file__).resolve().parents[1]
IMAGE=ROOT/'work/source/readability38-candidate-v3/Eberouge (En) v0.1.38 (Disc 1).bin'
if not IMAGE.exists():IMAGE=ROOT/'work/output/Eberouge (En) v0.1.38 (Disc 1).bin'
def configure():
 arc=get(IMAGE,'SCRIPT.ARC');scripts={Path(m.name).stem:unpack(arc[m.offset:m.offset+m.size]) for m in members(arc)}
 def relocate(source,program,english):return scripts[program],[]
 scope=readability_capture38.configure();story_smoke.relocate=relocate;letter_smoke.relocate=relocate;story_smoke.VERSION='0.1.38';story_smoke.preflight=scope['capture']['preflight'];story_smoke.capture=scope['capture']['capture'];letter_smoke.preflight=scope['capture']['preflight'];letter_smoke.capture=scope['capture']['capture']
 plan_runtime35.plan_capture35=readability_capture38
 scope['scripts']=scripts
 return scope
def main():
 mode=sys.argv.pop(1);scope=configure()
 if mode=='story':story_smoke.main()
 elif mode=='plan':
  if '--script-image' not in sys.argv:sys.argv+=['--script-image',str(IMAGE)]
  plan_runtime35.main(build_version='0.1.38')
 elif mode=='menu':
  import menu_smoke
  from debug import Remote
  import os
  menu_smoke.Remote=lambda _port:Remote(int(os.environ.get('EBER_GDB_PORT',24653)))
  menu_smoke.SAFE=set(menu_smoke.SAFE)|{'playcd'}
  menu_smoke.specification=story_smoke.specification;menu_smoke.VERSION='0.1.38';menu_smoke.capture=story_smoke.capture
  import json,struct
  def menu_capture(remote,rectangle):
   gp=0x80069e68;pointer=struct.unpack('<I',remote.read(gp+0xdb8,4))[0]
   geometry={'native_style':struct.unpack('<H',remote.read(gp+0xdbc,2))[0],'template':hex(pointer),'template_bytes':remote.read(pointer,156).hex(),'text_cells':struct.unpack('<H',remote.read(gp+0xda8,2))[0]}
   Path(sys.argv[sys.argv.index('--output')+1],'geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')
   return story_smoke.capture(remote,rectangle)
  menu_smoke.capture=menu_capture
  # Both imported entry helpers read preflight through story_smoke globals.
  menu_smoke.main()
 elif mode=='intro':
  import intro33_runtime
  import demo_preview
  original_enter=demo_preview.enter_demo
  demo_preview.enter_demo=lambda remote:original_enter(remote,compiled_start=scope['scripts']['START'])
  from types import SimpleNamespace
  intro33_runtime.name_layer=SimpleNamespace(configure=readability_capture38.configure)
  intro33_runtime.main()
 elif mode=='movie':
  import font_movie_runtime34 as opening
  opening.smoke.Remote=opening.GuardedRemote
  opening.smoke.capture=readability_capture38.configure()['capture']['capture']
  opening.smoke.main()
 else:raise ValueError(mode)
if __name__=='__main__':main()
