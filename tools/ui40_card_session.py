"""Own a fresh card for SAVE artwork preview; restore exact original settings."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    settings=ROOT/'work/emulator/duckstation/settings.ini';old=settings.read_bytes();out=ROOT/'work/source/ui40-save-outer-v1';card=ROOT/'work/emulator/test-cards/ui40-save-v1.mcd'
    assert b'[MemoryCards]' not in old and hashlib.sha256(old).hexdigest()=='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'
    print(json.dumps({'output':str(out),'new_card':str(card),'scope':'Temporary project-only shared card, second card disabled. Wrapper stops owned emulator before exact813-byte settings restoration; test card preserved. No slot confirmation.'},indent=2),flush=True)
    if not a.write:return
    assert not out.exists() and not card.exists();power=shutil.which('pwsh');r=subprocess.run([power,'-NoProfile','-File',str(ROOT/'tools/emu.ps1'),'status'],capture_output=True);assert r.returncode==0 and not r.stdout.strip()
    out.mkdir(parents=True);card.parent.mkdir(parents=True,exist_ok=True);(out/'original-settings.ini').write_bytes(old)
    new=old.rstrip()+('\r\n[MemoryCards]\r\nCard1Type = Shared\r\nCard1Path = '+card.as_posix()+'\r\nCard2Type = None\r\n').encode('ascii');settings.write_bytes(new)
    args=[sys.executable,str(ROOT/'tools/ui33_session.py'),'--cue',str(ROOT/'work/source/ui40-candidate-v1/Eberouge (En) v0.1.40 (Disc 1).cue'),'--session',str(ROOT/'work/source/ui40-save-session-v1'),'--helper',str(ROOT/'tools/ui40_runtime.py'),'--write','--','slots','--output','work/ui/captures/ui40-save-v1','--write']
    result=None
    try:
        with (out/'wrapper.log').open('w') as log:result=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
        assert result.returncode==0,'Native helper failed; evidence retained'
    finally:
        # Inner owned wrapper always stops its exact process before returning.
        status=subprocess.run([power,'-NoProfile','-File',str(ROOT/'tools/emu.ps1'),'status'],capture_output=True);assert status.returncode==0 and not status.stdout.strip()
        (out/'isolated-settings.ini').write_bytes(settings.read_bytes());settings.write_bytes(old);assert settings.read_bytes()==old
        (out/'cleanup.json').write_text(json.dumps({'settings_byte_exact':True,'settings_sha256':hashlib.sha256(old).hexdigest(),'owned_emulator_stopped':True,'wrapper_exit_code':None if result is None else result.returncode,'test_card_preserved':str(card),'test_card_sha256':hashlib.sha256(card.read_bytes()).hexdigest() if card.exists() else None},indent=2)+'\n')
if __name__=='__main__':main()
