"""Build a local, source-retained jPSXdec AC requantization correction.

The override is a build dependency only, never included in the game patch.
"""
import argparse,hashlib,json,os,subprocess,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COMMIT='7f9dc4c6d9872d1c11b35929d594f1f0d37bcbe2'
URL=f'https://raw.githubusercontent.com/m35/jpsxdec/{COMMIT}/jpsxdec/src/jpsxdec/psxvideo/encode/MacroBlockEncoder.java'
VENDOR=ROOT/'tools/vendor/jpsxdec-v2.1'
OUTPUT=VENDOR/'partial-ac-correction-v4'
OLD='''Math.round(dblQuant / iSquashQscale) *
                                                iQscale / (double)iSquashQscale'''
NEW='''Math.round(dblQuant / iSquashQscale) *
                                                iSquashQscale / (double)iQscale'''
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    print(json.dumps(dict(output=str(OUTPUT),source_url=URL,correction=dict(before=OLD,after=NEW),
        signed_AC_policy='Clamp each emitted AC to signed ten-bit [-512,511] rather than wrap. Applies only to reencoded macroblocks.',
        internal_partial_trial_ceiling=256,decoded_full_frame_word_ceiling=17408,
        scope='Local tool classes only; serialized qscale remains legal1..63 and partial mode retains its original value. Source license retained. No original video/disc changes; no encoder binary distributed.'),indent=2),flush=True)
    if not a.write:return
    assert not OUTPUT.exists();OUTPUT.mkdir(parents=True)
    data=urllib.request.urlopen(URL).read();source=data.decode('utf-8').replace('\r\n','\n')
    (OUTPUT/'MacroBlockEncoder.original.java').write_bytes(data)
    assert source.count(OLD)==1
    source=source.replace(OLD,NEW)
    old='''            code.setTop6Bits(iZeroCount);
            code.setBottom10Bits(iAcCoff);'''
    new='''            // Project correction: MDEC AC escapes are signed ten-bit.
            // Never let an out-of-range DCT coefficient wrap into its opposite sign.
            iAcCoff = Math.max(-512, Math.min(511, iAcCoff));
            code.setTop6Bits(iZeroCount);
            code.setBottom10Bits(iAcCoff);'''
    assert source.count(old)==1;source=source.replace(old,new)
    path=OUTPUT/'src/jpsxdec/psxvideo/encode/MacroBlockEncoder.java';path.parent.mkdir(parents=True);path.write_text(source,encoding='utf-8')
    common_original=ROOT/'work/source/movie-subtitles-peer/primary/src/jpsxdec/psxvideo/bitstreams/CommonBitStreamCompressing.java'
    common_data=common_original.read_bytes();common=common_data.decode('utf-8').replace('\r\n','\n')
    marker='public static @CheckForNull byte[] singleQscaleCompressPartial'
    head,tail=common.split(marker)
    fit='''            if (abNewDemux.length <= iMaxSize) {'''
    bounded='''            int projectDecodedWords = (abNewDemux[0] & 255) | ((abNewDemux[1] & 255) << 8);
            if (projectDecodedWords > 17408) {
                log.log(Level.INFO, new jpsxdec.i18n.UnlocalizedMessage(
                    "Decoded MDEC words " + projectDecodedWords + " exceed project ceiling 17408"));
                continue;
            }
            if (abNewDemux.length <= iMaxSize) {'''
    assert head.count(fit)==1;head=head.replace(fit,bounded)
    old_loop='for (int iNewQscale = iFrameQscale; iNewQscale < 64; iNewQscale++)'
    assert tail.count(old_loop)==1
    tail=tail.replace(old_loop,'for (int iNewQscale = iFrameQscale; iNewQscale <= 256; iNewQscale++)')
    common_path=OUTPUT/'src/jpsxdec/psxvideo/bitstreams/CommonBitStreamCompressing.java';common_path.parent.mkdir(parents=True)
    common_path.write_text(head+marker+tail,encoding='utf-8')
    (OUTPUT/'CommonBitStreamCompressing.original.java').write_bytes(common_data)
    classes=OUTPUT/'classes';classes.mkdir()
    jar=VENDOR/'jpsxdec_v2.1-beta/jpsxdec.jar'
    result=subprocess.run(['javac','-cp',str(jar),'-d',str(classes),str(path),str(common_path)],capture_output=True,text=True)
    (OUTPUT/'compile.log').write_text(result.stdout+result.stderr,encoding='utf-8');assert result.returncode==0
    receipt=dict(commit=COMMIT,source_url=URL,original_source_sha256=sha(data),patched_source_sha256=sha(path.read_bytes()),
        classes={str(x.relative_to(OUTPUT)):sha(x.read_bytes()) for x in classes.rglob('*.class')},
        partial_trial_ceiling=256,full_decoded_word_ceiling=17408,
        serialized_qscale='Legal1..63; partial retains original qscale. Extended partial trial is only a local precision parameter.',
        common_original_sha256=sha(common_data),common_patched_sha256=sha(common_path.read_bytes()),
        correction='Amplitude-preserving AC requantization, signed ten-bit clamp; no native/game code modification.',
        testing='Compilation only. Native decode, coefficients, capacity, contrast and all-frame regression still required.',
        distribution='Local build tool only. Game patches exclude all Java classes and source assets.')
    (OUTPUT/'manifest.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt,indent=2),flush=True)
if __name__=='__main__':main()
