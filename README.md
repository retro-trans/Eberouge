# Eberouge — English translation

![Eberouge PlayStation English translation patch](docs/assets/social-preview.jpg)

An English fan translation of Takara's two-disc PlayStation game **Eberouge**, `SLPS-00844` / `SLPS-00845`, with native text, font and graphics tools.

**[Download v0.8.0](https://github.com/retro-trans/Eberouge/releases/tag/v0.8.0)** · **[Retro Trans patcher](https://github.com/retro-trans/retro-trans-tools/releases/latest)** · [Gameplay guide](docs/gameplay-guide.html) · [Changelog](CHANGELOG.md)

## Apply the patch

Use your own matching Japanese game images. Downloads contain patches and instructions, never complete game images.

### Retro Trans Automatic

1. Open the current Retro Trans app and refresh its catalog.
2. Select the unpacked **Disc 1 BIN**. Choose Eberouge / disc-1 / English / v0.8.0 and patch to a new file.
3. Repeat with the **Disc 2 BIN**, using disc-2.
4. Keep both patched discs for the game's disc change. If using the supplied CUE companions, make each `FILE` line match its patched BIN's exact filename.

Automatic identifies the complete file by size and SHA-256. This release supports the matching Japanese originals and the exact local v0.1.42 / v0.1.43 images. Select BIN files rather than CUE files in Automatic. Other revisions, modified images and unlisted older translations are not interchangeable.

### Manual xdelta

Download the full patch matching each original disc, or the upgrade matching your exact previous build. Use the manifest to check source hashes and sizes.

```
xdelta3 -d -s original-disc1.bin Eberouge-English-v0.8.0-Disc1.xdelta "Eberouge (En) v0.8.0 (Disc 1).bin"
```

Repeat for Disc2. The CUE ZIP contains descriptor text only. Keep each CUE beside its BIN. Cold boot the patched game; older emulator save states can restore old code and resource caches.

## What is translated?

- Dialogue, narration, choices and ending text, with64,284 English entries in the public script map.
- Native proportional Latin text and Fusion Pixel fonts; readable choices, weekday cards and full status names.
- Title and loading screens, character creation, illustrated profiles, planning menus and other UI graphics.
- Subtitles for eleven movie clips and sixteen voiced character introductions, plus temporary character-creation instructions.
- Latin default names, slash-form dates, English save-year markers and the updated Meadow heading.

Japanese voice audio remains unchanged. The patch uses the original PlayStation memory and VRAM boundaries. v0.8.0 carries forward the verified v0.1.43 cumulative build; this release's game-data change is its title version footer.

## Testing status

Every full and upgrade patch is applied locally to its exact source and checked against the entire target size and SHA-256. The shared manifest, checksums and validation report are compatible with Retro Trans Automatic. Local checks also cover changed-sector EDC/ECC and preservation of all other raw sectors for the release footer overlay.

Existing native checks cover selected menus, dialogue, captions and font paths. **A complete route playthrough, successful save/reload across versions, the complete disc handoff and physical-console testing remain unverified.** Some subtitle recognition readings remain provisional. Please report problems with the version, date/scene, emulator or hardware, and a screenshot. See [release notes](docs/releases/v0.8.0.md) for the exact scope.

This translation was produced with large language models and edited through accuracy, editorial and proofreading passes. It is not a claim of a complete hand translation by a fluent translator.

## Public sources and development

The repository includes translation tools, technical notes, the English-only script export in `work/translation/en/public/scripts.en.json`, UI terms and font notices. Japanese scripts, game images, extracted archives, local configurations and emulator state remain private. Run `tools/strip_jp.py` before committing translation exports.

The release source commit identifies the published tool and English-data snapshot. Historical local overlays also depend on extracted and generated working assets; this repository is not a single-command reconstruction of all those private intermediates. Use the release xdelta files to patch a game. The [release workflow](docs/STANDARD_RELEASES.md), [game analysis](docs/game_analysis.md), [font notes](docs/fusion_font.md) and [debug guide](docs/debug_tools.md) document the retained tooling and qualifications.

## Credits and licenses

Maintained by [binhlt0402](https://github.com/binhlt0402) / [retro-trans](https://github.com/retro-trans). The release structure follows [SRW-Z](https://github.com/retro-trans/SRW-Z) and the shared Retro Trans tools. Fusion Pixel is by [TakWolf](https://github.com/TakWolf/fusion-pixel-font); original font licenses and provenance are retained under tools/fonts. Earlier subtitle artwork retains its documented Noto font notices.

Game and box artwork belong to their original rights holders, including Fujitsu, Japan Media Programming and Takara. The repository license covers the fan translation tools, documentation and English text, not the original game or third-party fonts/artwork. The patch is distributed free.
