# Loading and disc-change cards, build0.1.37

All five captioned cards in the loading/disc-change family are localized on both discs. The native random selector at0x8001B830–0x8001B864 reduces its value modulo3 and indexes the three pointers at0x8005154C: DRANOI, HOLDEN3 and RABISIT. HOLDEN1 and HOLDEN2 are the matching insert-disc cards. Both original PICBG archives are identical. The source inventory, original TIM hashes and native coordinates are in `work/ui/loading37-v1/inventory.json`.

The three loading messages read **Just a moment!** The other two read **Please insert Disc 1.** and **Please insert Disc 2.** Accuracy, editorial and proofreading passes cover all five cards; the English-only record is `work/translation/en/ui/loading37.en.json`.

Four new built-in ImageGen edits translate HOLDEN1, HOLDEN2, HOLDEN3 and RABISIT. The previously generated DRANOI candidate is reused after native fit review. All five selected generated images and native TIM/PNG/3x previews are saved under `work/ui/loading37-v1/selected-v2/`. The four new exact prompts are in `prompts.json`; the reused prompt is in `DRANOI-prompt.txt`. Pink and blue bubble lettering stays directly on the illustration. No rectangle or banner is added.

Conversion downsamples the generated edits to320x224 and quantizes RGB to native5-bit channels. Only the documented caption bands are composited; their outer3/6 rows feather into the original source. Every pixel outside those bands remains source exact, including faces and logos. The original TIM headers, dimensions,16-bit depth, VRAM origin, byte length and per-pixel STP bits are preserved. Caption background restoration is generated artwork within those bands. The initial conversion and failed debug captures remain in their original folders.

The37 overlay changes exactly six PICBG members: those five cards and T_DES for the version footer. Every other packed archive member and every other disc file's raw sectors remain exact against delivered36, including the corrected executable, scripts, movies, voice and intro captions. The random selector and original disc-change handling are unchanged. There is no new RAM or VRAM allocation, and all native texture boundaries remain unchanged. Physical-console testing remains open.

The archive builder appends the enlarged PICBG extent and updates its ISO directory record. Disc1 is812,940,576 bytes /345,638 raw sectors (76.81 minutes); Disc2 is798,835,632 bytes /339,641 sectors (75.48 minutes). Both fit an80-minute360,000-sector CD image, but exceed74-minute media. All changed raw sectors pass EDC/ECC reconstruction. Physical drive seeking and80-minute media compatibility have not been tested; a future archive compaction could reduce this growth without changing the selected artwork. Original movie/audio extents are not moved.

Native previews use the original background loader at0x800131E0, reached from its startup caller, and its two original draw calls. A controlled background-name argument selects each asset. For HOLDEN1/2 only the source HOLDEN3 digit is temporarily changed and restored. Capture pauses at0x8001B878 and uses original StoreImage/DrawSync with the unchanged36 private capture reservation. The full font payload and empty scratch are checked; CPU registers and scratch are restored. It deliberately does not advance16 input polls during this brief interval, which would progress into the opening movie. The source reservation/ownership was tested across frames in the unchanged36 capture implementation. Native comparisons cover all319 visible columns and224 rows in both framebuffers; the original renderer clips column0 to black. These are controlled loader previews, not proof of a complete disc swap or ordinary route. Earlier debug attempts retain their logs and cleanup evidence.

Rebuild from verified36 images, using the selected workspace assets:

```powershell
python tools/build_loading37.py --output work/source/loading37-candidate-v1
python tools/build_loading37.py --output work/source/loading37-candidate-v1 --write
py -3.11 tools/prepare_loading37.py --images work/source/loading37-candidate-v1 --output work/source/loading37-patches-v1
py -3.11 tools/prepare_loading37.py --images work/source/loading37-candidate-v1 --output work/source/loading37-patches-v1 --write
```

Use fresh output folders when rerunning. The main script compiler remains frozen at30. The37 package includes both original-disc VCDIFF patches, CUEs, the review, generated art/prompts and pinned font notices. Only37 full images stay in `work/output`;36 is retained as reconstructing patches, with ten recent patch versions28–37. Boot the new CUE; old emulator save states can restore old code or resource tables. No GitHub release is created. Broader route, save/reload, disc handoff, direct audio audition and physical-hardware qualifications are unchanged.
