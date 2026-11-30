"""Reuse original guarded profile group with current Fusion capture scope."""
from types import SimpleNamespace
import intro33_runtime as runtime
import font_capture34

if __name__=='__main__':
    runtime.name_layer=SimpleNamespace(configure=font_capture34.configure)
    runtime.main()
