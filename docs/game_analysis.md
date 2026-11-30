# Eberouge PlayStation text analysis

The two source discs boot `SLPS_008.44` and `SLPS_008.45`. The executables and nine ARCH archives are byte-identical. Disc-specific content lives in `VOICE/VOICE{1,2}.TBL`, its XA container, and 11 STR movies. See [disc inventory](discs.json).

| Surface | Confirmed findings | Current coverage |
| --- | --- | --- |
| `SCRIPT.ARC` | 733 programs, 636 with Japanese text or Japanese punctuation. There are 64,302 structurally identified CP932 string occurrences and 30,053 exact distinct values. Identical values include repeated names, dialogue and fragments. | 31,926 English operands across 606 programs in `0.1.12`; 32,376 remain. |
| Executable and `ETC.ARC` | Both executables use the same native text engine. `EBEPS.INI` includes the CP932 memory-card description. `KNJIDX.TBL` is a kanji input index. | Runtime English fonts and menus need further review. |
| `PICBG.ARC` and `PICWI.ARC` | TIM images contain baked labels. Confirmed examples include title buttons, input and birthday headings, confirmation prompts, calendar and status art. | English art covers the title menu, character-creation headings, and active name-entry tabs. Texture dimensions and editable regions are under `work/ui`. |
| `PICAN.ARC`, `PICCH.ARC`, `PICIT.ARC` | Additional TIM collections for animation, characters and items. | Archive inventory exists. Complete visual review is pending. |
| Movies and voices | STR movies and interleaved XA voice are separate from the script. | Sampled all 11 STR movies. Confirmed Japanese credits and graffiti. The [movie inventory](movie-inventory.json) records the scope of the visual audit. |

## Text and reinsertion

An ARCH directory starts with `ARCH`, a 16-bit alignment (`2048`) and a 16-bit count. Each 28-byte record contains a 16-byte name, size, a metadata word, and byte offset. YKLZ streams have a four-byte kind, uncompressed size, and an encoding field. `LZ00` uses a 4 KiB dictionary with initial cursor `0xFEE`. A zero field stores the payload directly, as seen in 15 background members, 33 character members, and one music member. The decoder recovered all 733 SCRP members.

Scripts begin with `SCRP` and a size. `CODE` has six bytes of VM metadata before bytecode. `NVAR` counts its header in its size field. `SVAR` and `FUNC` use payload lengths. `TERM` closes the script. The string operand pattern is `10 <u16 size-including-NUL> <bytes> 00 22 <mode> <u32 pointer-offset>`. The reference is relative to the bytecode base. The `10` handler advances through its inline payload. The `22` handler computes `code_base + offset` and stores it in the designated VM register. Verified through the interpreter's native handler at `0x8004C464`.

The builder appends English strings to the CODE allocation, updates the reference operands, and keeps the original instruction byte lengths and control flow. The superseded slots are cleared, so the coverage scan counts the remaining source literals directly. Separate control operands and native call metadata keep their original positions. The new text is ASCII on native narrow UI renderers and drawn through the original two-byte glyph pipeline on the dialogue functions recognized by the build.

Stable IDs use the original decompressed member name and operand offset. `work/translation/en/*.working.json` is the local source corpus. English-only edits are `*.en.json` maps from stable ID to text. `tools/strip_jp.py` exports edits from a working file. `work/glossary/english.json` records spellings, roles, character voice and source references. Worland comes from the original title art. Names with unconfirmed Latin spellings are marked provisional.

## `0.1.0` coverage and fit

The build includes all 173 rows in the `CMAKE` questionnaire, 64 system and memory-card rows, and 210 shared table entries. The questionnaire was read in three consecutive slices and checked in context, with accuracy, editorial, and proof passes. The build fit report flags 75 rows, including questionnaire lines longer than a provisional 256 px and dialogue lines that cross the original 16-glyph row boundary. The native renderer retains its three-line paging and 16-cell VRAM storage. The font patch changes screen-space advance in the dialogue path. Menus that use the original narrow rendering have their own layout.

The images are development builds. Both passed ISO/sector checks, compressed archive readback, pre/post script extraction, and instruction-level tests. Disc 1 booted in DuckStation, displayed the translated title menu, and reached the original name entry screen. The font payload was present at its expected RAM address in the title save state. Full route playthroughs, save compatibility, disc switching, and use on a physical PlayStation require playtesting. The expanded executable and archives are stored in appended Form 1 sectors and ISO directory extents point to them. The original XA and STR extents are preserved. The font payload reserves 4 KiB from the ordinary executable heap within the console's 2 MiB RAM.

## `0.1.1` coverage and fit

The complete `AFTER` and `OMOIDE` text inventories now have English entries. See the [script counts](coverage.json) and [translation review](translation_review.md). The ending scroll consumes two-byte glyph codes and keeps its native 18-cell rows. Its queue now saves a pixel advance for each glyph, so the original Japanese fallback still occupies 17 pixels and English advances proportionally. The dialogue path keeps its native 16-cell rows and 16-pixel fallback. Direct English text can wrap at a word boundary within the native cell limits. The build reports 832 operands for display-fit and timing review, including wrapped ending lines, narrow-renderer UI and joins that depend on live substitutions.

Both built images passed the archive and script-pointer checks. The MIPS harness exercised the boot loader, dialogue and ending font hooks, and relative VM string pointers. Each VCDIFF patch reconstructed the corresponding built BIN byte for byte. The final Disc 1 image booted in DuckStation, displayed the English 0.1.1 title menu, and opened the English surname screen. The boot smoke test also identified an untranslated illustrated loading card. The live ending sequence, complete character creation, disc handoff, and physical PlayStation testing remain open.

## `0.1.2` caption, dialogue and art findings

- The shared `scene` variable drives the room and location caption, independently of the `sceneopen` callback. The 112-by-16-pixel strip now uses the game's 8-pixel ASCII and 16-pixel double-byte paths. English captions fit within 14 bytes plus their terminator and preserve the fixed 16-byte runtime cache.
- Voiced `message` calls have a speaker argument followed by a `%v:` or `%V:` control operand. Verified glossary matches substitute the speaker text only. Executable tests cover scene glyph placement, proportional dialogue and ending advances, and a mixed-encoding ASCII glyph at the end of the input ring.
- The original dialogue row and page limits still apply. The build fit report lists 1,297 operands for in-game fit and timing checks.
- Both discs passed script relocation and sector checks. Each VCDIFF file reconstructed its final raw image byte for byte, and verification confirmed that translated scripts preserve the original control bytes outside the relocated strings and their pointers.
- DuckStation reached the English 0.1.2 title menu on Disc 1. New dialogue branches, disc switching, and physical PlayStation testing still need playthroughs.
- The loading card is `DRANOI._TI` in `PICBG.ARC`, a 320-by-224 direct-color TIM. The Japanese lettering lies across the lower illustration. The texture still needs its English label.

## `0.1.3` loading card and calendar

- The localized loading card uses the same TIM dimensions, color depth, VRAM location, and per-pixel transparency flags. All changed pixels lie inside the 292-by-46-pixel caption region documented in `work/ui/loading-card-layout.json`.
- A cold boot of the final Disc 1 image displayed the English loading card and the 0.1.3 title screen in DuckStation.
- The weekday lookup has seven two-byte ASCII entries. The original `strmid` copies two bytes into the weekday prefix, then the VM concatenates the localized display suffix and activity label. The ordinary weekday and activity combinations fit one 16-glyph line. Holiday names and the observed-date suffix can span multiple lines.
- The MIPS harness exercised the game's `strmid` routine with all seven English weekday offsets and verified the returned bytes and string terminators.
- The display-fit report lists 3,023 entries for in-game width, pagination, or timing checks.
- Both images passed the script relocation, control-byte, sector, and MIPS checks. Applying each VCDIFF reconstructed its final disc image byte for byte.

## `0.1.4` status and exam screens

- `BGSTAT._TI` is a 320-by-224 direct-color TIM. The English labels occupy the nine original 56-by-14-pixel cells. The bar artwork, TIM metadata, and alpha flags match the source. The save-slot backdrop still has Japanese year markers.
- Both exam scorecards print over the `BORD1._TI` chalkboard. Each subject prefix leaves at least three renderer cells for the native numeric conversion. The proportional widths place three-digit values between 106 and 113 pixels from the left of the printed line.
- An isolated MIPS run of `han2zen` converted 0, 59, and 100 into the expected glyphs. All nine score labels and those converted values fit their 18-cell lines.
- The display-fit report flags 4,857 entries for in-game width, pagination, or timing checks.
- Both disc images passed script relocation, control-byte, sector, and MIPS checks. Both contain the verified English status TIM and each VCDIFF reconstructed its final image byte for byte. Disc 1 reached the English 0.1.4 title screen in a cold DuckStation boot.

## `0.1.5` event text and native argument boundaries

- Both images passed script relocation, original control-byte preservation, sector parity, and native MIPS checks. Each image replaces 22,905 operands and retains 41,397 extracted source operands. The seven new event programs contribute 922 newly covered operands; their other 201 rows were already covered as recurring labels.
- The native `message` callback appends a newline after each ordinary body argument. Tests cover unvoiced and voiced arguments, inline player-name strings, separate name lines, and form feeds. This preserves the distinction between a VM string concatenation and adjacent dialogue arguments.
- The built title TIM was visually inspected at 320 by 224 pixels and contains `github.com/retro-trans` and `0.1.5` at the bottom right. This is an extracted asset preview, not an in-game screenshot.
- The portable emulator accepted live GDB register and RAM reads. After boot, its reserved font payload matched the built hook byte for byte. The Windows UI helper failed to activate the emulator window, and the proposed input breakpoint timed out; no visual title or new-game pass is claimed for this build.
- The report contains 5,481 fit or timing flags, including 624 added by the seven new programs. Full event rendering, maximum-length names, save/load, disc switching, and physical PlayStation testing remain open.
- This version adds relocated text and updates the title version; it does not expand the existing font reservation, VRAM cells, or native dialogue queue. Larger script allocations still need testing within the console's 2 MiB RAM. No console memory limit was raised to fit the translation.

## `0.1.6` native stack alignment and live capture

- Every one of the 733 original CODE payloads, excluding its six metadata bytes, is four-byte aligned. The VM initializes its word stack as `CODE size + stack size` at `0x8004BAB4`鈥揱0x8004BAD8`, without rounding. The old relocated START payload was 2,301 bytes and reproduced an unaligned native word write. Padding it to 2,304 bytes lets the actual immediate-push, register-pop, and register-push handlers complete. Other relocated pools now retain the same invariant.
- The live 0.1.5 failure address was the CODE base plus its unaligned stack offset. In the corrected image, repeated input polls complete, Start skips the attract sequence, and a native title/name-input callback test reaches surname entry. The expanded verifier checks the alignment of every translated script and executes native stack operations using the final image's START size on both discs.
- Native StoreImage (`0x80033F58`) and DrawSync (`0x80033C30`) can capture VRAM through GDB. The helper uses only the already reserved, otherwise unused three KiB after the font code. It proves the space empty/stable, saves it and CPU registers, copies pixels in bounded strips, and verifies restoration. No disc code, VRAM boundary, or console RAM limit is expanded for capture.
- Both final images pass script relocation, original-control preservation, sector parity, MIPS renderer/message checks, and native stack checks. The inspected cold-boot run is under `work/ui/captures/v016-reproducible-boot-2/`. Actual event fit and voice timing, full character creation, save/load, disc switching, and physical hardware remain open.
- `L_DEMO2` uses sixteen 320-by-224 16-bit profile backgrounds (`LDBG01`鈥揱LDBG16`) plus voiced `message` calls whose readable body arguments are empty. These profile cards and audio-only introductions need localization beyond the extracted Japanese-bearing script count.

## `0.1.7` illustrated profiles

- All sixteen profile backgrounds have exact unlettered scenery matches in `PICBG.ARC`, confirmed by every native pixel outside each original text panel. `tools/profiles.py` recreates the translucent blue effect from those backgrounds, then renders the complete reviewed English fields. Body text uses 13 pixels; the most crowded cards retain seven pixels below their final glyphs.
- Panel coordinates vary: most are `(8, 8, 168, 216)` or `(152, 8, 312, 216)`; Euross starts at x=14 and Heiderr at x=168. All edits remain inside these original bounds. The verifier checks native TIM headers, dimensions, STP flags, every outside pixel, and all unrelated background members on both discs.
- Profile English targets live under `work/translation/en/ui/`, outside the script-ID maps. The sixteen cards comprise 80 visible fields, or 106 semantic entries when the 42 activity items are counted separately. No extra RAM, VRAM, executable hook, portrait, voice tag, or attract-script change is introduced for the cards.
- Helen's and Mariann's first visit scripts add 418 new covered operands. The full build flags 6,085 script entries for actual display or timing review. The profiles' adjacent voice-only introductions, native name-entry defaults/grid, save/load, disc handoff, movies, and physical hardware remain open.
- Both final images pass the expanded verifier. Their lengths are 320,134 and 314,137 raw sectors. The larger background archive is relocated through the ISO directory; original XA and STR extents remain unchanged. Disc 1 reaches the English 0.1.7 title and surname screen in a native-callback cold-boot test. Actual profile-sequence display remains pending. Initial captures at message callbacks show the introductions before their cards; the correct capture point is the timer reset after each LDBG background loads and fades in.

## `0.1.8` and `0.1.9` native profile review

- The complete0.1.8 controlled native preview captured all16 cards. Independent review found15 clear cards and one sleeve obstruction in Heiderr: the start of soldier and Trait. In0.1.9 only those two labels move16 pixels right. Independent review of all five senior cards in both native framebuffer panes passes. All other15 raw profile textures and every background other than the versioned title are byte-identical between these built versions on both discs.
- Both0.1.9 images pass relocation, control preservation, sector checks, bounded texture validation, MIPS font/message checks and native VM stack operations. Disc1 cold-boots to the English title and surname screen; original native name defaults/grid are retained.
- Coverage is27,996/64,302, with137 complete programs and no uncovered TK_ operands. The8,798 script fit/timing flags still require actual route checks. Profile audio-only introductions, mixed-encoding name editing, movie text/audio, full creation/save/load/disc handoff and physical-console tests remain open. The native name probe proves odd-byte ASCII truncation and writes past an instrumented logical13-byte field; it does not establish the physical allocation boundary.

## `0.1.10` confessions and letter review

- Eleven confession programs contribute 824 newly covered operands among 1,213 reviewed source rows. All NK_ and TK_ source operands now have English entries; total coverage is 28,820/64,302, with 148 complete programs. Independently reviewed 45 older Euross/Helen letter rows and applied 15 corrections for source detail, timing, imagery, pauses, actions and punctuation, alongside four new-batch quoted-direction corrections.
- Both final disc images pass relocation/control preservation, texture bounds/STP/outside-pixel checks, sector integrity and native MIPS font/message/VM-stack checks. Disc 1 cold-boots to the English title and surname entry. Comparing every compressed background member with 0.1.9 shows only T_DES (the versioned title) changed; all 16 profile textures retain their actual native clearance proof.
- The 9,470 script fit/timing flags include the revised letter layout: nine revised textout operands exceed the 18-glyph model and three narration changes need timing checks. This is a local development build, with complete meaning targets preserved and actual confession/letter page rendering still pending. No save/load, full character creation, disc handoff or physical-console pass is claimed.
- The bounded retention utility validates the latest bundle and images before removing only obsolete patch artifacts. An isolated fixture checked expected deletion and failure on duplicate versions or changed latest data. The original raw images cannot be deletion targets.

## `0.1.11` development snapshot

- Added3,106 covered operands among4,080 reviewed Memories rows in85 programs; total31,926/64,302, with233 complete programs. Applied14 reviewed fixes and52 approved caption alignment restorations.
- The original letter renderer has18x13 glyph slots,936 metadata bytes and a288x208 atlas. Two guarded VM jumps skip three empty layout calls; the native page-origin cache selects x13 only for the unique NK_YOU letter4 marker, otherwise x7. Font payload1280 remains inside the existing4096-byte reserve, with EXE growth2048 unchanged. All aligned native origin/prologue/delay-slot and original VM jump cases pass, along with both full-disc verifiers.
- Native acceptance images show all16 letter targets and2 narration targets in both buffers. Paper-edge overrun improves, but ornament overlap remains. This is a development snapshot; actual clean letter layout is not claimed. The following revision will use paper exclusion zones while retaining all18 cells, wording, original voice/page calls and console allocations.

## `0.1.12` letter paper zones

- A cached native letter mode selects x=85 beside upper/lower decorations and x=60 on rows 3–9; ordinary TextOut remains x=7. All 13 native row cases pass CPU regression. FWV3 moves the sole mutable cache to 0x801E9FB4 within the same 1,280-byte payload; capture scratch remains 0x801E9FBC through 0x801EAABB. No console allocation is enlarged.
- Independent native review passes all five letter pages and both narration branches, 36 stable fields in both framebuffer panes. Complete wording and original page/voice calls remain. Recipient Qualenac is a restored synchronous preview fixture; it does not validate native name editing.
- Both disc verifiers pass. Cross-version comparison preserves SCRIPT.ARC/PICWI.ARC and all 16 profile members; only the title background differs. Cold boot confirms the 0.1.12 footer and surname entry. Full routes, native name editor/save/load/disc change and physical hardware remain open.
