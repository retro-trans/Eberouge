"""Current font/name/confirmation guards with the corrected ASCII payload."""
import types
import font_capture34,plan_capture35,dialogue_queue36
from plan_labels35 import LITERAL,CALL
from vwf import BASE

def cell(value):return (lambda:value).__closure__[0]
def configure():
    old=font_capture34.configure();exe,plan=dialogue_queue36.patch(plan_capture35.configure()['executable'])
    ns=dict(old['capture']);fn=ns['preflight']
    assert 'exe' in fn.__code__.co_freevars
    closure=tuple(cell(exe) if name=='exe' else value for name,value in zip(fn.__code__.co_freevars,fn.__closure__))
    prior=types.FunctionType(fn.__code__,fn.__globals__,fn.__name__,fn.__defaults__,closure)
    def preflight(remote):
        for address,size in [(LITERAL,17),(CALL,4)]:assert remote.read(address,size)==exe[address-BASE:address-BASE+size]
        return prior(remote)
    ns['preflight']=preflight;ns['capture']=types.FunctionType(ns['capture'].__code__,ns)
    return {'executable':exe,'plan':plan,'capture':ns}
