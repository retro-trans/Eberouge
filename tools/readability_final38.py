"""Bind native previews to the final complete-frame compositor."""
from pathlib import Path
import sys
import readability_capture38 as capture
import readability_runtime38 as runtime
ROOT=Path(__file__).resolve().parents[1]
capture.ENGINE=ROOT/'work/source/readability38-menus-v8/engine.exe'
runtime.IMAGE=ROOT/'work/source/readability38-candidate-v5/Eberouge (En) v0.1.38 (Disc 1).bin'
if not runtime.IMAGE.exists():runtime.IMAGE=ROOT/'work/output/Eberouge (En) v0.1.38 (Disc 1).bin'
if __name__=='__main__':
 if sys.argv[1] in ('status','extras','weekly','weekly-visual'):
  import readability_screens38 as screens
  screens.run(sys.argv.pop(1))
 else:runtime.main()
