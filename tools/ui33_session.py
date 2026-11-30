"""Own one private muted runtime helper; restore exact portable settings."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--cue',type=Path,required=True);p.add_argument('--session',type=Path,required=True)
    p.add_argument('--helper',type=Path,required=True);p.add_argument('--write',action='store_true');p.add_argument('args',nargs=argparse.REMAINDER);a=p.parse_args()
    settings=ROOT/'work/emulator/duckstation/settings.ini';old=settings.read_bytes();power=shutil.which('pwsh');assert power
    assert all(x in old for x in [b'OutputMuted = true',b'OutputVolume = 0',b'FastForwardVolume = 0'])
    print(json.dumps({'cue':str(a.cue),'helper':str(a.helper),'args':a.args,'muted':True,'settings_sha256':hashlib.sha256(old).hexdigest(),'port':24653},indent=2),flush=True)
    if not a.write:return
    assert not a.session.exists() and a.cue.is_file() and a.helper.is_file();a.session.mkdir(parents=True)
    (a.session/'original-settings.ini').write_bytes(old)
    snapshot=a.session/'tool-snapshot';snapshot.mkdir()
    selected={a.helper.resolve(),(ROOT/'tools/ui33_session.py').resolve()}
    if '38' in a.helper.name:
        selected.update(path.resolve() for path in (ROOT/'tools').glob('*38*.py'))
        selected.update((ROOT/'tools'/name).resolve() for name in ['demo_preview.py','intro33_runtime.py','story_smoke.py','menu_smoke.py','movie_runtime_smoke.py'])
    for path in sorted(selected):shutil.copy2(path,snapshot/path.name)
    image=a.cue.parent/a.cue.read_text().split('"')[1]
    image_hash=hashlib.sha256()
    with image.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):image_hash.update(block)
    (a.session/'session-plan.json').write_text(json.dumps({'cue':str(a.cue.resolve()),'image_sha256':image_hash.hexdigest(),
        'helper':str(a.helper.resolve()),'helper_sha256':hashlib.sha256(a.helper.read_bytes()).hexdigest(),'args':a.args,
        'muted_settings_sha256':hashlib.sha256(old).hexdigest(),'private_port':24653},indent=2)+'\n')
    env=dict(os.environ,EBER_GDB_PORT='24653')
    def emu(action,extra=[]):
        r=subprocess.run([power,'-NoProfile','-File',str(ROOT/'tools/emu.ps1'),action,*map(str,extra)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        (a.session/(action+'.log')).write_text(r.stdout,encoding='utf-8');assert r.returncode==0,r.stdout
        return r.stdout.strip()
    assert not emu('status'),'Owned emulator already running'
    result=None
    try:
        emu('start',['-Cue',a.cue.resolve()]);print(emu('ready'),flush=True)
        args=a.args[1:] if a.args[:1]==['--'] else a.args
        with (a.session/'runtime.log').open('w',encoding='utf-8') as f:
            result=subprocess.run([sys.executable,str(a.helper.resolve()),*args],env=env,stdout=f,stderr=subprocess.STDOUT)
        assert result.returncode==0,'Runtime helper failed; retained runtime.log'
    finally:
        try:emu('stop')
        finally:
            settings.write_bytes(old);assert settings.read_bytes()==old
            clean={'settings_byte_exact':True,'settings_sha256':hashlib.sha256(old).hexdigest(),'owned_emulator_stopped':not bool(emu('status')),'helper_exit_code':None if result is None else result.returncode}
            (a.session/'cleanup.json').write_text(json.dumps(clean,indent=2)+'\n');assert clean['owned_emulator_stopped']
            print('Owned emulator stopped; exact muted settings restored',flush=True)

if __name__=='__main__':main()
