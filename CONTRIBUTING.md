# Contributing

Report the release version, game date/scene, emulator or hardware and a screenshot
when describing a problem. Distinguish a translation error from clipping, missing
text, input behavior or an audio/subtitle timing problem. Save files can contain
personal names; share them only if you intend to.

Use the glossary's character names and UI terms. Review English for source
accuracy, then clarity and character voice, then proofreading. Preserve complete
wording and runtime controls. Check actual native pixel fit before shortening text.

Do not commit game images, extracted archives, original Japanese scripts, local
build configurations or emulator state. Public translation exports must be
English-only `.en.json` files written with `tools/strip_jp.py`. Names and UI terms
in the glossary may retain Japanese for identification.

New game text should use native-size pixel fonts. Keep changes within the actual
PlayStation RAM/VRAM and disc-format limits. Preview mutating tools before using
`--write`; retain failed evidence and separate CPU, native scene and full-route
claims. Document each build and update its title footer and changelog.

Releases require explicit maintainer authorization. Never overwrite published
patch assets or reuse a version for changed output bytes. Follow
docs/STANDARD_RELEASES.md and validate every full/upgrade round trip.
