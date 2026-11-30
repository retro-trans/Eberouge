"""Layer scoped33 UI fixes over exact delivered32 images; preserve raw movies."""
import argparse, hashlib, json, math, sys
from pathlib import Path
from build import update_disc
from disc import file_table,read_form1
from formats import members
from title import patch_archives_members
import title_refresh33

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'work/source/name-editor/name-entry-v0133'))
import name_layer

def sha(data):return hashlib.sha256(data).hexdigest()
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def get(path,name):
    with path.open('rb') as f:
        r=next(r for r in file_table(f) if r['path']==name)
        return read_form1(f,r['lba'],r['size'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--baseline-dir',type=Path,default=ROOT/'work/output')
    p.add_argument('--intro-layer',type=Path);p.add_argument('--write',action='store_true');a=p.parse_args()
    baseline=json.loads((ROOT/'work/output/movie-build.json').read_text())
    assert baseline['version']=='0.1.32'
    sources={r['disc']:a.baseline_dir/r['image'] for r in baseline['discs']}
    for row in baseline['discs']:assert digest(sources[row['disc']])==row['sha256']
    arc=get(sources[1],'SCRIPT.ARC');scripts,splan=name_layer.patch_scripts32(arc)
    intros={}
    if a.intro_layer:
        sys.path.insert(0,str(a.intro_layer.resolve()));import intro_layer
        scripts,intros=intro_layer.patch_scripts(scripts)
        ch,layouts=intro_layer.patch_portraits(get(sources[1],'PICCH.ARC'))
        intros['layouts']=layouts
    bg=patch_archives_members(get(sources[1],'PICBG.ARC'),{'T_DES._TI':lambda _:title_refresh33.background(title_refresh33.source('PICBG.ARC','T_DES._TI'))})
    wi=patch_archives_members(get(sources[1],'PICWI.ARC'),{'T_BTN._TI':lambda _:title_refresh33.buttons(title_refresh33.source('PICWI.ARC','T_BTN._TI'))})
    executable,eplan=name_layer.patch_exe32(get(sources[1],'SLPS_008.44'))
    report={'version':'0.1.33','base':'Verified delivered0.1.32 with all11 movie subtitles',
            'name_executable':eplan,'name_scripts':splan,'introductions':intros,'discs':[],
            'scope':'Title artwork/selector, native Latin names/input, introduction captions. No release.'}
    print(json.dumps({'output':str(a.output),'names':splan,'introductions':intros,'EXE':sha(executable)},indent=2),flush=True)
    if not a.write:return
    assert not a.output.exists();a.output.mkdir(parents=True)
    for n,base in sources.items():
        assert get(base,'SCRIPT.ARC')==arc
        otherexe=get(base,'SLPS_008.4'+str(3+n));newexe,otherplan=name_layer.patch_exe32(otherexe)
        assert newexe==executable
        dest=a.output/f'Eberouge (En) v0.1.33 (Disc {n}).bin'
        replacements={'SCRIPT.ARC':scripts,'PICBG.ARC':bg,'PICWI.ARC':wi,'SLPS_008.4'+str(3+n):executable}
        if a.intro_layer:replacements['PICCH.ARC']=ch
        update_disc(base,dest,replacements)
        movies=[]
        with base.open('rb') as before,dest.open('rb') as after:
            rows1={r['path']:r for r in file_table(before)};rows2={r['path']:r for r in file_table(after)}
            assert rows1.keys()==rows2.keys()
            for name,row in rows1.items():
                new=rows2[name]
                if name.endswith('.STR'):
                    assert row==new
                    count=math.ceil(row['size']/2048)*2352
                    before.seek(row['lba']*2352);after.seek(row['lba']*2352)
                    x=before.read(count);y=after.read(count);assert x==y
                    movies.append({'path':name,'raw_sha256':sha(y),'raw_bytes':count,'extent_unchanged':True})
                elif name in replacements:assert read_form1(after,new['lba'],new['size'])==replacements[name]
                else:
                    assert row==new,name
                    count=math.ceil(row['size']/2048)*2352
                    before.seek(row['lba']*2352);after.seek(row['lba']*2352)
                    for off in range(0,count,1048576):
                        span=min(1048576,count-off)
                        assert before.read(span)==after.read(span),name
        dest.with_suffix('.cue').write_text(f'FILE "{dest.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
        report['discs'].append({'disc':n,'image':dest.name,'sha256':digest(dest),'movies':movies,'all_other_files_byte_exact':True})
        (a.output/'ui-build.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print('Disc%d readback/movie preservation PASS'%n,flush=True)

if __name__=='__main__':main()
