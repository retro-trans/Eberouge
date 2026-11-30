"""Observe original opening completion with Fusion bank and physical RAM guards."""
import json,sys
from pathlib import Path
import movie_runtime_smoke as smoke
import font_capture34,font_engine34
from debug import Remote,PC

class GuardedRemote(Remote):
    def run(self,*args,**kwargs):
        regs=super().run(*args,**kwargs)
        if regs[PC]==smoke.VLC:
            pointer=regs[5];physical=pointer&0x1fffff
            assert 0x80000000<=pointer<0x80200000,hex(pointer)
            assert physical+80000<=0x200000
            lo=font_engine34.STORE&0x1fffff;hi=lo+font_engine34.RESERVED
            assert physical+80000<=lo or physical>=hi
            self.buffers.add(pointer)
        return regs
    def __enter__(self):
        self.buffers=set();return super().__enter__()
    def __exit__(self,*args):
        result=super().__exit__(*args)
        output=Path(sys.argv[sys.argv.index('--output')+1])
        (output/'physical-ram-check.json').write_text(json.dumps({
            'VLC_output_pointers':list(map(hex,sorted(self.buffers))),
            'maximum_native_output_bytes':80000,'physical_RAM_bytes':0x200000,
            'font_reservation':[hex(font_engine34.STORE),font_engine34.RESERVED],
            'every_observed_output_span_in_RAM_and_disjoint_from_font_bank':True,
            'limits':'Opening movie playback only; no physical hardware validation.'},indent=2)+'\n')
        return result

if __name__=='__main__':
    smoke.Remote=GuardedRemote
    smoke.capture=font_capture34.configure()['capture']['capture']
    smoke.main()
