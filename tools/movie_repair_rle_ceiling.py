"""Preserve a rejected XOPA and reencode only over-budget frames from original RGB."""
import argparse,json,re,shutil,struct
from xml.etree import ElementTree as ET
from movie_subtitles import ROOT,sha,dump,run,verify
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    base=ROOT/'work/source/movie-subtitles/all-clips-full14-v1';folder=base/'XOPA';source=folder/'XOPA.STR'
    data=source.read_bytes();bad={}
    for off in range(0,len(data),2352):
        if data[off+24:off+28]!=bytes.fromhex('60010180'):continue
        h=struct.unpack_from('<IHHIIHHHHHHI',data,off+24)
        if h[1]==0 and h[7]>17408:bad[h[3]-1]=dict(header_frame=h[3],words=h[7],qscale=h[9])
    out=ROOT/'work/source/movie-subtitles/xopa-full14-rle-ceiling-v1'
    print(json.dumps(dict(output=str(out),rejected_sha256=sha(data),over_budget_frames=len(bad),
        max_words=max(x['words'] for x in bad.values()),sample=list(bad.items())[:4],
        scope='Preserve rejected raw movie, reencode over-budget frames from the same original+caption RGB, keep17408 limit; publish working receipt only after full validation.'),indent=2),flush=True)
    if not a.write:return
    assert bad and not out.exists() and not (folder/'receipt.json').exists();out.mkdir()
    rejected=out/'rejected-XOPA.STR';rejected.write_bytes(data)
    scratch=out/'XOPA.STR';scratch.write_bytes(data);index=out/'repair.idx'
    run(['-f',scratch,'-x',index],out/'index.log')
    images={int(re.search(r'\[(\d+)\]\.png$',x.name)[1]):x for x in (folder/'frames').glob('*.png')}
    xml=ET.Element('str-replace',version='0.3');image_hashes={}
    for i in sorted(bad):
        image=images[i];image_hashes[i]=sha(image.read_bytes());node=ET.SubElement(xml,'replace',frame=str(i));node.text=image.as_posix()
    path=out/'repair.xml';ET.ElementTree(xml).write(path,encoding='utf-8',xml_declaration=True)
    dump(out/'rejected-finding.json',dict(rejected_sha256=sha(data),frames=bad,RGB_sha256=image_hashes))
    run(['-x',index,'-i','0','-replaceframes',path],out/'replace.log')
    fixed=scratch.read_bytes();assert len(fixed)==len(data)
    for off in range(0,len(data),2352):
        if data[off:off+2352]==fixed[off:off+2352]:continue
        assert data[off+24:off+28]==bytes.fromhex('60010180')
        number=struct.unpack_from('<I',data,off+32)[0];assert number-1 in bad
    # Preserve the rejected bytes above before replacing this unapproved pointer.
    temp=source.with_name('XOPA.STR.corrected-part');temp.write_bytes(fixed);temp.replace(source)
    plan=json.loads((folder/'cue-plan.json').read_text(encoding='utf-8'))
    receipt=verify(plan,folder)
    manifest=json.loads((base/'manifest.json').read_text(encoding='utf-8'));assert len(manifest)==10
    manifest.append(receipt);dump(base/'manifest.json',manifest)
    dump(out/'repair-receipt.json',dict(status='Strict17408 word/sector/transport validation passes; complete native/visual review pending.',
        old_sha256=sha(data),new_sha256=sha(fixed),reencoded_frames=len(bad),
        encoder_manifest_sha256=sha((ROOT/'tools/vendor/jpsxdec-v2.1/partial-ac-correction-v4/manifest.json').read_bytes()),
        resulting_receipt_sha256=sha((folder/'receipt.json').read_bytes())))
    print('Corrected',len(bad),'over-budget frames; complete XOPA strict validation passed',flush=True)
if __name__=='__main__':main()
