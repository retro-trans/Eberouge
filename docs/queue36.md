# Repeated lesson heading repair, local build 0.1.36

`Mo: Mart. Magic` is Monday's selected activity heading. The reported repeated confirmations and old planning text are caused by the English renderer's mixed ASCII queue handling. They are not an insufficient-magic warning. This update changes no lesson requirements, stats, event scripts or animation logic.

The mixed ASCII hook temporarily set the parser's S1 register to zero to avoid consuming a second byte for a single-byte letter. The original parser also uses S1 to decrement the queue throughout that processing tick. Subsequent bytes therefore failed to drain the queue correctly. The renderer read beyond the current heading into previous planning text and eventually wrapped its16-bit pending-byte count. Native0.1.35 reproduction records30 repeated page waits after one15-byte Monday heading; the pending count exceeds the original1024-byte ring capacity. A CPU reproduction with the stale planning text reaches the identical pending count64,543 and reader index2.

Three instructions at the existing ASCII hook tail now preserve S1 and go directly to the original glyph-upload call after preparing its coordinates. Only the double-byte reader/count update is skipped. There is no extra code, EXE growth, RAM reservation, stack allocation or GPU allocation. The font payload retains the same12KiB reservation and all prior hardware qualifications.

Regression checks execute the original parser with all95 printable ASCII glyphs, mixed ASCII/CP932 text, instant/timed output, and ring starts0/1008/1023. All54 normal cases end with pending0 and identical reader/writer positions. Three intentionally long messages retain the original page wait after48 glyphs with12 bytes remaining. Real dialogue page breaks are preserved.

Native testing repeats the original guarded DEBUG/MAIN weekly fixture from35, selects Martial Magic through controller input, then injects no further confirmations after the first lesson heading. A capture-free interval records the heading drain and subsequent source progression; screenshots are taken after that interval because capture pauses can skip intermediate callbacks in the debug sequence. The earlier36 trace visually reached Sunday's message but missed intermediate callbacks while capturing and was stopped; its evidence is retained, not counted as the final trace. See `docs/reviews/v0.1.36.json` for the exact final scope and image hashes.

Both discs retain all script, window, character, movie and audio files byte for byte from35. Only the executable hook tail and title version footer change. The footer retains `github.com/retro-trans` and shows0.1.36. The broader translation goal remains paused; no release is published. Ordinary routes, save/reload and physical hardware remain unverified.

Boot the new CUE to load the corrected executable. An emulator save state from an earlier build contains the earlier code and potentially the already-corrupted queue; loading it can restore the defect.

To reproduce, reconstruct the delivered35 images and inspect dry-run output before repeating with `--write`:

```powershell
python tools/test_dialogue_queue36.py
python tools/build_queue36.py --baseline-dir <reconstructed35> --output <new-folder>
```
