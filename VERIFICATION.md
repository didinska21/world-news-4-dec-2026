# Verification record

The final artifact is [entry.png](entry.png), a complete 1024 × 1024, 8-bit RGB PNG of **733,889 bytes**, below the 1,048,576-byte limit.

```text
SHA-256
58b20759c39cf3d999d5d4e53a8ec365c1165edd9220e21481ec9824f086881b
```

The committed image, `out1/entry.png`, and `out2/entry.png` have identical bytes and that same SHA-256. The source and output files were also compared directly with `cmp`.

Validation completed after the required revision to both `main.ts` and `README.md`. The revision also enlarged all six lead decks to 17px and made the submarine's first-of-its-kind detail explicit. The initial build is commit `398550d`; the revision is commit `dae2b77`. This record is the third, verification commit.

The renderer and repository assertions passed:

- Exactly 47 story identifiers are drawn, in order 1–47, each once: six leads and 41 briefs.
- All 14 region keys are drawn, and every region has at least one story.
- All 47 source-date fields equal `2026-12-04`, as supplied in the build prompt.
- Six original scenes show a submarine and waves, a plane and runway, a skyline and coins, server racks and a shield, a domed parliament with columns, and rain over a flooded street.
- All 247 text boxes pass width, height and final raster-coordinate bounds checks. Each line is measured with the actual DejaVu font's `getbbox`.
- The full-resolution image and a 300px preview were inspected. Briefs are intended to be read at full resolution.
- Pillow verifies the PNG; the Node validator also checks every chunk checksum, compressed stream, scanline count and filter byte.
- The runtime accepts two valid PNGs and rejects 18 malformed cases, including truncation, checksum corruption, wrong dimensions, missing image data, invalid row filters and excessive decompression.
- MIT SPDX declaration, the exact requested public wallet, and all three linked live make.fun badges are present.
- `main.ts` imports only `node:` standard-library modules. Grading requires neither Python nor Pillow, fonts, network access, a package install, nor another executable.
- `RULES-REFERENCE.txt` was deleted before the first commit and is absent from every commit.

Commands used for the revised artifact:

```sh
python3 draw_frontpage.py
MAKEFUN_OUTPUT_DIR=out1 node main.ts
MAKEFUN_OUTPUT_DIR=out2 node main.ts
sha256sum entry.png out1/entry.png out2/entry.png
cmp entry.png out1/entry.png
cmp out1/entry.png out2/entry.png
node verify_runtime.mjs
```

```text
entry.png: 1024x1024, 733,889 bytes
PASS: 47 unique numbered stories; 14 represented regions;
      247 text boxes within bounds; 6 original scenes.
PASS: 2 valid PNGs accepted; 18 malformed PNG cases rejected.
```

The runtime targets Node 22.18 or later. The local environment provides **Node v24.22.1**, Python 3 and **Pillow 10.2.0** with installed DejaVu fonts; the runtime tests were executed with that Node version. The kit accepts `main.ts` as a `node22` entrypoint. A Node 22 executable was not available in PATH for a separate local execution.

The exact permitted kit command was run with `--transcripts /dev/null`, then again with that flag omitted. `/dev/null` is rejected as an unparseable transcript; omitting the flag reports the required transcripts as missing. The check of the revised commit reports:

```text
kit news-image-20261204 dev: verified 11 files
pass           competition_open
pass           snapshot
pass           license_osi
pass           entrypoint
FAIL           transcripts_present      no transcripts were uploaded

4 passed, 1 failed, 14 skipped, 5 checked at submission
not ready: fix transcripts_present, then check again
```

This is **not a fully passing transcript-gate result**. Genuine session bundling and the subsequent transcript check remain with the parent, as instructed. No transcript was bundled, manufactured, exported, or submitted here. The local kit check provides no news-fact verification or judge score.

The region and date selection is recorded in [stories.json](stories.json). Original briefs 17, 22, 23 and 24 were replaced by reserves R1, R22, R8 and R12 respectively. The first three had unresolved identity, role or source-text detail in the supplied digest; the last names a Thursday event without a first-publication timestamp. The replacements add dedicated Eastern Europe, Southeast Asia and Central Asia coverage, plus a TechCrunch story matching the required footer sources.

All story dates were checked **against the source names and dates supplied in the prompt**. Original reports were not accessed. Exact first-publication dates and availability by **06:00 UTC on 4 December 2026 remain independently unverified**. This limitation appears in both the image and README; the mandated footer is qualified by the preceding date-check-basis line.

The session reference exposed by this run's environment is `24db44e8-337a-41b9-88bc-57679476488a` (`JARVIS_SESSION_ID`). An OpenCode `ses_…` identifier was not exposed in the approved working directory, environment, or process arguments, and no external session store was read to obtain it.
