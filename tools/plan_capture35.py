"""Use unchanged34 scratch ABI and guard the two additional35 patches."""
import types
import font_capture34,plan_labels35
from vwf import BASE

def configure():
    old=font_capture34.configure();exe,plan=plan_labels35.patched_exe(old['executable']);ns=dict(old['capture']);prior=ns['preflight']
    def preflight(remote):
        for address,size in [(plan_labels35.LITERAL,17),(plan_labels35.CALL,4)]:
            assert remote.read(address,size)==exe[address-BASE:address-BASE+size]
        return prior(remote)
    ns['preflight']=preflight;ns['capture']=types.FunctionType(ns['capture'].__code__,ns)
    return {'executable':exe,'plan':plan,'capture':ns}
