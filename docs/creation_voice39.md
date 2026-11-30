# Character-creation voice captions — 0.1.39

The five information-entry screens now show the complete spoken instruction. The surname, given-name, nickname and birthday captions remain visible while entering details. Confirmation displays the matching question in the original question area.

| Original voice ID | English caption |
| --- | --- |
| v11711 | Please enter your surname. |
| v11712 | Please enter your given name. |
| v11713 | Please enter your nickname. |
| v11710 | Please select your birth month and day. |
| v11714 | Is this correct? |

Original Disc1 VOICE1 table/XA records and BEGIN script calls identify these recordings. Three cached recognizers (large-v3, large-v2 and kotoba-v2) agree on their meaning. Accuracy review uses the surrounding surname/given-name/nickname sequence: the second instruction refers to the given name. Birthday requests month and day, without a year. Editorial review preserves polite instructions and complete wording; proofreading checks terminology, spelling and punctuation. Seven adjacent recordings were examined, five captioned; the personality-questionnaire preamble and story handoff are separate screens outside this request. Japanese working transcripts stay local and are excluded from the package. There is no direct audio-audition claim.

Noto Sans SemiBold12 supplies the five captions; existing Fusion Pixel12 supplies the smaller field labels. Full caption widths are161,178,166,233 and85 native pixels. The four entry captions occupy the existing320x36 header band. The confirmation caption uses a140x28 inset within the original gold frame. Keyboard, input fields, date controls and YES/NO buttons remain clear in both native framebuffers.

Only six PICBG members change from verified38: OPNAMEA, OPNAMEB, OPNAMEC, OPBIRTH, OPDECIDE and the39 title footer. Every other compressed member is exact. TIM dimensions, headers, STP flags and pixels outside the declared bands are exact. PICBG remains39,763,968 bytes in its existing ISO extent. Each disc has103 changed raw sectors with valid EDC/ECC; every raw sector outside PICBG, the ISO tables and disc lengths remain exact. Executables, scripts, movies, audio, control handling and timing remain byte-identical to38. No additional RAM/VRAM allocation or emulator-only memory extension is introduced. Original Disc2 lacks these seven voice IDs; its audio remains unchanged.

Final native verification cold boots candidate-v2 through the normal New Game path. Original playvoice calls11711,11712,11713,11710,11714 occur in order with their original arguments. Controller inputs confirm Russiyong, Qualenac and Nack, select12/8, and reach confirmation. All five captions and the39 title footer were inspected in both buffers. The project-owned emulator ran muted, stopped afterwards, and restored its exact813-byte settings. Two earlier harness failures (incorrect callback argument count and guessed birthday callback) are preserved separately; the final helper binds the actual original registry callbacks. No VM jump, name/date fixture, or altered voice arguments is used in the final run.

Both original-disc VCDIFF patches reconstruct every final image byte. See [the review](reviews/v0.1.39.json) for hashes and selected evidence. Cold boot the39 CUE; older emulator states can restore cached38 backgrounds. Existing38 broader-route, successful save/reload, disc-handoff and physical-console qualifications remain open. This is a local test build, with no release or commit created.

Reproduction uses a reconstructed38 baseline in work/output. Run each command without --write first, inspect its plan, then repeat with --write:

```powershell
python tools/creation_voice39_source.py
py -3.11 tools/creation_voice39_asr.py
python tools/creation_voice39_review.py
python tools/build_creation_voice39.py
py -3.11 tools/check_creation_voice39.py
py -3.11 tools/prepare_creation_voice39.py
```

The native wrapper command and final helper hash are recorded in work/source/creation-voice39-session-v3/session-plan.json. Delivery stages are review, package, promote, finish and verify in tools/deliver_creation_voice39.py. Archive older full outputs with `python tools/archive_full_builds.py --version 0.1.39`, then retain ten versions with `python tools/retain_builds.py --version 0.1.39 --keep 10`, each with preview before --write. Intermediate folders are intentionally not overwritten; use fresh paths for a new attempt.
