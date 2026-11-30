# Fusion Pixel integration (local build 0.1.34)

The font source is [TakWolf/fusion-pixel-font](https://github.com/TakWolf/fusion-pixel-font), pinned to the [2026.11.10 release](https://github.com/TakWolf/fusion-pixel-font/releases/tag/2026.11.10). The unmodified proportional Latin TTFs at 8, 10 and 12 pixels, upstream provenance, OFL 1.1 license and upstream license notices are under `tools/fonts/fusion-pixel/` and included in the patch bundle. See `upstream.json` for source URLs and SHA-256 hashes. This is a local test build, with no GitHub release.

The questionnaire uses a separate fixed-width native routine, so the earlier dialogue VWF did not cover it. Four calls now use a bounded proportional bitmap compositor. All 176 existing English questionnaire and shared heading fields fit without truncation or wording changes; the longest is 212 pixels in the original 256-pixel strip. The original script archive is byte exact against 0.1.33.

Runtime English glyphs use native 12-pixel Fusion Pixel bitmaps and proportional advances for dialogue/ending text. Narrow rendering and questionnaire composition use the native 10-pixel font. The lookup covers printable ASCII and the original backslash/tilde aliases; unknown Japanese glyphs fall through to the original BIOS routine. Keyboard cells and name capacity retain their original geometry. Localized background labels, character profiles, name tabs, the title footer, sixteen introduction caption sprites and all eleven existing subtitled movies also use Fusion Pixel. Original decorative lettering, illustrated number buttons, logos and copyright artwork are retained.

The remaining birthday Kanji belonged to twelve zodiac card overlays, which covered an already-localized background. Their date strips now contain a slash and no final suffix. Original two-character numeric slots are cleared and rendered with centered narrow glyphs, retaining their 32 by 16 pixel allocation. The intended display is `12 / 8`. Month/day values, calendar selection and controller handling are unchanged.

The native font payload reserves 12 KiB instead of the previous 4 KiB, consuming an additional 8 KiB of the original heap. It remains in original 2 MiB PlayStation RAM. The questionnaire compositor uses a bounded 2,128-byte CPU stack frame and waits for DrawSync before releasing its bitmap; the original VRAM strips and palette remain unchanged. The date renderer also waits for its queued clear before drawing. Natural opening playback reaches header2596 and then the title; both observed80,000-byte decoder buffers (`0x80111D54` and `0x801255DC`) remain in physical RAM and disjoint from the font reservation at `0x801E9ABC`. The font payload guards pass before early/final movie captures and after returning to the title. Physical hardware, complete routes and save/reload remain unverified; consult the hash-bound review for the actual runtime scope.

CPU checks execute the new MIPS code and original glyph converters: all 176 complete fields, 190 Latin wide/narrow conversions, three non-Latin fallbacks, five overflow/control fallbacks, and all 45 numeric date values pass. GPU/BIOS leaf calls are modeled in these CPU checks; actual muted emulator captures are reviewed separately.

All eleven movies retain the existing 179 caption pages, full wording, timings and source-review qualifications. Re-encoding changes only captioned video frames. Audio/non-video sectors, uncaptioned frames, native dimensions and disc extents remain exact. The original VLC routine executes all 7,207 changed frames with intact output canaries; the maximum declared 17,376 words remains below the unchanged 17,408-word limit. Actual decoded readback includes all 179 cue midpoints, 66 compression-stress samples and 88 boundary samples. No direct audio audition or new translation approval is claimed. The earlier six recognition holds remain open.

## Reproduction

Use 64-bit Python for full-image reconstruction and packaging, and the configured 32-bit Python with Unicorn/Keystone for native CPU tools. Reconstruct the verified 0.1.33 images from its retained patch bundle first. Run each command without `--write` and inspect its plan before repeating with `--write`.

```powershell
python tools/fetch_fusion_font.py
python tools/font_engine34.py
python tools/test_font_engine34.py
python tools/font_art34.py
python tools/movie_font34.py --cues work/translation/en/movies/provisional-v2 --output <new-movie-folder> --style fusion12 --encoding full --allow-provisional
python tools/build_font34.py --baseline-dir <reconstructed33> --output <new-folder> --movies work/source/movie-font-v0134/full12-v1
```

The main compiler remains frozen at 0.1.30. This scoped overlay preserves the 0.1.33 title restoration, transparent flower selector, Latin defaults and original introduction-caption lifecycle. The broader translation goal remains paused. Historical failed harness attempts and intermediate screenshots are preserved separately; the final review identifies the passing candidate and evidence.
