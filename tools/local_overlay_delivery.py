"""Guarded local patch delivery for a reviewed overlay; preview each stage."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from package_checkpoint import digest
ROOT=Path(__file__).resolve().parents[1];OUT=(ROOT/'work/output').resolve()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['package','promote','metadata','archive-open','verify']);p.add_argument('--config',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args();cfg=read(a.config);v=cfg['version'];previous=cfg['previous'];assert re.fullmatch(r'0\.\d+\.\d+',v) and tuple(map(int,v.split('.')))>tuple(map(int,previous.split('.')))
    preserved=cfg.get('preserve_open_versions',[]);assert preserved in ([],[previous]),'Only the explicitly requested open previous build may be retained.'
    src=(ROOT/cfg['candidate']).resolve();prepared=(ROOT/cfg['prepared']).resolve();src.relative_to((ROOT/'work/source').resolve());prepared.relative_to((ROOT/'work/source').resolve());review_path=ROOT/f'docs/reviews/v{v}.json';review=read(review_path);rows=read(prepared/'manifest.json');assert review['validation']['image_checksums']==rows
    package=OUT/f'Eberouge_v{v}.zip';metadata=src/cfg['metadata'];assert read(metadata)['version']==v
    def image(d,folder=src):return folder/f'Eberouge (En) v{v} (Disc {d}).bin'
    def valid_bundle():
        with ZipFile(package) as z:
            assert z.testzip() is None and json.loads(z.read(review_path.relative_to(ROOT).as_posix()))==review and json.loads(z.read('patches/checksums.json'))==rows
            for r in rows:assert hashlib.sha256(z.read('patches/'+r['patch'])).hexdigest()==r['patch_sha256']
    print(json.dumps({'stage':a.stage,'version':v,'previous':previous,'package':str(package),'candidate':str(src),'scope':'Reviewed local images/patches only; no publication.'},indent=2),flush=True)
    if a.stage=='package':
        assert not package.exists();base=OUT/f'Eberouge_v{previous}.zip';assert base.is_file()
        for path,h in review['evidence'].items():assert digest(ROOT/path)==h,path
        for r in rows:assert digest(image(r['disc']))==r['patched_sha256'] and digest(prepared/r['patch'])==r['patch_sha256'] and r['reconstruction']=='Every reconstructed byte matches.'
        if not a.write:return
        temp=package.with_suffix('.zip.part');assert not temp.exists();updated=set(review['evidence'])|{'README.md','CHANGELOG.md','README.txt',review_path.relative_to(ROOT).as_posix()}
        with ZipFile(base) as old,ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=7) as z:
            assert old.testzip() is None;written=set()
            for info in old.infolist():
                if info.filename.startswith('patches/') or info.filename in updated:continue
                z.writestr(info,old.read(info.filename));written.add(info.filename)
            def add(path,name=None):
                path=Path(path);name=name or path.relative_to(ROOT).as_posix()
                if name not in written:z.write(path,name);written.add(name)
            for r in rows:
                assert digest(ROOT/f'Eberouge (Japan) (Disc {r["disc"]}).bin')==r['original_sha256'];add(prepared/r['patch'],'patches/'+r['patch']);cue=image(r['disc']).with_suffix('.cue');add(cue,'patches/'+cue.name)
            z.writestr('patches/checksums.json',json.dumps(rows,indent=2)+'\n')
            for name in ['README.md','CHANGELOG.md']:add(ROOT/name)
            add(review_path)
            for name in review['evidence']:add(ROOT/name)
            z.writestr('README.txt',f'Eberouge English local test build{v}\n\n'+cfg['description']+'\n\nApply each patch to its matching original Japanese BIN. Cold boot the supplied CUE beside its BIN; older emulator states retain cached scripts/art.\n\nSee '+cfg['notes']+f' and docs/reviews/v{v}.json for checks and qualifications. Fusion Pixel/Noto source fonts and licenses included. No published release.\n')
        with ZipFile(temp) as z:
            assert z.testzip() is None
            for name,h in review['evidence'].items():assert hashlib.sha256(z.read(name)).hexdigest()==h,name
        temp.replace(package);print('Verified package',package.stat().st_size,'bytes',flush=True)
    elif a.stage=='promote':
        valid_bundle();moves=[]
        with ZipFile(package) as z:
            for r in rows:
                im=image(r['disc']);assert digest(im)==r['patched_sha256']
                for path in [im,im.with_suffix('.cue')]:
                    path.resolve().relative_to(src);dest=(OUT/path.name).resolve();dest.relative_to(OUT);assert not dest.exists()
                    if path.suffix=='.cue':assert path.read_bytes()==z.read('patches/'+path.name)
                    moves.append((path,dest))
        assert not (OUT/cfg['metadata']).exists();print(json.dumps({'moves':[[str(x),str(y)] for x,y in moves]},indent=2),flush=True)
        if a.write:
            for source,target in moves:source.replace(target)
            shutil.copy2(metadata,OUT/cfg['metadata'])
    elif a.stage=='archive-open':
        assert preserved==[previous],'This stage requires an explicit open-build retention exception.'
        valid_bundle();source=OUT/f'Eberouge_v{previous}.zip';target=(ROOT/'work/source/patches'/('v'+previous.replace('.',''))/source.name).resolve();target.relative_to((ROOT/'work/source/patches').resolve());assert source.is_file() and not target.exists()
        with ZipFile(source) as old:
            assert old.testzip() is None
            for row in json.loads(old.read('patches/checksums.json')):
                prior=OUT/f'Eberouge (En) v{previous} (Disc {row["disc"]}).bin';assert digest(prior)==row['patched_sha256'] and prior.with_suffix('.cue').read_bytes()==old.read('patches/'+prior.with_suffix('.cue').name)
                assert hashlib.sha256(old.read('patches/'+row['patch'])).hexdigest()==row['patch_sha256']
        print(json.dumps({'archive_patch_bundle':[str(source),str(target)],'keep_open_full_images':preserved,'reason':cfg.get('preserve_open_reason')},indent=2),flush=True)
        if a.write:target.parent.mkdir(parents=True,exist_ok=True);source.replace(target)
    elif a.stage=='metadata':
        valid_bundle();archive=(ROOT/'work/source/patches'/('v'+previous.replace('.',''))).resolve();archive.relative_to((ROOT/'work/source/patches').resolve());oldmeta=OUT/cfg['previous_metadata'];target=archive/oldmeta.name;backup=ROOT/f'work/source/fit-report-v{previous}-retained.json';fit=OUT/'fit-report.json';report=read(fit)
        assert read(oldmeta)['version']==previous and report['version']==previous and not target.exists() and not backup.exists()
        for r in rows:assert digest(image(r['disc'],OUT))==r['patched_sha256']
        print(json.dumps({'archive_metadata':[str(oldmeta),str(target)],'preserve_fit':str(backup),'fit_version':v,'note':cfg['fit_note']},indent=2),flush=True)
        if a.write:archive.mkdir(parents=True,exist_ok=True);oldmeta.replace(target);shutil.copy2(fit,backup);report['version']=v;report['overlay_'+v]={'review':review_path.relative_to(ROOT).as_posix(),'scope':cfg['fit_note']};fit.write_text(json.dumps(report,indent=2)+'\n')
    else:
        valid_bundle()
        with ZipFile(package) as z:
            for r in rows:
                im=image(r['disc'],OUT);assert digest(im)==r['patched_sha256'] and im.with_suffix('.cue').read_bytes()==z.read('patches/'+im.with_suffix('.cue').name) and im.with_suffix('.cue').read_text().split('"')[1]==im.name
            for path,h in review['evidence'].items():assert digest(ROOT/path)==h and hashlib.sha256(z.read(path)).hexdigest()==h,path
            for name in ['README.md','CHANGELOG.md']:assert z.read(name)==(ROOT/name).read_bytes()
            for name in ['tools/fonts/noto-sans/NotoSans-SemiBold.ttf','tools/fonts/noto-sans/OFL.txt','tools/fonts/fusion-pixel/LICENSE-OFL']:assert name in z.namelist()
        expected_images=sorted(f'Eberouge (En) v{number} (Disc {d}).bin' for number in [v,*preserved] for d in (1,2))
        assert sorted(p.name for p in OUT.rglob('*.bin'))==expected_images and len(list(OUT.rglob('*.cue')))==len(expected_images) and [p.name for p in OUT.glob('*.zip')]==[package.name] and not list(OUT.glob('*.part'))
        versions=sorted([re.fullmatch(r'Eberouge_v(0\.\d+\.\d+)\.zip',p.name)[1] for p in [*OUT.glob('Eberouge_v*.zip'),*(ROOT/'work/source/patches').rglob('Eberouge_v*.zip')]],key=lambda s:tuple(map(int,s.split('.'))));major,minor,patch=map(int,v.split('.'));assert versions==[f'{major}.{minor}.{n}' for n in range(patch-9,patch+1)]
        assert read(OUT/'fit-report.json')['version']==v and metadata.read_bytes()==(OUT/cfg['metadata']).read_bytes();settings=ROOT/'work/emulator/duckstation/settings.ini';assert settings.stat().st_size==813 and digest(settings)=='d1b14e2036cbdb4b9c885526d0e47d30ca0ef81e8f569df5cf63410265bee440'
        result={'version':v,'status':'PASS final local delivery','image_checksums':rows,'package_bytes':package.stat().st_size,'evidence_files':len(review['evidence']),'retained_patch_versions':versions,'only_latest_full_output':not bool(preserved),'preserved_open_full_versions':preserved,'preserve_open_reason':cfg.get('preserve_open_reason'),'settings_byte_exact_and_muted':True,'release_created':False};print(json.dumps(result,indent=2),flush=True)
        if a.write:receipt=(ROOT/cfg['receipt']).resolve();receipt.relative_to((ROOT/'work/source').resolve());assert not receipt.exists();receipt.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
