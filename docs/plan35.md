# Planning and action labels, local build 0.1.35

The four reported labels are **Look**, **Schedule**, **Martial Magic** and **Is this correct?** The same texture sheets contain another eleven labels, so all fifteen entries are included in this scoped update.

| Resource | English labels, in original order |
| --- | --- |
| `ISELACTF._TI` | Actions; Look; Talk; Schedule |
| `IPLNF._TI` | Martial Arts; (Club Activities); Humanities; Sciences; Arts; Healing Magic; Martial Magic; Creation Magic; Rest; Explore |
| Native confirmation string | Is this correct? |

The primary agent reviewed all fifteen entries for source accuracy, then natural menu wording, then spelling/punctuation. Martial Arts, Arts and Martial Magic remain distinct. Club Activities retains the original parentheses. The fourteen earlier menu drafts retain their wording; the newly translated confirmation refers to the selected weekly plan. There is no independent second review. Complete wording is judged before fitting and no label is shortened for display.

Tooltip graphics use the already-pinned Fusion Pixel proportional Latin font at native10px or8px. Club Activities uses two lines. Every glyph fits inside its original72x24 cell; the original palette, TIM header, gold frame pixels and resource order are preserved. Only the interior grey backing and label ink change. The two texture sheets retain their original dimensions and memory allocations.

The confirmation is an executable UI literal, rather than an untranslated script operand. Its complete English value and terminating NUL occupy the same17-byte slot as the original. Its pointer is unchanged. One call switches from the original wide string renderer to the original narrow string renderer, retaining the original128x16 texture. CPU execution verifies all sixteen glyph bitmaps and upload rectangles, callee registers and stack. This adds no code payload, RAM reservation or GPU allocation. The existing FWF4 font layer and its hardware qualifications are unchanged.

Only two `PICWI.ARC` members, the title version footer in `PICBG.ARC`, and the two small executable edits change. Both discs retain all script, character-caption, movie and audio files byte for byte from0.1.34. Archive order and native movie extents are preserved. The title footer keeps `github.com/retro-trans` and now shows0.1.35.

Native testing uses the original DEBUG/DEB2 selector to enter MAIN, then selects MAIN's existing loop target0xA4D before its first operands execute. The code size, original branch bytes, ASCII resource marker and empty downward-growing stack are guarded. A source-bound `did=1` fixture chooses the weekly text/icon branch; the original value is restored before exit. Controller navigation and original planning/confirmation code follow. A separate daily-menu preview shows Actions/Look/Talk. Debug initialization affects ephemeral state. These checks do not establish an ordinary playthrough, save/reload, complete routes or physical-console compatibility. The emulator is the hidden, project-owned muted copy; its exact settings are restored after testing. See `docs/reviews/v0.1.35.json` for the final candidate hashes, captures and precise passing scope. Prior subtitle recognition/audition qualifications remain unchanged. No release is published and the broader translation goal remains paused.

To reproduce, reconstruct both delivered0.1.34 images from their retained patches. Preview each command before repeating with `--write`:

```powershell
python tools/plan_labels35.py
python tools/test_plan35.py
python tools/build_plan35.py --baseline-dir <reconstructed34> --output <new-folder>
```

The fifteen English values and their review notes are in `work/translation/en/ui/plan-labels35.en.json`. Existing static texture source and review inventories remain available for provenance; their older pending status is not an approval of this new build.

The final native session preserves its exact used helper and SHA. The reusable helper reads the unchanged script archive from the delivered35 image, or accepts `--script-image <reconstructed35>`; this keeps it usable after the34 baseline images are archived.
