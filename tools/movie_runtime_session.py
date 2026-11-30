"""Own one muted portable runtime check and restore exact emulator settings."""
import argparse,hashlib,json,os,subprocess,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--cue',type=Path,required=True);p.add_argument('--movie',type=Path,required=True)
    p.add_argument('--captures',type=Path,required=True);p.add_argument('--session',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    settings=ROOT/'work/emulator/duckstation/settings.ini';original=settings.read_bytes();before=hashlib.sha256(original).hexdigest()
    powershell=shutil.which('pwsh');assert powershell,'Use the available64-bit PowerShell for64-bit emulator ownership checks'
    assert b'OutputMuted = true' in original and b'OutputVolume = 0' in original and b'FastForwardVolume = 0' in original
    print(json.dumps(dict(cue=str(a.cue),movie=str(a.movie),captures=str(a.captures),session=str(a.session),
        original_settings_sha256=before,original_settings_bytes=len(original),private_GDB_port=24653,powershell=powershell,
        scope='Start only full-path project emulator hidden/muted, run native opening check, stop owned instance and restore exact settings in finally.'),indent=2),flush=True)
    if not a.write:return
    assert a.cue.is_file() and not a.session.exists() and not a.captures.exists();a.session.mkdir(parents=True)
    (a.session/'original-settings.ini').write_bytes(original)
    env=dict(os.environ,EBER_GDB_PORT='24653')
    command=[powershell,'-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/emu.ps1')]
    def emu(action,extra=()):
        r=subprocess.run(command+[action,*map(str,extra)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
        (a.session/(action+'.log')).write_text(r.stdout,encoding='utf-8');assert r.returncode==0,r.stdout
        return r.stdout
    assert not emu('status').strip(),'Owned emulator already running; no launch'
    result=None
    try:
        print('Launching hidden muted project emulator',flush=True);emu('start',['-Cue',a.cue.resolve()])
        print(emu('ready').strip(),flush=True)
        with (a.session/'runtime.log').open('w',encoding='utf-8') as log:
            result=subprocess.run([sys.executable,str(ROOT/'tools/movie_runtime_smoke.py'),'--candidate',str(a.movie.resolve()),
                '--output',str(a.captures.resolve()),'--port','24653','--write'],env=env,stdout=log,stderr=subprocess.STDOUT)
        assert result.returncode==0,'Native runtime helper failed; see retained runtime.log'
    finally:
        try:emu('stop')
        finally:
            settings.write_bytes(original);assert settings.read_bytes()==original
            state=dict(settings_restored_sha256=before,settings_byte_exact=True,helper_exit_code=None if result is None else result.returncode,
                owned_emulator_stopped=not bool(emu('status').strip()))
            assert state['owned_emulator_stopped']
            (a.session/'cleanup.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
            print('Owned emulator stopped; exact muted settings restored',flush=True)
if __name__=='__main__':main()
