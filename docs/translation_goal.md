# Goal for the Eberouge English edition

Complete the English localization of the two-disc PlayStation edition, including story routes, endings, choices, status and screen labels, and any readable text embedded in graphics or movies. Verify the translated scenes, new game and save/load flows, and the disc change using the actual patched images.

The baseline is the 64,302 Japanese-bearing script operands in `docs/text-coverage.json`. Some operands are layout, data, or control strings. Record their role and retain the required bytes when they are confirmed. Use [coverage.json](coverage.json) for the current exact script counts. Graphics and movie progress are tracked separately from the script counts.

Coverage keeps `remaining` as the original count of source operands without English maps. `preserved_technical` records independently classified data that must retain its bytes; `unresolved` subtracts those records without counting them as English. The integrated 30 workspace has 64,284 English entries, twelve preserved technical fields and six unresolved BEGIN name fields. The frozen 27 package records the earlier three-field classification. See the [SAVEDATA review](reviews/SAVEDATA-structured-record-classification-peer.json), [DEBUG review](reviews/DEBUG-DEB1-consumer-classification-peer.json) and [policy](../work/ui/preserved-script-data.json).

## Current separate work

All 75 miscellaneous programs are integrated into 0.1.30 after full author and independent review: 3,619 source fields, 623 retained approvals, 2,984 new English entries and twelve preserved technical fields. All 61,300 earlier English values remain exact. Three named DEBUG save records use guarded 22-byte English display encoding; their aliases pass original native field-slice probes with modeled font/GPU leaves. BEGIN's six names remain technically deferred. Both final discs pass verification, scoped native visual checks and byte-exact packaged-patch reconstruction.

Isolated 0.1.25/0.1.26 name tests establish full Latin defaults, three original empty-name fallback executions, representative input in all retained modes, corrected creation rendering and one ordinary questionnaire-to-COMRUN thirteen-form generation path. Production names/engine remain unchanged. The six-record empty-slot compiler fix is integrated into 27. Successful save/reload, filled records, later consumers and disc handoff remain open. See [name-engine-testing.md](name-engine-testing.md).

Versions 0.1.25/26 were reserved for name experiments and 0.1.28/29 for layout experiments. Production is 0.1.30. Revalidate isolated profiles against any new production map/tool baseline before further tests. The actual 28 SAVE heading passes its bounded view, but questionnaire answers still clip. Version29 adds the observed asynchronous answer-draw path: three questions, four views, a two-line answer and native answer2/output2 pass independent checks. Wider UI and persistence checks still prevent production promotion. Only latest30 full images remain; retained patch versions are21–30. Version31 is reserved for a separate combined name/layout experiment against the30 baseline; main English maps stay unchanged.

## 0.1.30 local checkpoint

- English maps cover 64,284/64,302 source operands. Exactly six BEGIN name fields and twelve technical data/control fields remain outside English maps; 633 programs are English-complete and 635 are resolved including technical fields.
- Both discs pass full verification. Independent reconstruction of the frozen 27 baseline confirms exactly 74 script members and title version art changed; all 125 window members and the FWV8 executable remain byte-identical. All prior English values, technical records, controls and typed display targets pass their checks.
- Nine actual waterfall pages and fresh title/surname pass independent review in both framebuffers. The complete spatial correction and uncertain identification remain intact through native paging. Three scalar fixtures restore exactly; no ordinary-route, voice, new name-width or save claim. Both packaged patches reconstruct every byte of the verified images. Names, production layout clipping, other graphics/movies, full route/timing/resource checks, save/reload and disc handoff remain open. No release created.

## 0.1.27 local checkpoint

- English maps cover 61,300/64,302 entries; 3,002 remain and 560 programs are complete. Added 5,125 reviewed NG entries while preserving 1,332 existing approvals; 109 maps have complete author and independent review.
- Both discs pass full verification. Exactly 56 NG scripts, SAVE/LOAD and title version art differ from 24. The executable and all window textures remain unchanged. Six empty save-slot labels now preserve the original 22-byte record width under exact compiler guards. All 1,725 English choices fit the existing layout.
- Nine actual myth pages, exact progress-fixture restoration and fresh title/surname pass independent review. Empty SAVE rows render without the old fault, but the heading clips and the baked year label remains Japanese. The first myth guard skip and first slot observer's transient-cache assumption remain failed evidence. No LOAD screen, filled-record or successful save/reload claim. Both packaged patches reconstruct every byte of the verified images.
- Other UI/fit, ordinary names, all routes/timing, filled saves and persistence/reload, graphics/movies, disc change, peak resource pressure and physical hardware remain open. Experimental questionnaire/name renderers remain unshipped.

## 0.1.24 local checkpoint

- English coverage is 56,175/64,302 entries; 8,127 remain and 504 programs are complete. Added 1,882 reviewed Noische event entries while retaining 542 approvals.
- Full wording, uncertainty, runtime joins, canonical names and the user opening remain intact. All 1,629 English choices fit the existing layout. Both final images pass verification. Five complete medicine-dialogue pages, fixture restoration/free and fresh title/surname pass independent checks. Exactly 22 event scripts and title version art differ; executable/window bytes match 23. Pages 3 and 5 retain selected text while later events are queued. Both packaged patches reconstruct every byte of the verified images.
- Next 56 NG programs (5,125 new) and 76 miscellaneous programs (3,002 new) cover the remaining script inventory. Other UI/fit, ordinary names, full routes, timing, movies/audio, save/load, disc change, resource pressure and physical hardware remain open.

## 0.1.23 local checkpoint

- English coverage is 54,293/64,302 entries; 10,009 remain and 482 programs are complete. Added 3,531 reviewed Noische entries while retaining 977 approvals.
- Full wording, source uncertainty, runtime joins, glossary locks and the user opening are preserved. All 1,540 English choices fit the existing layout. Both final images pass verification. Nine category-explanation pages, three tournament-menu views with native ID 3/shared result 3, fresh title/surname and fixture cleanup pass independent checks. Exactly 35 NN scripts and title version art differ; the executable and window textures match 22. Both packaged patches reconstruct every byte of the verified images.
- Next event22 scope is separate. Other UI/fit, ordinary names, full routes, timing, movies/audio, save/load, disc change, peak resource pressure and physical hardware remain open.

## 0.1.22 local checkpoint

- English coverage is 50,762/64,302 entries; 13,540 remain and 447 programs are complete. Added 3,383 reviewed Rinder entries while retaining 831 approvals and applying one exact author-approved correction.
- Full wording, source uncertainty, runtime joins, glossary locks and the user opening are preserved. All 1,449 English SELECT labels fit the existing three-line layout. Both final images pass verification. Complete apology paging, native training-menu selection/result, fresh title/surname and fixture cleanup pass scoped checks. The executable and all window textures match 21; only 31 Rinder scripts and title version art differ. Both packaged patches reconstruct every byte of the verified images.
- Noische's 35-program review is separate. Other UI/fit, ordinary names, full routes, timing, movies/audio, save/load, disc change, peak resource pressure and physical hardware remain open.

## 0.1.21 local checkpoint

- English coverage is 47,379/64,302 entries; 16,923 remain and 416 programs are complete. Added 1,156 reviewed Coh entries while retaining 350 approvals.
- Full wording, source ambiguity, runtime joins, glossary locks and the user opening are preserved. All 1,901 original SELECT arguments are direct static literals; all 1,338 English choices fit three 20-cell lines without cuts. Both final images pass verification. Native scrolling, preserved item-frame texture, three-line wording/Terrace caption, corrected original GUI confirmation, Coh narration and fresh title/surname checks have scoped evidence. Earlier failed confirmation tests remain FAIL. Both packaged patches reconstruct every byte of the verified images.
- Rinder's 31 programs are independently reviewed and prepared separately (3,383 new entries). Noische's 35-program review is underway. Other UI/fit, ordinary names, full routes, timing, movies/audio, save/load, disc change, peak resource pressure and physical hardware remain open.

## 0.1.20 local checkpoint

Retired experimental after a proven text-cache collision with the original WITEM frame. Its patch-only archive reconstructs both images exactly; use corrected21 for current testing. Earlier observations below retain their original scope.

- English coverage is 47,379/64,302 entries; 16,923 remain and 416 programs are complete. Added 1,156 reviewed Coh entries while retaining 350 approvals.
- Full wording, source ambiguity, runtime joins, glossary locks and the user opening are preserved. Two-line talk choices replace clipping; all 81 static long labels fit the compiled layout. Native CPU checks pass; image and visual checks are pending. Packaging is pending.
- Rinder's 31-program batch is separate. Runtime/variable choices, other UI/fit, ordinary names, full routes, timing, movies/audio, save/load, disc change, peak resource pressure and physical hardware remain open.

## 0.1.19 local checkpoint

- English maps cover 46,223/64,302 entries; 18,079 remain and 394 programs are complete. Integrated 21 reviewed Helen/Mular programs with 1,094 new entries and 289 retained approvals.
- Complete wording, conditional/uncertain meanings, runtime joins, canonical names and the user opening remain intact. Both images pass verification. The six-option subject menu and all five Helen final-narration pages pass independent visual review; cold boot reaches the title/footer and surname heading. Seventy-five static long-choice candidates, peak resource pressure and other UI remain open. Both packaged patches reconstruct every byte of the verified images.
- Coh's 22 remaining programs are staged separately. Full routes, ordinary names, other UI/fit, movies/audio, save/load, disc change and physical hardware remain open.

## 0.1.18 local checkpoint

- English maps cover 45,129 of 64,302 entries; 19,173 remain and 373 programs are complete. Integrated all 18 remaining Mariann programs: 1,968 source rows, 445 retained approvals and 1,523 new entries after complete author and independent review.
- Full wording, source uncertainty, native controls, runtime-name boundaries, canonical names and the user-approved opening remain intact. The final rumor scene's author edits passed independent source rechecks. Both discs pass verification; all eight seaside-legend pages pass independent visual review, and cold boot reaches the title/footer and surname heading. Engine, window art and other script/background members match 0.1.17. Both packaged patches reconstruct every byte of the verified images.
- Helen and Mular's next 21 programs are staged separately: 1,383 source rows and 1,094 new entries expected after review. They are excluded from current coverage. Full routes, ordinary names, timing, UI/movies/audio, save/load, disc change and physical-console verification remain open.

## 0.1.17 local checkpoint

- English maps cover 43,606 of 64,302 entries, with 20,696 remaining and 355 complete programs. Integrated all 25 remaining Castele story programs: 2,368 source rows, 472 retained approvals and 1,896 new entries after author and independent review.
- Both reviewers read the complete source and English with adjacent context. No further exact fixes were required. Actor mismatches and uncertain motives remain explicit; full wording, source controls, user opening and canonical names are preserved. Both discs pass verification. All four family-duty pages pass independent visual review, and cold boot reaches the title/footer and surname heading. Engine, window art and all other script members match 0.1.16. Both packaged patches reconstruct every byte of the verified images.
- Mariann's 18 remaining programs are being translated and reviewed separately. They are excluded from the above count. Full routes, ordinary names, timing, UI/movies/audio, save/load, disc change and physical-console validation remain open.

## 0.1.16 local checkpoint

- English maps cover 41,710 of 64,302 entries, with 22,592 remaining and 330 complete programs. Integrated all 19 remaining Ferdene programs: 1,373 source rows, 278 retained approvals and 1,095 new entries after author and independent review.
- A separate complete review of the older Ferdene letter approved19 corrections across25 fields. Full wording is retained. A bounded paired-ASCII TextOut path uses original narrow glyph conversion inside the unchanged grid/atlas. Both images and99 native upload cases pass; all3 corrected pages pass independent visual review with a restored12-character name fixture. Final cold boot reaches the title/footer and surname heading. Both packaged patches reconstruct every byte of the verified images.
- Castele's next25 programs have cleared source/editorial/proof and independent review:2368source/472retained/1896new, staged separately and excluded from current coverage. Mariann's next18 programs are being translated/reviewed separately. Full routes, native names,18567 display/timing flags, voice timing, save/load, disc change, remaining UI/movies/audio and physical-console verification remain open.

## 0.1.15 local checkpoint

- English maps cover 40,615 of 64,302 script entries after integrating 31 Stainberg, Vaichel and Heiderr programs. There are 23,687 remaining and 311 complete programs.
- All 3,176 batch rows have source, editorial, substantive-change recheck and proof evidence. Explicit frozen-draft selection preserves 773 current approvals, including the user's three exact opening lines, and adds 2,403 entries.
- Both 0.1.15 images pass structural/native-code checks. Cold boot title/footer and surname heading pass; four native pages preserve the complete revised Vaichel taunt and Coh reply in both framebuffer panes. No player-name fixture was needed. Both packaged patches reconstruct the images exactly. Only the latest full images remain in output, with ten patch versions retained. Full routes, voice timing and the 17,839-entry fit/timing backlog remain open; the following Ferdene batch remains staged separately.

## 0.1.14 local checkpoint

- English maps now cover 38,212 of 64,302 extracted script entries. There are 26,090 remaining and 280 complete programs.
- Integrated 16 Nelt programs after author and independent review of all 2,479 source rows. The batch adds 1,922 entries and includes 12 approved corrections.
- Both 0.1.14 test images pass structural/native-code checks. A native bounded temporary-copy correction passes long-message CPU and live rendering regressions; the Nelt runtime-name continuation fits both framebuffer panes. Cold boot reaches the versioned title and surname heading. The three user-approved EVHID104 opening thoughts remain exact.
- The next Stainberg, Vaichel and Heiderr dialogue batch is undergoing independent source review. Native name editing, full routes, voice timing, the 16,140-entry fit/timing backlog, UI/movies/audio, save/load, disc change and physical-console verification remain open.
- The staged batch contains 3,176 source rows across 31 programs and will add 2,403 entries after retaining 773 current approvals. Distinct overlapping drafts are being reconciled against their frozen review hashes before import. Ferdene's next 19 programs contain 1,373 source rows and 1,095 additional entries; translation and peer review are separate from current built coverage.

## 0.1.13 integration in progress

- Coverage is 36,287/64,302 after integrating 31 Euross/Elts programs: 4,361 new entries, 28,015 remaining, 264 complete programs. All 5,550 batch rows received author and independent source/editorial/proof review with adjacent context.
- Applied 14 new-batch meaning/pause fixes and one matching older interrogation correction before eight mechanical Ferdene fixes. Regenerated speaker/caption maps without conflicts.
- A native voiced-overflow change reuses the existing page-wait path, with no allocation increase. Both images and thirteen native CPU boundary cases pass. Independent review passes eight story captures/12 fields and all11 letter/narration images/36 fields. Cold boot title/footer/surname checks pass; voice timing, later story fields and the14,706-entry fit backlog remain open.
- The verified packaged checkpoint remains 0.1.12 until the new images pass review. Native names/defaults, full routes, UI/movies/audio, save/load, disc handoff and physical-console behavior remain open.

## 0.1.12 checkpoint

- Translation coverage remains 31,926/64,302; 32,376 operands still need translation or classification. This revision changes letter placement only.
- All five Euross letter pages and both following narration branches pass independent native review: 29 letter fields and 7 narration fields, full wording retained. Header/signature and lower continuation insets clear the paper decorations. See [the review](reviews/v0.1.12-letters.json).
- Both discs pass structural/native-code verification. Scripts/window graphics and all 16 profile members are unchanged from 0.1.11; only the versioned title changes among background members. A cold boot reaches the English 0.1.12 title and surname screen.
- The 18x13 grid, 936-byte metadata, 288x208 atlas, 4 KiB reservation and 2 KiB EXE growth remain. The recipient is a restored preview fixture; native name editing, full routes/voice timing, 11,763 fit flags, remaining story/UI/movies/audio, save/load, disc change and physical hardware remain open.

## 0.1.11 checkpoint

- 31,926/64,302 source operands have English entries, up 3,106; 32,376 remain. All O_ Memories, NK_ confession and TK_ visit operands are covered; 233 programs have no remaining extracted source entries.
- Reviewed all 4,080 Memories rows in 85 programs with full context and independent passes; applied 14 reviewed fixes and 52 approved caption padding normalizations. See [the review record](reviews/v0.1.11.json).
- Euross letter baseline review records complete wording with poor paper/ornament clearance. The bounded spacing/origin candidate keeps all 18 columns, original voice/page calls and console allocations; native acceptance review confirms remaining ornament overlap, requiring a follow-up correction. The following narration and recipient fixture are separate checks.
- 11763 script fit/timing flags remain. Full routes, native name editing, remaining UI/movie/audio-only work, save/load, disc handoff, Mt. Kijin pronunciation and physical hardware remain open.

## 0.1.10 checkpoint

- 28,820/64,302 source operands have English entries, up 824; 35,482 still need translation or classification. All NK_ confession and TK_ visit programs are covered; 148 programs have no remaining extracted source entries.
- Reviewed 1,213 new confession rows across eleven programs, plus 45 older Euross/Helen letter rows. Applied 4 new-batch and 15 existing-letter corrections after independent review. See [the review record](reviews/v0.1.10.json).
- Both discs passed structural/native-code checks; Disc 1 cold-boots to the English title and surname screen. All sixteen profile data members retain their verified 0.1.9 layout.
- 9470 script fit/timing flags remain. The unchanged sixteen profiles retain their 0.1.8/0.1.9 native review; full dialogue routes, UI/movie/audio work, native name-editor support, save/load, disc change and physical-console tests remain open.

## 0.1.9 checkpoint

- 27,996 of 64,302 extracted source operands have English entries, up by 3,164. There are 137 programs with no remaining extracted source entries; 36,306 operands still need translation or classification. Repeated labels are included.
- Completed all 4,464 source rows in the remaining 36 `TK_` visit/outing programs. Translation and independent source review followed the shared accuracy, editorial, source-recheck and proof workflow. All thirteen reviewed corrections are applied; glossary generators report no conflicts. See the [review record](reviews/v0.1.9.json).
- Live 0.1.8 review inspected all sixteen profile cards in both native framebuffer panes. Fifteen passed; Heiderr's sleeve obscured two label starts. Version 0.1.9 shifts only those labels sixteen pixels right without changing text, font size, texture geometry or other cards. Independent review of all five senior cards in both native panes passes after the correction. Both built profile sets differ from 0.1.8 only in Heiderr; the other fifteen cards retain their passing native evidence.
- The script fit/timing report contains 8,798 entries. Continue common events and character story branches after the now-covered visit scripts. The six BEGIN defaults remain pending native editor support; the diagnostic reproduces odd-byte ASCII truncation and documents the original two-byte unit limit.
- DEBUG's 177 readable UI entries are translated and independently reviewed in local `work/source/ui-staged/`, with fifteen machine/test or save-metadata operands preserved and classified. Menu fit and six save-metadata consumers still need validation before integration.

## 0.1.8 checkpoint

- 24,832 of 64,302 extracted operands have English entries, up by 878. There are 101 programs with no remaining source operands; 39,470 still need translation or classification. Counts include recurring labels.
- Completed all 1,173 rows in ten Noische, Stainberg, Vaichel, and Heiderr visit programs. Source accuracy, editorial review, substantive source rechecks, proofreading, and independent comparison are recorded in the [review record](reviews/v0.1.8.json). All seven reviewed corrections are applied, and glossary generators report no conflicts.
- Native CODE alignment, script control bytes, original texture bounds, existing console memory reservations, and XA/STR extents remain unchanged by this text batch. The build flags 6,633 operands for actual scene fit or timing review.
- Continue the remaining 36 `TK_` visit and outing programs: 4,464 source rows, of which 3,164 still need English. Translation is being staged separately under local `work/source/v019-staged/` while this build is verified. Common events and other character routes remain after these.
- Native character-creation defaults/grid, save/load, the complete profile-card sequence, voice-only introductions, movie text/audio, disc switching, and physical PlayStation tests remain part of the full-game goal. The six default-name strings were located in `BEGIN`, outside the already translated `INITVAR` tables; input behavior must be checked before changing them.

## 0.1.7 checkpoint

- 23,954 of 64,302 extracted operands have English entries, up by 418. Ninety-one programs have no remaining source operands; 40,348 still need translation or classification. Counts include repeated labels.
- Completed all 540 rows of `TK_HLN01` and `TK_MAR01`, including independent source comparison, editorial review, substantive source rechecks, and proofreading. The [review record](reviews/v0.1.7.json) records eleven final corrections and remaining voice or timing uncertainties.
- All sixteen `LDBG` profile-card backgrounds now have reviewed English. All 42 interests and skills, names, birthdays, dreams, and traits fit the rendered previews without omitted wording. This UI coverage is separate from the 64,302 script operands. The sixteen adjacent voice-only introductions are still untranscribed and are not counted as complete.
- The profile edits preserve the original native texture sizes, positions, and flags. Scenery comes from exact background matches; only the original blue text panels change. No extra console RAM or VRAM is reserved for this work.
- Both final discs passed the expanded verifier. Disc 1 cold-boots to the English 0.1.7 title and surname-entry screen, with inspected native captures under `work/ui/captures/v017-boot/`. Live profile-sequence checks remain pending: the initial observer captured introductions before the text-card backgrounds; the corrected post-fade-in observer still needs a live pass.
- Continue Noische's visit variants and other school and route events, and finish native character creation and save UI. The fit/timing report has 6,085 entries. Full scene rendering, voice-only introductions, movie text/audio, save/load, disc switching, and physical PlayStation verification remain required for the complete-game goal.
- The next 1,173 source rows are translated and independently reviewed under local `work/source/v018-staged/`: Noische's variants plus Stainberg, Vaichel, and Heiderr first visits. All seven reviewed fixes are applied in staging; final integration is pending. None of this batch is included in 0.1.7.

## 0.1.6 checkpoint

- 23,536 of 64,302 extracted operands have English entries, up by 631. Eighty-nine programs have no remaining source operands; 40,766 still need translation or classification. These counts include repeated labels.
- Completed all 814 rows in `TK_YOU01`, `TK_MUR01`, and `TK_FOR01` through accuracy, editorial, source-recheck, and proofreading passes, followed by independent review. The [review record](reviews/v0.1.6.json) lists the nine final corrections and remaining voice/timing calls.
- Live debugging exposed an unaligned VM stack after relocation. All 733 original CODE payloads are word aligned; string pools now preserve that invariant. A native MIPS test reproduces the old unaligned write and verifies the corrected initialization and push/pop operations. This closes a gap in the earlier pointer-only tests.
- Both final disc images pass the expanded verifier. A repeatable native-callback test cold-boots Disc 1 to the English title and surname-entry screen, with inspected full-VRAM captures. Default names, complete character creation, route text, save/load, and disc switching still need further work or verification.
- The attract demo uses sixteen baked profile cards, `LDBG01._TI` through `LDBG16._TI` in `PICBG.ARC`. Live capture confirmed Japanese profile text; their inventory is under `work/ui/profile-cards-layout.json`. Their voice-only introductions also need comparison with the readable cards because they are outside the 64,302 Japanese-bearing operand baseline.
- Continue the remaining visit scripts, including `TK_HLN01`, `TK_MAR01`, and Noische's variants, then the other school and route events. The new fit/timing total is 5,841. Full scene rendering, UI/movie localization, save/load, disc switching, and physical PlayStation verification remain required for the complete-game goal.

## 0.1.5 checkpoint

- 22,905 of 64,302 extracted operands have English entries, up by 922. Eighty-six programs have no remaining extracted source entries; 41,397 operands still need translation or classification. Repeated speaker labels and captions are included in these counts.
- Completed `SYUGAKU` (196 school-trip rows), `RYOKUKA` (311 greening rows), `TAIIKU` (5 sports-day rows), `EVYOU101` (168 window-incident rows), `EVYOU102` (270 bullying-incident rows), and `ESTN103A/B` (173 festival rows). Their 1,123 rows retain the original choices, runtime-name joins, deliberate pauses, and script controls.
- Independently reviewed the earlier illness, evening, exam-result, and Morutes visit text. Applied 24 specific corrections; the [review record](reviews/v0.1.5.json) lists the examined scope, edited IDs, reasons, and unresolved interpretations.
- The native message callback inserts a newline after each ordinary body argument. The new probe executes that callback under Unicorn to check separate name lines, inline name joins, voice tags, and form feeds. These checks do not establish rendered scene fit or voice timing.
- The build flags 5,481 operands for display-fit or timing review. Other character routes, seasonal events, remaining UI art and names, movie text, save/load behavior, and disc switching remain open. The complete-game goal is still active.

## 0.1.4 checkpoint

- 21,983 of 64,302 extracted script operands now have English text, up by 2,995. The count includes repeated lines and labels. Seventy-nine scripts have no remaining source operands.
- The term and magic exam scorecards, all eight `SK_RES` outcomes, the club-day announcements, and the final school-day prompts are translated. The evening scenes (`YUUGURE`) and illness scenes (`BYOUKI`) are complete, along with Morutes's second visit script (`TK_MOR02`).
- All graduation encounters dispatched by `X_DAY2` through `X_DAY4`, the related letters, and the wedding dialogue in `KEKKON` have reviewed English. The previously translated `NAC_KOKU` and `AFTER` complete the other graduation and epilogue text.
- The status screen has nine English labels. Its label cells and the scorecard columns are recorded under `work/ui/`. Static checks covered all 152 translated `textout` operands in the scorecards and graduation scenes, and the longest player-name substitutions should be checked in game.
- Remaining work includes other character visits, common school and seasonal events, native save and status UI, and untranslated movie text. Continue from [coverage.json](coverage.json) and the [translation review](translation_review.md).

## 0.1.3 checkpoint

- 18,988 of 64,302 extracted script operands have English entries, up by 2,826. Fifty script programs have no remaining extracted source entries. The total includes recurring speaker labels, captions, and punctuation.
- All source entries in the visit scripts for Coh, Castele, Elts, Ferdene, Morutes, Nelt, and Rinder now have reviewed English. See [coverage.json](coverage.json) for current counts and [translation review](translation_review.md) for the placement and wording decisions.
- All eleven club introduction scripts have reviewed English. So do the opening recap, Coh and Morutes first meetings, Castele shopping visit, item and Virtual Disc descriptions, and Magic Festival dialogue.
- The loading prompt is in `DRANOI._TI` in `PICBG.ARC`. Its label is localized within the original texture dimensions. `COMRUN`, `COMRUN1`, and `COMRUN4` now use English weekday and activity text while retaining the original weekday indexing and script variables.
- Continue with common school events and the remaining character scripts, including visits for `TK_MOR02` and other `TK_*` members. Where variants share text, compare adjacent clauses, speaker, dialogue controls, and native join modes before reusing wording.
- The daily scheduler calls `S_CLUB` for club choice, `S_KEKKA1` and `S_KEKKA2` for result menus, and `BYOUKI` and `YUUGURE` for illness and evening scenes. These work alongside the translated calendar notices and club introductions. The `X_DAY2` through `X_DAY4` scripts dispatch the remaining graduation encounters before `KEKKON` and the already translated `AFTER` epilogues.

## 0.1.2 checkpoint

- 16,162 operands have English entries. The added coverage includes 12,671 voiced speaker-label occurrences matched to the cast glossary and 927 repeated scene captions. These counts measure string occurrences and include reused labels.
- The reviewed text covers the first 320 rows in Coh's visit script, rows 1–160 in each of Castele's, Elts's, Ferdene's, Morutes's and Nelt's visit scripts, and the full Ferdene and Stainberg introductory meetings.
- The scene window draws ASCII with the native 8-pixel glyph path and keeps double-byte glyph widths. The dialogue queue accepts ASCII in place names inserted by the VM and consumes exactly one byte per ASCII glyph. The existing dialogue storage and three-line paging govern the longer English text.
- The next unread position is row 321 in `TK_CHO01` and row 161 in `TK_CAS01`, `TK_ELT01`, `TK_FER01`, `TK_MOR01` and `TK_NEL01`. Check row 160 and the already translated surrounding branches when resuming each script. Specific split lines and runtime substitutions are listed in the [translation review](translation_review.md).

## 0.1.1 checkpoint

- English text covers the full ending script, the Memories script, Nelt's graduation conversation, the school-transfer menu, and school-calendar notices in addition to the earlier questionnaire and shared tables.
- The name-entry headings and tabs, birthday screen, and confirmation screen have English textures. The existing input grid and original default-name values still use the Japanese character data.
- The ending scroll uses the native two-byte font encoding and proportional advances. The build wraps direct English text operands at word boundaries under the original 16- and 18-cell limits. Runtime concatenations retain their separator spaces and are checked separately during playtesting.
- The Japanese weekday lookup string in `COMRUN` feeds `strmid` as seven two-byte entries. It needs a compatible runtime table and suffix patch before it can be localized. The stored club and activity fragments also need call-site verification.
- The movie audit sampled 168 frames across 11 videos. It confirmed Japanese credits in `XEND.STR` and graffiti in `OPC.STR`. See the [movie inventory](movie-inventory.json) for timestamps.

## Remaining work

1. Translate common daily activity and school-event scripts, then complete character and branch scripts in context. Pass each through accuracy review, editorial review, and proofreading.
2. Inventory and localize the remaining menu textures, status screens, dates, save labels, and name-field behavior. Audit the STR movies for text and spoken material absent from the script.
3. Render reviewed routes from both discs. Check placeholders, voice timing, long lines, scrolling endings, memory-card behavior, and the Disc 1 to Disc 2 handoff. Check the hardware notes when changing VRAM layouts or the executable.

After editing character dialogue or captions, dry-run `python tools/voice_labels.py` and `python tools/scene_labels.py`. Resolve reported conflicts, then rerun both with `--write` so their maps reflect the individually reviewed entries. Use `python tools/coverage.py` before each build to validate English IDs. The translation maps contain English only. Keep the original corpus under the ignored working files and write a changelog entry for each test image version.
