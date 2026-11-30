# Standard Retro Trans releases

This project follows [SRW-Z's release workflow](https://github.com/retro-trans/SRW-Z/blob/main/docs/STANDARD_RELEASES.md) and the shared [Retro Trans standard](https://github.com/retro-trans/retro-trans-tools/blob/main/docs/RELEASE_STANDARD.md).

Eberouge is registered as `eberouge`, platform `PS1`, with disc IDs `SLPS-00844` and `SLPS-00845`. The two discs are independent binary editions, `disc-1` and `disc-2`. Automatic identifies their unpacked BIN files by complete size and SHA-256. The first public release, v0.8.0, provides only two full patches from the Japanese originals. Select the BIN rather than the CUE in Automatic. Patch both discs separately. CUE companions are supplied for manual/emulator use; their FILE names must match the actual output BIN names.

Every release has bare xdelta files, one BUILD-MANIFEST.json, SHA256SUMS.txt and VALIDATION.json. A local original-to-target or upgrade round trip verifies every target byte. The hosted workflow verifies uploaded metadata and patch bytes; it does not run the game without the original discs. No complete game binaries or Japanese scripts are published.

Install requirements-release.txt with64-bit Python3.11+. Keep a private configuration under ignored work/source/. It contains actual local source/target paths, package IDs and numeric versions. The public manifest never contains those local paths. The release helper pins a clean public HEAD, generates a source archive, stages a draft, verifies uploaded assets and publishes only after all checks pass. Existing releases and assets are never overwritten.

```
python tools/release.py 0.8.0 --config work/source/release-local.json --out work/source/release080-publish --dry
python tools/release.py 0.8.0 --config work/source/release-local.json --out work/source/release080-publish --build-only
```

The central catalog discovers published stable releases hourly or through a scoped Refresh patch catalog run for `retro-trans/Eberouge`. Validate publication with `python tools/validate_release.py v0.8.0` and verify that both disc editions appear in the central catalog. A successful patch round trip is separate from gameplay, save/reload, disc swapping or physical-console testing.

Maintainer-requested withdrawals follow the shared standard: preserve exact retired patch identities under the catalog's `withdrawn_releases`, remove their active routes and downloads, and update the live manifest, validation records and checksums. This metadata correction does not change surviving full patch bytes, game output identities, the tag or its pinned source archive. The original source snapshot remains historical; current public instructions live on main and the release page.
