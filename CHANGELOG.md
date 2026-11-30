# Changelog

## First-public-release download correction — 2026-11-30

- At the maintainer's request, limit v0.8.0 to two full patches for the Japanese originals. Remove upgrade downloads and instructions for private development builds; withdraw their exact catalog identities through the shared Retro Trans protocol. Update the live manifest, validation records, checksums and instructions while preserving the full patches, target images, tag and pinned source archive.

## Release-note structure correction — 2026-11-30

- Reorganized the live v0.8.0 notes to follow SRW-Z: introduction, Apply with a source/patch table and command, changes, validation/testing status, downloads/source, and translation/acknowledgements. Preserved the verified scope and open testing limits. Published patch assets, checksums and tag remain unchanged.

## 0.8.0 public release — 2026-11-30

- Prepared the first public retro-trans/Eberouge repository and release, following SRW-Z's draft-first standard manifest/checksum/validation workflow. Registered both PS1 disc IDs in the central game library for Automatic discovery.
- Carries forward the verified0.1.43 cumulative translation and UI fixes. Only the title footer changes in the game images; all other raw sectors remain exact43, with changed-sector EDC/ECC checked.
- Exports64,284 approved English rows with tools/strip_jp.py. Original Japanese scripts, game binaries, extracted archives and private configuration are excluded from Git.
- Added a box-art social preview using built-in image generation, plus public patching instructions, source/license notices and release validation tooling. Browser automation could not set GitHub's custom social image because URL-policy enforcement is unsupported for the current Firefox browser; the prepared image is available for manual upload.
- Full and upgrade round trips and Automatic recognition cover each disc's original,0.1.42 and0.1.43 inputs. Existing gameplay, save/reload, full-disc-handoff, subtitle-recognition and physical-hardware qualifications remain explicit in the release notes.

## 0.1.43 Meadow heading — 2026-11-30

- Changed Meadow to native12px Fusion Pixel with proportional spacing, centered in its existing112x16 banner texture. Slightly taller glyphs replace the earlier fixed8px character spacing. No Noto Sans is introduced; recorded the user's native pixel-font preference in AGENTS.md.
- The bounded display hook applies to both existing Meadow assignments. Other labels and unsupported inputs use the original narrow path. Existing scripts, wording, gameplay, saves, voices and movies are unchanged. Font data uses private space inside the same12KiB reservation; FWF6 capture guards account for the remaining1KiB scratch.
- 172 CPU cases and both changed-sector parity checks pass. Exact reconstruction and native visual evidence are bound in docs/reviews/v0.1.43.json. Title footer identifies43. No commit or release; broader translation goal remains paused.
- User explicitly requested keeping the current42 game open. Its full BIN/CUE files remain available; only its patch bundle is archived. New43 files are separate, and the user's emulator is left running.

## Gameplay guide — 2026-11-29

- Added docs/gameplay-guide.html: a beginner's guide to objectives, time management, example schedules, Status fields, character and club interests, progression, and saving. Uses the patch glossary and local game scripts; external console-walkthrough observations are linked and edition limits stated. Suggested schedules are not presented as optimized or route-certified. Ending discussion is optional.
- Documentation only; no game build, packaged output, commit, or release changed.

## 0.1.42 questionnaire voice instruction — 2026-11-29

- Added v11715: "Please answer the questions to determine your personality." Three cached recognizers and original CMAKE call context support the translation; accuracy, editorial and proofreading passes cover the complete instruction. Two Noto Sans SemiBold12 lines appear in the empty question area and clear after the original voice, before the first question. No fixed timer or extra confirmation.
- Added one native248x224 caption and blank companions, with two appended CMAKE show/delete calls around its existing fade and blocking voice. All185 existing literal values, question/answer/scoring instructions, original RNG operands, variables, branches, BEGIN and five earlier captions remain intact. Four exact original eye/mouth duplicate pairs share compressed bytes to fit the unchanged PICCH extent; all1920 earlier payloads remain exact.
- Final normal New Game verifies three Latin names,12/8 birthday, confirmation, subtitle during native voice-playing1 and removal at natural flag0/result0, then an unobstructed first question and four English choices. No answer/PC/RNG/scoring fixture. Earlier DEBUG layout with inherited menus is separate evidence. The owned emulator stops and restores exact muted settings.
- Both disc patches reconstruct every image byte; native VM alignment/push-pop and all changed-sector EDC/ECC checks pass. Executables, audio/movies, save format, other scripts, ISO tables and disc lengths remain exact41. Title footer now42. Native resource loads precede voice playback; full routes, resource peaks on hardware, save/reload and disc handoff remain open. Original Disc2 lacks this recording and its audio is preserved. No direct audio audition, commit or release; broader translation goal stays paused.
- Keep42 as the latest full output and ten patch versions33–42. Cold boot the new CUE to replace old cached scripts/resources. Review: docs/reviews/v0.1.42.json.

## 0.1.41 temporary creation voice subtitles — 2026-11-29

- Replaced the five permanently baked spoken instructions with temporary native caption sprites. Both halves load before the original fade/voice, then delete when the existing blocking voice call returns and before the original input callback. No fixed timer, extra input wait, new confirm press or executable hook. Short field labels remain; confirmation returns to "Confirm details".
- Added twenty native show/delete calls through ten appended BEGIN wrappers. Original voice operands, branch addresses, literal values, variable sections and all other scripts remain exact40. Two original168x224 character slots and native blank companions are reused. Thirty sorted caption records fit the unchanged PICCH extent by aliasing only byte-identical blank companions introduced in33; all1890 existing compressed payloads remain exact.
- Native normal New Game checks all five during/after pairs in both framebuffers: voice-playing flag1 during, flag0/natural result0 afterwards. Ten show and ten delete calls execute; three Latin defaults and12/8 birthday still confirm. Empty instruction bands are checked after expiry, and all complete captions/halves are visually reviewed. Native VM stack alignment/push-pop and all changed EDC/ECC pass. Existing subtitle wording retains its accuracy/editorial/proofreading review.
- Executables, movies, audio, save format, ISO tables, disc lengths and all other raw extents remain exact40; larger birthday lettering and English save-year art remain. Temporary native object/loading allocations are added within the original slots/reservations, with loads completed before voice; physical hardware and untested resource peaks remain open.
- Both original-disc patches reconstruct every byte. Owned emulator stops and restores exact muted settings. Keep41 full output and ten patch versions32–41. Cold boot the new CUE to replace old cached scripts/art. Review: docs/reviews/v0.1.41.json. Existing full-route/save/reload/disc-handoff/direct-audition qualifications remain; no release or commit created and broader translation goal stays paused.

## 0.1.40 birthday heading and save-slot year labels — 2026-11-29

- Enlarged the complete birthday instruction to antialiased Noto Sans SemiBold14,276 native pixels plus outline inside the original320x36 header. All39 voice-caption wording and input controls remain intact.
- Translated all six Japanese year markers across BGSAVE and B_SAVE as "Year", including the selectable-row artwork. Accuracy, editorial and proofreading passes cover the new term and six graphic occurrences. Save/load record bytes and field slicing remain unchanged.
- Investigated EVNN101:00F3A: the original also waits before the last of three dialogue rows because the speaker name uses one of the three window rows. Six actual-parser CPU cases verify the complete final row remains queued in both Japanese and English. Native English captures check both pages; no sentence text or source boundaries were changed.
- Only four bitmap members change, including title40. TIM geometry/headers/palettes/STP and pixels outside declared regions remain exact. Each disc changes62 raw sectors with valid EDC/ECC; executable, scripts, audio, movies, ISO table, disc lengths and every other raw file remain exact39. No allocation or timing change.
- Normal New Game/date and bounded original DEBUG story/SAVE previews are recorded in docs/reviews/v0.1.40.json. SAVE uses a private new card and stops before choosing a slot. Both original-disc patches reconstruct every byte; exact muted settings are restored and owned emulator sessions stop. Keep40 full output and ten patch versions31–40. Cold boot the new CUE. Full routes, successful save/reload, populated/old-save compatibility and physical hardware remain unverified. No release or commit created; broader translation goal remains paused.

## 0.1.39 character-creation voice captions — 2026-11-29

- Added complete spoken instructions to surname, given-name, nickname and birthday screens, plus the matching confirmation question. Noto Sans SemiBold captions persist while entering details; smaller Fusion Pixel field labels preserve context. Seven adjacent recordings examined, five captions reviewed for accuracy, clarity and final spelling using three recognizers and original script/field context.
- Changes are limited to five existing backgrounds and the39 title footer. Original TIM geometry, STP flags and all pixels outside caption bands remain exact; each disc changes103 raw sectors with valid EDC/ECC. All non-PICBG sectors, ISO tables, disc lengths, runtime code, scripts, audio, movies and input timing remain exact against38. No additional RAM/VRAM allocation.
- Final normal New Game run verifies the original five voice calls in order, three Latin-name confirmations, birthday12/8 and captioned confirmation in both framebuffers. The owned emulator was muted, stopped, and restored exact settings. Both original-disc patches reconstruct every image byte; review and evidence are in docs/reviews/v0.1.39.json.
- Keep39 as the latest full output and ten recent patch versions30–39. Earlier prototype/harness evidence is preserved. Cold boot the new CUE to avoid old cached backgrounds. Direct audio audition, broader routes, successful save/reload, disc handoff and physical hardware remain unverified. No release or commit created; the broader translation goal remains paused.

## 0.1.38 subtitle and interface readability — 2026-11-29

- Changed all eleven movie subtitle fonts and sixteen existing introduction captions to pinned Noto Sans SemiBold, with original TTF/OFL/provenance included. Movie wording,179 caption pages, existing source holds and timing controls are retained; all7,207 changed frames have native VLC/canary checks and333 decoded visual samples.
- Translated the empty-inventory and no-club states as "No items." and "No club". Completed accuracy, editorial and proofreading passes for these two entries and seven full weekday labels. Planning cards use white outlined full weekdays on a dark backing; source COMRUN activity headings use full weekday names.
- Reflowed626 scripts without shortening wording or changing source dialogue/call boundaries. Proportional Latin letters share the original16px dialogue tiles. Source-prefix/operand audits preserve733 script instruction prefixes,61,887 complete wording operands and45,944 protected operands; literal percent signs retain the native control distinction.
- Added measured choice dimensions, adaptive row/highlight spacing and centered proportional location-menu text. Full status given/surname strings fit the original96px strips; twelve widest Latin glyphs are covered. HUD/status birthday dates use a slash.
- FWF5 uses512 more payload bytes within the existing12KiB reservation, with unchanged heap start, EXE length, original dialogue grid and texture cache allocations. Compacted archive offsets within unchanged ISO extents; both disc lengths remain exact against37. The38 title footer retains github.com/retro-trans.
- Retain the36 queue repair and all five37 loading-card translations. Exact-reconstructing original-disc patches and scoped native/CPU evidence are recorded in docs/reviews/v0.1.38.json. Cold boot the new CUE; older states contain old code and cached archive offsets. Full routes, save/reload, precise audio alignment and physical hardware remain unverified. No release created.
- Keep38 as the latest full output, with ten recent reconstructing patch versions29–38. Failed/intermediate evidence stays separate from the accepted package.

## 0.1.37 illustrated loading and disc-change cards — 2026-11-29

- Localized all five cards in the family: three loading pictures read "Just a moment!" and the two disc-change pictures read "Please insert Disc 1." / "Please insert Disc 2." Reviewed all five for accuracy, tone and final spelling/fit.
- Used built-in ImageGen lettering and background restoration, preserving the original pink/blue bubble style directly on the art. Reused the earlier DRANOI generated candidate and created four additional edits. Selected art, exact prompts, native previews and conversion records are retained in `work/ui/loading37-v1/`.
- Original320x224 direct-color TIM geometry, headers, STP flags and all pixels outside the caption bands remain exact. Only those five PICBG members and the37 title footer change. Executable, queue repair, scripts, gameplay data, movies, voice and intro subtitles remain exact against36. No additional memory or GPU allocation.
- Controlled native loader previews check all five cards in both framebuffers. Both VCDIFF patches reconstruct every image byte. Owned sessions stop and restore exact muted settings. Latest full output is37; ten recent patch versions28–37 are retained. Full disc-swap routes and physical hardware remain unverified. No release created.

## 0.1.36 repeated lesson heading repair — 2026-11-29

- Reproduced30 false page waits from one Monday Martial Magic heading. Mixed single-byte ASCII set the queue-decrement register to zero, causing stale planning text to be reread and the pending count to wrap to64,543. The message is an activity heading, not an insufficient-magic warning.
- Replaced three existing ASCII-tail instructions to preserve the decrement register while skipping only the double-byte update. CPU tests cover54 normal cases/all95 printable ASCII glyphs, mixed CP932, instant/timed output and ring wrap. All finish with exact reader/writer positions; three intentional48-glyph page waits remain intact.
- Native36 drains the18-byte heading exactly, then advances through animation/background changes to the next original source message with no injected confirmations after the first heading and no false page waits. The final event interval contains no captures; a prior corrected trace reached Sunday while capturing but missed callbacks and remains separate evidence. Both discs retain unchanged scripts, gameplay/stat data, window textures, captions, movies and audio; only the executable tail and title version footer change. No additional memory or GPU allocation.
- Both original-disc patches reconstruct every image byte. Owned baseline/final sessions stop and restore the exact muted settings. Latest full output is0.1.36 with ten retained patch versions0.1.27–0.1.36. No release created. Boot the new CUE to load the corrected code; older emulator save states can restore the bug. Physical hardware, full routes and save/reload remain unverified.

## 0.1.35 planning/action labels — 2026-11-29

- Translated fourteen labels on the original planning/action tooltip sheets, including Look, Schedule and Martial Magic, plus the shared native confirmation prompt "Is this correct?" Accuracy, editorial and proofreading passes cover all fifteen entries; complete wording is retained.
- Rendered Fusion Pixel inside the original72x24 cells, preserving gold frames, palettes, TIM dimensions and archive order. Club Activities retains parentheses on two lines. The native prompt keeps the original17-byte literal slot and128x16 texture; one call uses the existing narrow renderer, adding no RAM or code allocation. CPU execution checks all sixteen prompt glyphs and upload bounds.
- Both discs pass changed-member readback with unchanged script, caption-sprite, movie and audio files. Original-disc VCDIFF reconstruction passes both images. Native Look/Schedule hover labels, Martial Arts/Martial Magic selection and the complete English confirmation pass visual review through the original planning flow. The source-bound weekly preview fixture is restored; the owned emulator stops and restores exact muted settings. Earlier guarded debug attempts remain available as evidence.
- Updated the title to0.1.35; only29 pixels change within the version footer. Latest full output is0.1.35; retain ten verified patch versions0.1.26–0.1.35. No release created. Ordinary-route, save/reload, physical-console and prior audio-audition qualifications remain open.

## 0.1.34 Fusion Pixel and date display — 2026-11-28

- Pinned official Fusion Pixel proportional Latin fonts to2026.11.10, with original TTFs, source hashes and OFL/upstream notices included. Applied native12px/10px runtime glyphs, questionnaire/shared-heading VWF, generated localized UI, sixteen introduction captions and all eleven existing movie caption fonts. Existing English wording, Latin defaults, title selector and subtitle timing controls are retained; footer now shows0.1.34.
- Removed the birthday month/day Kanji from all twelve zodiac overlays and the base date strip, replacing them with a slash and blank suffix. Centered narrow numeric rendering stays in the original32x16 slots. Actual controller-driven12/8 birthday and confirmation pass; calendar values and selection handling are unchanged.
- Fixed the separate fixed-width questionnaire renderer with bounded native proportional composition. All176 full questionnaire/header fields fit at a maximum212 pixels without shortening. Native full answers, answer2 highlight/output and following question pass. CPU checks pass190 original Latin converter cases, three non-Latin fallbacks, five overflow/control fallbacks and45 numeric date values.
- Reserved12KiB instead of4KiB, consuming8KiB more original heap. Native bitmap DMA waits before stack release; font payload guards remain intact through natural opening completion/title and five original introduction cases, including the complete71-character Mariann caption and subsequent caption removal. Opening decoder buffers remain within original2MiB RAM and disjoint from the font reservation. Other allocation patterns and physical hardware remain unverified.
- Re-encoded the existing179 movie caption pages in Fusion Pixel without changing wording, source qualifications or audio. All7,207 changed frames pass original native VLC/canary checks, with maximum17,376 declared words below17,408. Inspected333 actual decoded samples:179 cue midpoints,66 compression-stress samples and88 caption boundary samples. Audio/non-video sectors, uncaptioned frames and all eleven movie extents remain exact. The opening completes naturally at header2596 and returns to the title.
- Both disc patches reconstruct every final image byte. Owned emulator sessions stop and restore the exact813-byte muted settings. Failed timing/breakpoint harness attempts and intermediate evidence are preserved. Latest full output is0.1.34; ten retained patch versions are0.1.25–0.1.34. No release created; direct audio audition, full routes and save/reload remain unverified.

## 0.1.33 title, introductions and Latin defaults — 2026-11-28

- Restored three title regions with ImageGen and composited them into the original native TIM, retaining original logo/ornament/border/copyright pixels outside the approved regions. Removed the opaque selector rectangle and duplicate active labels; the original flower uses the native transparent palette index. The footer identifies0.1.33.
- Added all16 complete voiced-introduction captions as native second-slot portrait graphics before voice playback, then deleted them before each profile card. All original142 intro literal/control spans and16 voice directives remain exact. Full wording passes author/independent accuracy, editorial, source-return and proof review using three local recognizers and reused story-source context. Direct audio audition remains unverified; Disc2's originally missing Euross recording is not fabricated.
- Integrated only the reviewed FWN3 mixed-byte name/creation layer, six Latin defaults (Russiyong, Qualenac, Nack), ABC table/tab initialization, narrow nickname row and required technical save-padding migration. The broader31 questionnaire renderer is excluded. Native CPU/editor/caller/capture guards pass, and all three fields open on ABC and confirm the exact Latin strings through ordinary Right/Circle input.
- Retained rejected prototype evidence. Fixed the native FUNC empty-name terminator and YKLZ TIM-NUL kind, then sorted the extended resource directory after native binary search and actual red/green pixels exposed append-only lookup failure. Original1842 record values/data offsets/payloads remain exact. Independent native checks pass32 wrappers,317 bindings,1890 lookups,48 TIM parses and bounded two-slot lifecycle/cleanup.
- All16 corrected captions and16 following cards pass independent native pixel/wording review in both framebuffers. Controlled previews use the original three group cases through Disc1's guarded title/debug entry; no new subtitle confirmation input. Direct Disc2 boot did not reach that entry and was stopped; full route/disc handoff, precise speech alignment, lip motion, save/reload and physical hardware remain open. All owned sessions stopped and restored exact muted settings.
- Both final images retain all eleven0.1.32 subtitled movie extents and raw sectors byte for byte. Both patches reconstruct every byte of the final images. Main script coverage becomes64,290 source English operands plus16 separate audio-only intro captions; twelve source-locked technical records remain outside English counts. The broader translation goal stays paused. No release created.

## 0.1.32 movie subtitle test — 2026-11-28

- Built both discs with 179 English captions across all eleven native movie clips. Production0.1.30 scripts, executable and window art remain byte exact; the title footer identifies0.1.32. The broader translation goal remains paused.
- Re-encoded only7,207 captioned frames as native320x224 STRv3. Original frame/chunk scheduling, movie extents, all XA audio/nonvideo sectors and uncaptioned frames are preserved. Changed video sectors pass EDC/ECC. No movie runtime, buffer allocation or executable changes.
- Rejected partial encodes after actual pixel review exposed damaged letters. The selected14px outlined text passes all179 cue midpoints plus66 compression-stress and88 boundary samples. Full wording is retained. The original VLC routine executes all7,207 changed bitstreams with intact canaries; maximum17,344 declared words and69,478 actual bytes stay inside the unchanged17,408-word ceiling and80,000-byte allocation.
- Preserved an initial XOPA full encode that exceeded the conservative word ceiling in82 frames. Added a local full-encoder word-budget check and repaired exactly those82 frames from the same original-plus-caption RGB inputs; other frames are unchanged. Frozen independent source, input/hash, native and visual addenda distinguish this correction from the rejected trials.
- Completed author and independent textual accuracy, editorial, source-return and proof passes using four local recognition models/checks. Six recognition rows remain held: four likely artifacts, one short OPB sound and one unresolved REND phrase. Direct audio audition, exact alignment and other short reaction/gap coverage remain open; these are provisional subtitle texts.
- Both images pass raw movie readback and unchanged engine/script/window checks. The opening plays naturally through header2596, then normal Start input reaches the title. Both actual RGB24 buffers show clear first/final captions, and the title URL/version passes independent review. The owned emulator is stopped and the exact muted settings are restored. Both patches reconstruct every byte of the images. Failed runtime harness assumptions are retained separately. No release created.
- Kept only the latest0.1.32 full images. Verified and archived the older0.1.30/31 images as reconstructing patches; retained ten patch versions0.1.23–0.1.32.

## Loading-card imagegen candidate — 2026-11-28

- Confirmed the original DRANOI loading caption is a friendly request to wait briefly. Retained the existing English wording, "Just a moment!", and generated a separate candidate using the original pink bubble-letter style directly over the illustration. Saved the generated image and full prompt under work/ui/loading-card-imagegen-v1. Native conversion and in-game integration remain pending; the broader translation goal stays paused.

## Pending combined name/layout experiment — 2026-11-28

- Prepared an isolated 0.1.31 profile against production30, combining the frozen name-entry/creation changes with relocated questionnaire/save-heading helpers inside the original4KiB reservation. Main maps remain64,284 English entries; six reviewed BEGIN defaults are overlaid only for testing. Source and compiler guards preserve all176 full-wording prompt/option/header fields.
- Bounded CPU probes pass176 draws, five fallback-dispatch cases, six name open/confirm cases, four editor interactions and four actual nickname draw spans. Japanese/long ASCII inputs preserve original renderer output; unsupported controls tail-call the original entry unchanged. Retained failed harness runs distinguish instruction-budget and original unsupported-control behavior. These probes do not prove actual screen fit or persistence.
- Added a prototype-only twelve-byte SAVEDATA padding migration: twelve ASCII spaces avoid splitting CP932 padding after odd-byte names while preserving the22-byte record and five date cells.1,144 producer cases pass;572 original odd-prefix cases were invalid CP932. This is functional technical data, never an extra English translation. Production30 retains all twelve original technical fields.
- Production30 packaging passed exact reconstruction for both discs. Archived older29 full images, verified retention and kept only patch versions21–30. No release created. Remaining graphics inventory and independent combined-code/caller review continue separately.
- Both isolated31 discs pass full structural/native verification. Independent review confirms269 guard cases, the complete733-program caller census, exact pre-normalization checks, six full native date/nickname draw spans and capture corruption guards. Actual30-to31 image delta and native new-game checks are in progress; no engine promotion.
- Completed the author's individual-pixel inventory of all125 original window members, split80+45. Recorded49 Japanese UI label occurrences,482 existing Latin label regions,63 numeric groups,44 retained input glyphs and12 unresolved ornamental captions. Independent inventory review continues. Centrally froze31 approved zodiac/legacy labels with exact author approvals; no art integration or script count changes. Background inventory continues separately.

## 0.1.30 — 2026-11-28

- Integrated all 75 remaining miscellaneous programs after complete author and independent accuracy/editorial/source-return/proof review: 3,619 source fields, 623 retained approvals, 2,984 new English entries and 12 preserved technical fields. Imported 99 maps from 100 reviewed source cores. Coverage is 64,284/64,302; the remaining 18 are exactly six deferred BEGIN name fields plus twelve source-locked technical records. 633 programs are English-complete and 635 are resolved including technical fields.
- Preserved all 61,300 prior English ID/value pairs and all 64,284 through required glossary-label refresh. Applied the sole exact author-approved correction restoring in front of the waterfall. Kept conditional claims, uncertain/contradictory lore, unfinished clauses, local gender/age descriptions, joins, native controls and the user opening intact.
- Source-lock three named DEBUG card aliases to 22-byte fullwidth display records while keeping ordinary menu labels/titles in English. Independently classified digit/control/fixture fields retain their original bytes; none are counted as English. The compiler/control audit covers all 733 scripts and verifies exactly 18 remaining source IDs.
- Both final discs pass full verification. Independent reconstruction of the frozen 27 baseline confirms exactly 74 script members plus title version art changed; the FWV8 executable and all 125 window members are unchanged. No name, questionnaire or UI-art experiment is promoted.
- Nine actual waterfall pages and fresh title/surname pass independent review in both framebuffers. The complete location correction, old-book report, believed Falls of Vows identification and romantic sunset survive paging. Three explicit scalar fixtures restore exactly; no name, story-PC or save writes. The required URL/version footer is visible. Owned emulators are stopped and exact original muted settings remain.
- There are 34,160 display/timing flags still requiring review. Names, production layout clipping, other graphics/movies, full routes, save/reload and disc handoff remain open. Both packaged patches reconstruct every byte of the verified images. No release created.

## 0.1.27 — 2026-11-27

- Integrated all 56 reviewed Noische NG programs: 6,457 source rows, 1,332 retained approvals, 5,125 new entries and 109 maps. Coverage is 61,300/64,302, with 3,002 remaining and 560 complete programs. Full author and independent accuracy/editorial/source-return/proof capsules are frozen; no exact peer fixes remained.
- Preserved full wording, controls, runtime joins, glossary and user opening. Environmental/timeline accounts, interrupted playback, local biological descriptions and conditional myth interpretation retain source limits. Provisional Fernando/Casterina and the alternate generation-magic name are scoped to the final myth.
- Fixed the six blank save-slot records by retaining their original 22-byte glyph encoding, with exact source/text/control guards. No name or questionnaire engine experiment is integrated. All 1,725 English choices fit the unchanged layout, with 292 reversible wraps and no unsupported labels.
- Both discs pass full verification. Independent comparison finds exactly 56 NG scripts plus SAVE/LOAD and title version art changed from 24; executable/FWV8, all 125 window members and other script/background members match. Nine myth pages and fresh title/surname pass independent actual-screen review. Two original-entry scalar fixtures restore exactly; no name-width or ordinary-route claim. Empty SAVE rows render and native slot input remains live, but the heading clips and baked year labels remain Japanese. First guard-skipped myth and transient-cache observer failures remain. Both packaged patches reconstruct every byte of the verified images.
- The remaining miscellaneous dialogue batch is staged separately. Full routes, other display/timing flags, questionnaire clipping, names, successful save/reload, movies/graphics, disc handoff and physical hardware remain open. No release created.
- Independently classified three SAVEDATA digit/padding literals as fixed-width technical data. They retain original bytes under source/receipt guards; compiler rejects prose replacements. Coverage still reports 3,002 raw remaining entries and separately identifies three preserved records and 2,999 unresolved entries. The current image's SAVEDATA member remains byte-identical. Generated speaker/caption labels were refreshed with no English ID/value changes.
- Restored exact muted project settings after the dedicated card and boot probes; no host test-card file or successful save was observed. Prevented launch-added trailing newlines in the emulator helper. Retention now includes older full images in nested candidate folders, with original paths bounded and ZIP/patch/CUE/image hashes checked before removal.

## Pending next build — 2026-11-28

- Continued the separate 75-program miscellaneous translation and independent review against the integrated 61,300-entry baseline. Full scope is 3,619 source fields, 623 retained approvals, 2,984 new prose entries and twelve technical records. Staged prose is excluded from coverage.
- Accepted nine source/native-confirmed DEBUG fixtures, codes and lookup fields alongside SAVEDATA's three. Both independent receipts are hash-bound; only technical review collections are accepted. Coordinated substitutions of ordinary/dual-use collections are rejected. Workspace counts remain 3,002 raw remaining, with twelve preserved and 2,990 unresolved; frozen 27 package counts remain historical.
- Three human-readable DEBUG card records have author-approved typed English aliases retaining Nack and sample indices. Source/text/22-byte/control guards emit six fullwidth nickname cells plus the original five numeric cells. Production compilation and original StringDraw slices pass all three with exact glyph IDs; font/GPU leaves are modeled. Full semantic stages, live card display and persistence remain gates.
- Preserved the clinical qualifier in two Science Room experiment lines after full local context and primary dictionary review; later generic experiment branches remain generic. No subjects, species, treatment or outcome added.
- Prepared isolated FWQ2 source/CPU probes for complete two-line questionnaire and save/load headings within existing rectangles. A distinct 0.1.28 diagnostic profile is being checked; production 27 remains FWV8. Do not combine overlapping FWQ2/FWN2 helpers.
- After exact reconstruction and ZIP checks, archived older full 24/26 images as patches and removed only their verified BIN/CUE files. Retained patch versions are 0.1.18–0.1.27. Original discs, captures, failures and metadata remain.
- Actual isolated 28 SAVE displays the complete heading and three empty rows in both framebuffers; independent review passes this limited view. Questionnaire prompts fit, but longer answers still clip. Preserved the failed view and complete live option strings. Traced the unhooked asynchronous answer draw at23A68; isolated29/FWQ3 adds it, with384 bounded CPU call spans passing before actual checks. Production27 is unchanged.
- Retained both original-name observer failures, corrected cache-padding versus glyph-count termination assumptions, and continued the same live session to the questionnaire with all three original names intact. Restored exact original muted settings after stopping the owned28 emulator; no host test-card file exists. Staged fourteen remaining baked plan/action labels for independent review, without art or script-coverage changes.
- Preserved Goslow's local shrine/temple distinction and established Falls of Vows in location dialogue; underwater-story claims and Burtz's waterfall identification retain their uncertainty. No new religion, site identity or supernatural effect added.
- Both29 diagnostic discs pass full verification and exact patch reconstruction. Independent review passes four views across three questions, a two-line answer, highlight movement and the mountain question's one-based native answer2/output2. The first selection observer's zero-based assumption remains a failed record. A future DEBUG heading input still needs declared encoding before promotion. Stopped the owned emulator, preserved exact muted settings, archived old full27/28 images and retained patch versions20–29 only.
- Prepared two native UI-art candidates for fourteen independently reviewed plan/action labels. V1 failed visual review because Japanese outlines remained. Separate V2 reconstructs clean text interiors and retains original indexed geometry, header/CLUT, STP/transparent masks and pixels outside the declared rectangles; actual screen/highlight/readability checks remain open. Neither art candidate is integrated.

## Isolated local name tests — 0.1.25 and 0.1.26 — 2026-11-27

- Kept production at 0.1.24 while testing six reviewed BEGIN defaults through original name entry. Actual full defaults, native confirmations, three empty-name fallbacks and bounded ASCII/Japanese editing pass scoped checks.
- Found and retained an actual 0.1.25 creation-confirmation defect: full names are stored but only six letters display. The separate FWN2 recipe changes three original name draws to the existing narrow renderer within unchanged 96-pixel sprites. CPU dispatch, all 14 profile guards and both-disc verification pass. Actual 0.1.26 creation now shows complete mixed surname, Qualenac and Nack; original source fields remain exact. Editor boundary tests and fresh title/footer pass again.
- Preserved all failed runs and predecessor recipes. Save/load, later consumers, all keyboard modes, disc handoff and physical hardware remain open. No production integration or release. See [name-engine-testing.md](docs/name-engine-testing.md).
- Archived both 0.1.25 diagnostic patches with exact reconstruction, then removed its older full images and obsolete 0.1.15/0.1.16 archives after hash/CUE checks. Retained versions are 0.1.17–0.1.26, with production 0.1.24 working images preserved while the experiment remains separate. Restored exact original muted emulator settings; logs/captures and failed evidence remain.

## 0.1.24 — 2026-11-27

- Integrated 22 Noische event programs after complete author and independent accuracy/editorial/source-return/proof review: 2,424 source rows, 542 retained approvals, 1,882 new entries and 41 maps. Coverage is 56,175/64,302; 8,127 remain and 504 programs are complete.
- Preserved full wording, source uncertainty, runtime joins, controls, canonical names and the exact user opening. Local gender/ability claims, unknown ruins/marks, the unresolved singles actor and deliberately unfinished denial retain their limits. Invitation, partner and gift branches remain distinct.
- Scoped gift terminology reuses illustrated guide to plants and preserves the full lying-down-reading glasses description. Bridal carry and medicated compress retain source context, without added relationship, diagnosis, treatment mechanism or outcome.
- All 1,629 English SELECT labels fit the unchanged layout: 258 reversible wraps, zero unsupported. The executable/window layout remains FWV8; title footer shows 0.1.24. Rebased name-editor/capture work remains isolated and unshipped.
- Dry build passes with 28,596 display/timing flags still requiring review. Both final images pass verification. Five complete medicine-dialogue pages, fixture restoration/free and fresh title/surname pass independent checks. Exactly 22 event scripts and title version art differ; executable/window bytes match 23. Pages 3 and 5 retain selected text while later events are queued. Both packaged patches reconstruct every byte of the verified images.
- The next 56 NG programs and remaining 76 miscellaneous programs account for all 8,127 outstanding entries. Other UI/fit, ordinary names, full routes, timing, movies/audio, save/load, disc change, resource pressure and physical hardware remain open. No release created.

## 0.1.23 — 2026-11-27

- Integrated 35 Noische NN programs after complete author and independent accuracy, editorial and proof review: 4,508 source rows, 977 retained approvals, 3,531 new entries and 75 maps. Coverage is 54,293/64,302; 10,009 remain and 482 programs are complete.
- Preserved full wording, native controls, runtime joins, glossary locks and the exact user opening. Gender/age remains local to source; the reported fictional developmental category, prior beliefs, future help/healing, privacy, disputed claims and unresolved hints retain their limits.
- Reviewed the luck/affirmative wordplay adaptation, named dance/holiday, festival proposals, care object, fieldwork and provisional animal label. No actual wager, victory, Christmas substitution, performance, species lore or playback device is invented.
- All 1,540 English SELECT labels fit the existing three-line layout: 238 reversible wraps, zero unsupported. No executable/window change is planned; title footer shows 0.1.23. Native name-editor/default work remains isolated and unshipped.
- Dry build passes with 27,320 display/timing flags still requiring review. Both final images pass verification. Nine category-explanation pages, three tournament-menu views with native ID 3/shared result 3, fresh title/surname and fixture cleanup pass independent checks. Exactly 35 NN scripts and title version art differ; the executable and window textures match 22. Both packaged patches reconstruct every byte of the verified images.
- The next 22 event programs are staged separately. Full routes, ordinary names, other UI/fit, movies/audio, save/load, disc change, peak resource pressure and physical hardware remain open. No release created.

## 0.1.22 — 2026-11-27

- Integrated 31 Rinder programs after complete author and independent accuracy, editorial and proof review: 4,214 source rows, 831 retained approvals, 3,383 new entries and 69 maps. Coverage is 50,762/64,302; 13,540 remain and 447 programs are complete.
- Applied one exact author-approved paint-set apology correction. Preserved full wording, uncertainty, runtime joins, canonical names and the user opening. The adjacent accidental-fall account remains distinct from the later denial of harmful intent; inferred fight conditions remain documented as inferences.
- Kept Confetti Dance, academic exam, fur seal and wandering-eye terminology scoped to the source scenes. Preserved the flowerpot/container, disputed claims, rehearsal chronology and local Noische gender evidence without inventing ownership, outcomes or explanations.
- All 1,449 current English SELECT labels fit the unchanged three-line layout: 211 reversible wraps, zero unsupported. The Rinder scope has 111 labels and 21 wraps. FWV8 engine, memory reservation, menu texture and native ID behavior remain unchanged from 21; the title footer now shows 0.1.22.
- Dry build passes with 24,811 display/timing flags requiring further review. Both final images pass verification. Four apology pages, the training menu/Down highlight/native ID 2 and shared result 2, and fresh title/surname checks pass independent review. Temporary name fixture restoration/free passes. Original scripts may update ephemeral flags; full routes and saves remain separate. The final apology page retains target text while the following event is queued. Both packaged patches reconstruct every byte of the verified images.
- Noische's 35-program batch continues separately. Full routes, ordinary names, other UI/fit, movies/audio, save/load, disc change, peak resource pressure and physical hardware remain open. No release created.

## 0.1.21 — 2026-11-27

- Integrated 22 Coh programs after complete author and independent accuracy, editorial and proof review: 1,506 source rows, 350 retained approvals, 1,156 new entries and 30 maps. Coverage is 47,379/64,302; 16,923 remain and 416 programs are complete.
- Preserved full wording, original IDs, runtime joins, canonical names and the exact user opening. Unconfirmed reports, century-end imagery, unknown causes, medicine/fruit outcomes and the quoted Auntie address retain source uncertainty and force.
- Replaced experimental20's overlapping text bank with a separate 40-word bank, clear of the original item-window frame. The right-aligned menu leaves the scene-caption strip on the left.
- Added three-line choices with two visible rows. Only wrapping spaces become line breaks in compiled data; source controls and option IDs remain. All 190 current static long choices fit three 20-cell lines without cuts. The frame, cursor, highlight, clear and scrolling cache use 48px rows only for talk templates; other modes retain their native behavior. All 1,901 original SELECT arguments are contiguous direct static literals; no associated SVAR references, intervening joins or argument-count mismatches were found. Other UI remains separate.
- FWV8 uses 2,304 bytes inside the unchanged 4 KiB reservation; the EXE append grows from 2 KiB to 4 KiB. The 200x96 frame and two-slot text cache stay within their original texture banks. Capture scratch is 1,792 bytes. The skin grows 4,224 bytes over the original; peak resource pressure and physical hardware remain unverified.
- Native boot/font/message/paging/letter checks, 84 position cases, 12 original menu-init cases and five narrow-renderer cases pass. Both final images pass verification. Seven native Down/Up menu captures and the untouched 4,608-byte item-frame cache pass; three-line wording and Terrace caption are visible in two further captures. Corrected native GUI confirmation verifies option 1 and shared result 1 before GUI close. Earlier confirmation helpers remain explicit FAIL. Coh dialogue and fresh title/surname captures are independently reviewed. Both packaged patches reconstruct every byte of the verified images.
- Rinder's next 31 programs are independently reviewed and prepared separately (3,383 new entries); Noische's 35-program batch is underway. Full routes, ordinary names, other UI/fit, audio timing, save/load and disc change remain open. No release created.

## 0.1.20 — 2026-11-27

- Retired experimental layout: independent resource audit proved its text cache overlaps the original WITEM frame by 1,536 bytes. CPU and scoped text captures remain valid evidence only. Version 0.1.21 is being developed with a separate native bank; do not treat 0.1.20 as a finished play build.

- Integrated 22 Coh programs after complete author and independent accuracy, editorial and proof review: 1,506 source rows, 350 retained approvals, 1,156 new entries and 30 maps. Coverage is 47,379/64,302; 16,923 remain and 416 programs are complete.
- Preserved full wording, original IDs, runtime joins, canonical names and the exact user opening. Unconfirmed reports, century-end imagery, unknown causes, medicine/fruit outcomes and the quoted Auntie address retain source uncertainty and force.
- Added two-line choices with three visible rows. Only wrapping spaces become line breaks in compiled data; source controls and option IDs remain. All 81 current static long choices fit two 24-cell lines without cuts. The frame, cursor, highlight, clear and scrolling cache use 32px rows only for talk templates; other modes retain their native behavior. Runtime joins and actual views remain separate checks.
- FWV7 uses 2,304 bytes inside the unchanged 4 KiB reservation; the EXE append grows from 2 KiB to 4 KiB. The 232x80 frame and three-row text cache stay within their original texture banks. Capture scratch is 1,792 bytes. The skin grows 1,856 bytes over 19; peak resource pressure and physical hardware remain unverified.
- Native boot/font/message/paging/letter checks, 84 position cases, 12 original menu-init cases and five narrow-renderer cases pass. Final-image and native visual checks are pending. Packaging is pending.
- Rinder's next 31 programs are staged separately. Full routes, ordinary names, other UI/fit, audio timing, save/load and disc change remain open. No release created.

## 0.1.19 — 2026-11-27

- Integrated 21 Helen and Mular programs after full author and independent accuracy, editorial and proof review: 1,383 source rows, 289 retained approvals, 1,094 new entries and 29 maps. English coverage is 46,223/64,302; 18,079 remain and 394 programs are complete.
- Preserved source ambiguities, conditional kisses, rumors, medicine claims/outcomes, complete imagery, runtime joins, glossary terms and the three exact user opening approvals.
- Fixed the observed subject-menu truncation by widening its native text viewport and frame. Full Liberal Arts & Sciences is retained. The five-row cache and scrolling logic remain original; arrow texture is moved within its existing page. A bounded X clamp keeps the wider talk menu on screen. Other styles keep original positions.
- The native payload grows from 1,664 to 1,792 bytes within the same 4 KiB reservation; the 2 KiB EXE append is unchanged. Capture scratch is 2,304 bytes. The frame asset grows by 2 KiB in the original loader; worst-case heap headroom and physical-console behavior remain unverified. Existing native checks and 84 menu-position CPU cases pass. Both images pass verification. All six menu captures and five Helen narration pages pass independent visual review in both framebuffer panes; fresh boot reaches the versioned title/footer and surname heading. Both packaged patches reconstruct every byte of the verified images.
- Added a native menu/scroll preview and a static audit of 1,276 approved SELECT operands, flagging 75 wider candidates without shortening wording. Debug name fixtures now validate source indices before connection and install at guarded opcode zero; all thirteen forms pass original native allocation/getter/free checks. Both rejected Helen attempts are retained as failures.
- Only 0.1.19 full BIN/CUE pairs remain in output. Ten verified patch versions are retained, 0.1.10 through 0.1.19; original Japanese discs are preserved.
- Coh's 22 remaining programs are being translated separately. Full routes, ordinary names, other UI/fit, voice timing, save/load, disc change and physical-console checks remain open. No release created.

## 0.1.18 — 2026-11-27

- Post-package native menu check found the full subject label clipped and the Lake caption partly covered. See v0.1.18-menu-baseline.json; the separately observed story/title passes remain valid.

- Integrated all 18 remaining Mariann story programs after author and independent source, editorial and proof review: 1,968 source rows, 445 retained approvals and 1,523 new entries. English maps cover 45,129/64,302 entries; 19,173 remain and 373 programs are complete.
- Preserved complete wording, original IDs, runtime-name boundaries, rumor uncertainty and distinct choice outcomes. Existing swimming-competition terminology remains consistent, and the hill legend remains descriptive because its location is unknown in these scenes. Both images pass verification; exactly the 18 Mariann script members and versioned title differ from 0.1.17. Engine, window art and other script/background members are byte-identical.
- All eight native pages of the seaside legend and location answer pass root and independent visual review in both framebuffer panes. The complete condition, promise, romantic question and final admission remain visible. A temporary name fixture is restored and freed. Cold boot reaches the English title/footer and surname heading. Ordinary names, full routes, voice timing, save/load, disc change and physical hardware remain open.
- The build flags 20,752 entries for display/timing review. Helen and Mular translation continues separately. Both packaged patches reconstruct every byte of the verified images. No release created.
- Only 0.1.18 full BIN/CUE pairs remain in output. Ten patch versions are retained, 0.1.9 through 0.1.18; original Japanese discs are preserved.

## 0.1.17 — 2026-11-27

- Integrated all 25 remaining Castele story programs after author and independent source, editorial and proof review: 2,368 source rows, 472 retained approvals and 1,896 new entries. English maps cover 43,606/64,302 entries; 20,696 remain and 355 programs are complete.
- Preserved all frozen approved values, original IDs, runtime-name boundaries and source ambiguities. Mariann's gift scene retains its explicit speaker despite its Castele filename. Both images pass structural and native-code checks. Exactly the 25 Castele script members and versioned title differ from 0.1.16; the engine, window archive and other script members are byte-identical.
- All four native pages of Castele's family explanation pass root and independent visual review in both framebuffer panes, including the complete succession duty and final dream statement. A temporary player-name fixture is restored and freed. Cold boot reaches the English title/footer and surname heading. Full routes, ordinary names, audio timing, save/load, disc change and physical hardware remain open.
- The build flags 19,752 entries for display/timing review. Mariann's remaining programs are being translated separately. Both packaged patches reconstruct every byte of the verified images. No release created.
- Only 0.1.17 full BIN/CUE pairs remain in output. Ten versions are retained as patches, 0.1.8 through 0.1.17; original Japanese discs are preserved.

## 0.1.16 — 2026-11-27

- Integrated all 19 remaining Ferdene story programs after source, editorial, proof and independent review: 1,373 source rows, 278 retained approvals and 1,095 new entries. English maps cover 41,710/64,302 entries; 22,592 remain and 330 programs are complete.
- Independently reviewed all 25 fields in Ferdene's older letter and applied 19 exact author-approved corrections. Restored full childhood recollections, the recent change of mind, comparison with childhood purity, noon today and the listener-directed request for an answer. Original IDs, name/header/confession/signature fields and source controls remain.
- Added paired narrow lettering for twenty letter-body fields, wrapping around the corner decorations. A Ferdene-only screen origin and16px row pitch, three skipped empty spacing calls and reduced header padding preserve full wording and all original language/voice/page calls. The18x13 grid,936-byte metadata,288x208 atlas,4KiB reservation and2KiB EXE append remain unchanged. Native CPU checks and both rebuilt discs pass.
- All three corrected letter pages pass root and independent visual inspection in both framebuffer panes with a restored12-character name fixture, comparing all25 fields and19 corrections. Final cold boot reaches the English title/footer and surname heading. Preview fixtures use original DEBUG entry and restored name/affection records; ordinary names, saves, routes, audio timing and physical hardware remain open. Both packaged patches reconstruct every byte of the verified images.
- The build flags18,567 entries for display/timing review. Castele's25 programs have cleared separate author/peer review and are staged for the next integration; Mariann translation continues. No release created.
- Only the latest0.1.16 full BIN/CUE pairs remain in output. Ten patch versions are retained,0.1.7 through0.1.16; original Japanese discs are preserved.

## 0.1.15 — 2026-11-27

- Integrated 31 reviewed Stainberg, Vaichel and Heiderr story programs: 3,176 source rows, 773 retained current approvals and 2,403 new entries. Maps cover 40,615/64,302 entries; 23,687 remain and 311 programs are complete.
- Reconciled overlapping frozen drafts against their own source and independent review hashes. Applied two approved meaning/force corrections and preserved the user's exact three-row EVHID104 opening, including Whoa, with its comma. Original IDs, runtime-name joins and deliberate interruptions remain intact.
- Both images pass structural and native-code verification. Cold boot reaches the English title with URL/version footer and surname heading. Four native dialogue pages show the complete revised taunt, its final front! and Coh's reply in both framebuffer panes. No player-name fixture was used; later fields, full routes and voice timing are not established by this test.
- The build flags 17,839 entries for display/timing review. Native name editing, save/load, disc change, UI/movies/audio and physical hardware remain open. Ferdene dialogue is being translated and reviewed separately; no release created.
- Both packaged patches reconstruct every byte of the verified disc images. Only 0.1.15 full BIN/CUE pairs remain in output; ten versions are retained as patches (0.1.6 through 0.1.15).

## 0.1.14 — 2026-11-27

- Integrated all 16 reviewed Nelt story programs through 37 English maps, adding 1,922 entries and preserving 557 approved labels. Coverage reaches 38,212/64,302 with 26,090 remaining.
- Applied 12 author-approved source and editorial corrections after independent review of 2,479 rows. All original row IDs and runtime-name boundaries are retained.
- The three user-approved EVHID104 opening lines remain authoritative. Further character stories are undergoing translation and independent review.
- Bounded the native message callback's temporary voice-prefix copy to its existing 40-byte buffer. Complete displayed text uses the original argument. All 13,149 source voice directives fit, with a maximum length of 17 bytes. Native tests preserve full long dialogue, saved registers and the caller stack.
- Both final images pass structural and native-code checks. Live native rendering preserves the complete long-message regression and the Nelt runtime-name predicate in both framebuffer panes. A compiled line break prevents splitting "right" across lines without changing the translation. Cold boot reaches the English title with URL/version footer and surname heading.
- The correction changes two in-place instructions and uses an existing bounded-copy routine within the original console allocations. Native name editing, full routes, voice timing, save/load, disc change, the 16,140-entry fit/timing backlog and physical hardware remain open. No release created.
- Packaged verified VCDIFF patches for both discs; each reconstructs every final image byte. Output retains only the 0.1.14 full test images. Older builds are preserved as patches, with ten versions retained (0.1.5 through 0.1.14).

## 0.1.13 — in progress

- Added the three user-approved EVHID104 opening thoughts, preserving the exact comma in Whoa, and both complete sentences. Both rebuilt discs pass structural/native-code verification, and all three fields are visually verified across three native pages in both framebuffer panes. The current source count is36,290/64,302 with28,012 remaining. The full EVHID104 staged import must retain these approved values.
- The development build has an open long-message callback copy issue found in later dialogue testing. Full-route verification and that correction remain in progress.
- Integrated 5,550 reviewed source rows across 31 Euross and Elts story programs after author and independent accuracy/editorial/source-recheck/proof passes. Added 4,361 newly covered operands while retaining 1,189 approved labels and captions: coverage is 36,287/64,302, with 28,015 remaining and 264 complete programs.
- Applied 14 approved new-batch meaning/pause corrections and the matching older O_ELT02 interrogation correction, followed by eight mechanical Ferdene spelling fixes after a whole-corpus scan. Locked the existing seasonal festival and New Year Festival terminology.
- Added an ordinary-story preview through the guarded original DEBUG/DEB2 selector, with native FIFO/glyph observations to associate displayed pages with queued callbacks. The 0.1.12 baseline captures only the end of the first voiced message; earlier fields are not established by those snapshots.
- Reused the native unvoiced page-wait path for third-row overflow with a voice handle: one changed instruction byte, unchanged queue, glyph grid, font payload, heap/VRAM reservations and EXE size. Thirteen isolated native CPU cases pass. Independent native review passes eight observed story pages/12 fields and all five letters plus six narration pages/36 fields; 11 later story fields and voice timing remain unverified. The build flags 14,706 operands for rendered fit or timing review.
- Both images pass structural/native-code verification. A fresh Disc1 boot reaches the English title/footer and surname heading; window graphics, all16 profiles, NK_YOU and BEGIN remain byte-identical to0.1.12. Additional Ferdene branch fitting and packaging remain in progress.
- Name-editor experiments and six English defaults remain isolated from production. Full routes, remaining UI/movies/audio, save/load, disc change and physical hardware remain open. No release created.

## 0.1.12 — 2026-11-27

- Letter-layout revision: use x=60 on middle rows and x=85 beside the upper/lower paper decorations, with the normal TextOut origin unchanged at 7. Preserve all wording, 18 columns, 13 rows and existing page/voice calls. All five pages and following narration pass independent native visual review in both framebuffer panes; both final discs pass structural/native-code verification.
- Native isolated CPU checks exercise all 13 rows, source-marker and pointer guards, the original prologue and delay-slot load. The FWV3 payload remains 1,280 bytes inside the same 4,096-byte reservation; EXE growth remains 2,048 bytes. Physical hardware and full routes remain unverified.
- Translation coverage is unchanged at 31,926/64,302 source operands; 32,376 remain. No release created.

## 0.1.11 — 2026-11-27

- Development snapshot: native acceptance review shows complete wording and improved paper margins, but ornament overlaps remain. No overall letter-layout pass; correct in0.1.12. Both disc and native-code checks pass.
- Completed all 85 O_ Memories programs: 4,080 source rows reviewed in consecutive <=80-row slices with adjacent context, independent source/editorial/proof review and author rechecks. Added 3,106 newly covered operands, reaching 31,926/64,302; 233 programs have no remaining extracted source entries.
- Applied 14 reviewed corrections for full predicates, grade-versus-age, romantic hopes, sentence flow, vocative continuation case and an explicitly unresolved knower. Restored 52 approved caption alignment values mechanically after those fixes. No glossary conflicts remain.
- Captured/reviewed all five original Euross letter pages in both buffers. Complete words were visible, but paper/ornament clearance was poor. Candidate layout preserves wording/page/voice calls, skips three empty statements, adds compiled signature padding and a letter-only x=13 origin; the default origin stays 7. Native CPU/row-model tests pass, with corrected live rendering pending.
- Reused existing console boundaries: font payload 1,280 bytes inside the same 4,096-byte reserve; EXE growth remains 2,048 bytes; native 18x13 grid/936-byte metadata/288x208 atlas remain. Capture scratch is 2,816 bytes, with an ABI marker protecting against older clients. Increased ordinary string pools and full routes still require hardware testing.
- The build flags11763 script entries for actual display/timing review. Native name editing, remaining story/UI/movies/audio, save/load, disc change, Mt. Kijin pronunciation and physical-console tests remain open. No release created.

## 0.1.10 — 2026-11-27

- Completed eleven confession programs: all 1,213 source rows translated in consecutive slices of at most 80 rows with adjacent context, author accuracy/editorial/source-recheck/proof passes and independent source review. Added 824 previously uncovered operands, reaching 28,820/64,302; 148 programs are fully covered and all NK_ confession and TK_ visit programs have English entries.
- Applied 4 new-batch corrections, preserving direct quotation direction in Museum's advice. Independently re-examined 45 previously translated Euross/Helen letter rows and applied 15 exact corrections; full details and row boundaries take priority over old compressed wording. See docs/reviews/v0.1.10.json.
- Added a bounded retention utility. Its isolated fixture proves only obsolete patch artifacts are removed; changed latest images and duplicate versions fail before deletion. The real dry run identifies only 0.1.0 for pruning after this new verified bundle is available.
- Both final discs pass structural and native-code verification. The cold-boot test reaches the English title with 0.1.10 footer and surname entry. All sixteen profile members remain byte-identical to 0.1.9 on both discs; only the versioned title background changes. Actual confession/letter rendering remains pending.
- The build flags 9470 script operands for actual rendered fit or timing checks. Native name editing, remaining story/UI/movie material, audio-only introductions, save/load, disc switching and physical hardware verification remain open.

## 0.1.9 — 2026-11-27

- Completed the remaining 36 visit/outing programs: 4,464 source rows, reviewed in at-most-80-row slices with adjacent context and independent accuracy, editorial, source-recheck and proof passes. Added 3,164 previously uncovered operands, reaching 27,996 of 64,302. All `TK_` programs now have English entries; 137 programs have no remaining extracted source entries.
- Applied thirteen reviewed accuracy corrections: six replies restore the established "I come here" predicate; seven requests retain another outing without adding a requirement to revisit the same destination. Source character-specific imagery, preferences, emotional force, interruptions and native controls remain intact.
- Moved Heiderr's short dream continuation and Trait heading sixteen pixels right to clear the portrait sleeve found during live 0.1.8 review. All wording and font sizes are preserved. The other fifteen profile previews are byte-identical.
- Both discs passed structural and native-code verification. A cold boot reached the English title and surname entry; native senior-profile regression passes all five cards in both buffers, including Heiderr. Built profile sets differ from0.1.8 only in LDBG14; the title texture also updates its version footer. Added verified group-select preview and documented the failed marker-length guard attempt.
- Locked the existing location-table name Falls of Vows in the glossary for the next confession-outing batch.
- The build flags 8,798 script entries for actual display/timing checks. Name-editor support, remaining story/common events, voice-only introductions, movie work, save/load, disc switching and physical hardware testing remain open.

## 0.1.8 — 2026-11-27

- Development snapshot: live profile review passes fifteen cards but finds Heiderr's sleeve obscuring the initial "s" in "soldier" and part of the "Trait" heading. Retain the snapshot for history; correct the two placements and retest in 0.1.9.
- Completed ten visit programs: seven Noische variants and the Stainberg, Vaichel, and Heiderr first visits. All 1,173 source rows received accuracy, editorial, source-recheck, and proofreading passes, followed by independent review in slices of at most 80 rows with adjacent context.
- Added 878 previously uncovered operands, reaching 24,832 of 64,302. There are now 101 programs with no remaining extracted source entries; 39,470 operands remain.
- Applied seven reviewed corrections: restored the established subject and coming-here verb in one reply, retained the concessive force of two deliberately unfinished reproaches, and lowercased four clauses after runtime-name vocatives. Preserved Noische's route-dependent gender, full threat strength, who asks whom for help, and native argument/concatenation boundaries.
- Retained the original texture geometry, font reservation, dialogue controls, and aligned VM stack. The fit report flags 6,633 entries for actual rendering or timing checks. Full routes, UI/movie work, save/load, disc switching, and physical hardware verification remain open.
- Added guarded profile-demo entry through the original title switch's debug value 99. The helper omits the debug menu's own dialogue setup so it cannot cover profile text, and accepts runtime-uppercase resource markers. All sixteen cards were captured with verified scratch/register restoration and independently inspected; the Heiderr obstruction is a portrait/layout issue, distinct from the corrected preview setup.
- Added a process-owned GDB readiness wait and native name-initialization probe. The original name editor counts two-byte units and has a six-character input limit; unmodified ASCII surname initialization truncates Russiyong, so the six BEGIN defaults remain pending a bounded mixed-encoding editor change.

## 0.1.7 — 2026-11-27

- Completed Helen's and Mariann's first visit scripts: all 540 rows reviewed in consecutive slices with adjacent context, followed by independent accuracy, editorial, and proofreading passes. Applied two meaning corrections, three grammar corrections, and six bouquet-term normalizations. Added 418 newly covered operands, reaching 23,954 of 64,302; 91 programs now have no remaining extracted source entries.
- Localized all sixteen illustrated attract-mode profiles, including names, birthdays, 42 separate interests or skills, dreams, and traits. Independently checked the original cards and all sixteen English raster previews. Profile text is tracked separately from the script-operand baseline; the adjacent voice-only introductions still need transcription and English captions.
- Matched every profile to its exact unlettered scene background. Recreated the blue text panels and rendered the complete English wording at 13 pixels without abbreviation. Native texture headers, dimensions, VRAM positions, transparency flags, and every pixel outside the original panels are preserved; unrelated backgrounds remain unchanged.
- Added a native profile-callback capture helper. The fit report contains 6,085 script entries requiring actual display or timing review. Full route, save/load, disc-switching, and physical PlayStation checks remain open.
- Both final discs passed the expanded verifier. Disc 1 cold-boots to the English 0.1.7 title and surname-entry screen, with inspected native VRAM captures. The first profile observer captured character introductions before the text cards; its corrected post-fade-in capture loop still needs a live pass. In-game profile sequence and voice-caption verification remain open.

## 0.1.6 — 2026-11-27

- Fixed a native VM stack-alignment fault after text relocation. The game places its word stack directly after the CODE payload; appended strings now retain the original four-byte alignment. Earlier development builds can fault on unaligned word accesses. The regression test reproduces the old failure and exercises native stack initialization, immediate push, register pop, and register push with the corrected layout.
- Completed the Euross, Mular, and Forlarz visit scripts: 814 source rows reviewed in consecutive slices, with independent accuracy, editorial, and proofreading passes. Added 631 previously uncovered operands, reaching 23,536 of 64,302.
- Applied eight review corrections for deliberate unfinished clauses, requests, and punctuation across runtime-name lines. Restored the approved Forlarz room caption after a corpus-wide glossary scan and recorded it in the review lock list.
- Eighty-nine programs now have no remaining extracted source entries. The fit report flags 5,841 entries for actual display or timing checks; full-route and physical-hardware verification remain open.
- Added focus-independent native VRAM capture and a repeatable boot test. Disc 1 reaches the English 0.1.6 title and surname-entry screen with inspected captures. Verified scratch RAM/register restoration, corrected provisional questionnaire callback addresses, and hardened emulator stop/start and debugger resume handling.

## 0.1.5 — 2026-11-27

- Completed the school trip, greening activity, sports-day reactions, Euross's broken-window and bullying incidents, and Stainberg's festival painting scene. Reviewed all 1,123 source rows in these seven programs through accuracy, editorial, and proofreading passes.
- Added 922 previously uncovered English operands, bringing coverage to 22,905 of 64,302. Eighty-six script programs now have no remaining extracted source entries.
- Applied 24 reviewed corrections to report-card dialogue, Morutes's second visit, illness silences, and the final exam label. Preserved the original row boundaries, voice and page controls, and runtime-name joins.
- Added an isolated native-message probe and regression checks for argument newlines, inline names, voice tags, and page breaks. Translation review and in-game display checks remain separate; the build reports 5,481 fit or timing checks.

## 0.1.4 — 2026-11-27

- Localized the term and magic exam scorecards, all eight report-card dialogue scripts, and the club-day announcements.
- Completed the evening and illness scenes and continued the later character visits and graduation encounters.
- Localized the nine status-screen labels in the original texture cells. Checked the report-card score columns against the original 18-glyph renderer capacity and retained the original voice, animation, choice, and page controls.
- Completed all remaining graduation encounters and the wedding dialogue, and finished Morutes's second visit script. Added 2,995 English operands for 21,983 total.

## 0.1.3 — 2026-11-27

- Translated the illustrated loading-card prompt and the weekday and daily-activity labels used by the calendar scripts.
- Added the opening recap, Coh's and Morutes's first meetings, Castele's weekend outing, item and Virtual Disc descriptions, and the Magic Festival dialogue.
- Continued the visit scripts and club introductions, preserving the original choices, voice tags, page breaks, and runtime player-name and destination joins.
- Completed seven character visit scripts and all eleven club introduction scripts. The build adds 2,826 English entries and brings coverage to 18,988 of 64,302 extracted source operands.

## 0.1.2 — 2026-11-26

- Applied glossary labels to 12,671 voiced speaker operands and localized 927 additional scene captions through the shared scene variable.
- Translated and reviewed 1,120 character-visit operands, plus the first Ferdene and Stainberg meetings.
- Routed captions through the game's narrow ASCII renderer and added support for mixed ASCII and two-byte glyphs in dialogue joins. Both changes keep the original VRAM boundaries and dialogue queue size.

## 0.1.1 · 2026-11-26

- Translated all 696 extracted ending rows, the 91 Memories rows, and selected calendar, school-transfer, and graduation dialogue.
- Localized five character-creation backgrounds and the active name-entry tabs. Advanced the version on the title screen.
- Added the ending scroll's native two-byte encoding and variable-width font support. Direct long operands now break at word boundaries while the original script rows and runtime name joins are preserved.
- Added script coverage reporting and sampled movie inventory. The rest of the game and scene-by-scene fit verification are in progress.
- Added support for uncompressed YKLZ members so archive-wide texture audits can continue past the stored images.

## 0.1.0 · 2026-11-26

- Added two-disc inventory, ARCH and YKLZ tools, and a CP932 extractor for 733 SCRP programs.
- Added English for the title menu, all 173 questionnaire strings, selected system messages, and shared item, location, roster, calendar, and club tables. The build relocates 447 script strings in 11 programs.
- Added the initial glossary and a dialogue renderer patch with variable horizontal advances for Latin glyphs.
- Added an isolated, muted DuckStation setup, GDB commands for RAM, registers, input and tracing, and a save-state RAM and VRAM reader.
- Added `github.com/retro-trans` and `0.1.0` to the bottom-right title art. Produced local BIN/CUE builds for both discs and verified their archive readback and the font and VM code paths in a MIPS harness.
- Screen fitting remains open for 75 script strings. Japanese dialogue, embedded texture labels beyond the title, and movie captions still require localization work.
# Release tooling follow-up —2026-11-30

- Resolve draft releases by database ID before checking uploaded asset hashes; GitHub's tag endpoint does not expose drafts. The published v0.8.0 tag, game images, patches and source archive remain unchanged.

