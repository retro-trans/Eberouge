"""SRW-Z-style immutable release publication through the shared Retro Trans builder."""
import argparse,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO='retro-trans/Eberouge'
def run(args,check=True):
    r=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf8',errors='replace')
    if check and r.returncode:raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument('version');p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--library',type=Path);p.add_argument('--dry',action='store_true');p.add_argument('--build-only',action='store_true');a=p.parse_args();version=a.version.removeprefix('v');tag='v'+version
    print(json.dumps({'repo':REPO,'tag':tag,'config':str(a.config),'output':str(a.out),'scope':'Full/upgrade patches, verified round trips, pinned source and draft-first publication. Never overwrite an existing release.'},indent=2),flush=True)
    if a.dry:return
    from retro_trans.release import build_release,validate_directory
    from retro_trans.game_library import validate_registration
    from retro_trans.core import sha256_file
    if run(['git','status','--porcelain']).stdout.strip():raise RuntimeError('Commit reviewed public sources before building a release.')
    commit=run(['git','rev-parse','HEAD']).stdout.strip();config=json.loads(a.config.read_text(encoding='utf8'));assert config['version']==version
    if config.get('source_commit') not in (None,commit):raise RuntimeError('Configured source_commit differs from clean HEAD.')
    config['source_commit']=commit
    for row in config['patches']:
        for side in ['source','target','patch_source']:
            if side in row:row[side]=str((a.config.resolve().parent/row[side]).resolve())
    local=a.out.resolve().parent/(a.out.name+'-pinned-private.json');assert not local.exists();local.write_text(json.dumps(config,indent=2)+'\n',encoding='utf8')
    library=json.loads(a.library.read_text(encoding='utf8')) if a.library else None
    build_release(local,a.out,library=library);manifest=validate_directory(a.out);validate_registration(manifest,repo=REPO,library=library)
    archive=a.out/f'Eberouge-source-{tag}.zip';run(['git','archive','--format=zip','--prefix=Eberouge-'+tag+'/','-o',str(archive.resolve()),commit])
    with zipfile.ZipFile(archive) as z:
        banned=('.bin','.iso','.chd','.exe','.dll','.wav','.arc','._sp','.working.json')
        assert not any(n.lower().endswith(banned) for n in z.namelist()),'Private/game data in source archive.'
    shutil.copyfile(ROOT/'README.md',a.out/('README-'+tag+'.txt'))
    shutil.copyfile(ROOT/'docs/releases'/(tag+'.md'),a.out/('CHANGELOG-'+tag+'.txt'))
    cue_paths={Path(row['target']).with_suffix('.cue') for row in config['patches']}
    with zipfile.ZipFile(a.out/('Eberouge-CUE-'+tag+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for path in sorted(cue_paths):
            assert path.is_file();z.write(path,path.name)
    proof=ROOT/'work/source/release080-candidate-v1/release-build.json'
    if proof.is_file():shutil.copyfile(proof,a.out/'NATIVE-VALIDATION.json')
    checksums=a.out/'SHA256SUMS.txt';covered={line.split('  ',1)[1] for line in checksums.read_text().splitlines()}
    extras=[path for path in sorted(a.out.iterdir()) if path.is_file() and path.name not in covered and path.name!='SHA256SUMS.txt']
    with checksums.open('a',encoding='utf8',newline='\n') as f:
        for path in extras:f.write(sha256_file(path)+'  '+path.name+'\n')
    validate_directory(a.out)
    if a.build_only:print('Verified build ready:',a.out,flush=True);return
    existing=run(['gh','release','view',tag,'--repo',REPO],False)
    if existing.returncode==0:raise RuntimeError('Release already exists; use a new version.')
    if 'not found' not in existing.stderr.lower():raise RuntimeError(existing.stderr)
    for ref,kind in [(tag,'tag'),('release/'+tag,'branch')]:
        old=run(['git','rev-parse','--verify',ref],False)
        if old.returncode==0 and old.stdout.strip()!=commit:raise RuntimeError('Existing ref points elsewhere: '+ref)
        if old.returncode:run(['git',kind,ref,commit])
        run(['git','push','origin',ref])
    assets=sorted(p for p in a.out.iterdir() if p.is_file())
    run(['gh','release','create',tag,*map(str,assets),'--repo',REPO,'--verify-tag','--draft','--title','Eberouge English — '+tag,'--notes-file',str(ROOT/'docs/releases'/('v'+version+'.md'))])
    # GitHub's tag endpoint returns404 for drafts; resolve the database ID first.
    release_id=json.loads(run(['gh','release','view',tag,'--repo',REPO,'--json','databaseId']).stdout)['databaseId']
    uploaded=json.loads(run(['gh','api','repos/'+REPO+'/releases/'+str(release_id)]).stdout);byname={p['name']:p for p in uploaded['assets']}
    for asset in assets:
        actual=byname.get(asset.name);assert actual and actual['size']==asset.stat().st_size
        if actual.get('digest'):assert actual['digest']=='sha256:'+sha256_file(asset)
    validate_directory(a.out);run(['gh','release','edit',tag,'--repo',REPO,'--draft=false']);print('Published',REPO,tag)
if __name__=='__main__':main()
