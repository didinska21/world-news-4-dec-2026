# 47 dated stories, 14 regions, illustrated scenes, map key, UTC strip, date check — Friday 4 December 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![Live rank](https://make.fun/badge/news-image-20261204/didinska21/world-news-4-dec-2026/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Live reward](https://make.fun/badge/news-image-20261204/didinska21/world-news-4-dec-2026/reward.svg)](https://make.fun/bounty/news-image-20261204)

A single illustrated front page for **Friday 4 December 2026**, with **47 numbered stories across 14 represented regions**. Six drawn scenes lead on North Korea's submarine, Gonzalez's return to Venezuela, billionaire wealth, Canada's cyberattack, India's legislation, and Gaza's floods. Three columns add 41 briefs; a schematic world map and region key connect the coverage. All artwork and code were written fresh in this session.

![The World in One Day](entry.png)

The 1024 × 1024 PNG uses symbolic scene illustrations and a prominent Friday date line. Six UTC reading slots (00, 04, 08, 12, 16 and 20) organize reading; they carry no event-time claims. The date, lead headlines and recognizable scenes provide the overview at 300 pixels wide; briefs are intended for full-resolution reading.

The 14 regions are North America; Central America & Caribbean; South America; Western Europe; Eastern Europe; Middle East; North Africa; Sub-Saharan Africa; South Asia; East Asia; Southeast Asia; Oceania; Central Asia; and Global. All 14 have at least one story.

Date check: story dates and source names were compared with the dated source digest supplied in the build brief, whose cutoff is **06:00 UTC on 4 December 2026**. Original reports were not opened. Their first-publication timestamps and availability by that cutoff have therefore **not been independently verified**. The footer's source check refers to this supplied digest. No source links or timestamps have been invented.

[stories.json](stories.json) records every numbered story, its supplied first-report date, source, region, and the four substitutions. Original briefs 17, 22, 23, and 24 were replaced with reserves R1 (Ukraine), R22 (T. Rowe Price), R8 (Vietnam), and R12 (Uzbekistan). Their source text, identity or role, or first-publication timing could not be resolved from the prompt; the last explicitly described a Thursday event. The reserves provide dedicated Eastern Europe, Southeast Asia and Central Asia coverage, and a TechCrunch item supporting the required footer source list.

Build the image with Python 3 and Pillow 10.2, using installed DejaVu fonts:

```sh
python3 draw_frontpage.py
```

The renderer measures ink bounds with `font.getbbox`, wraps text, and asserts every line fits horizontally and vertically, including its final raster coordinates. It checks that story identifiers 1–47 occur exactly once as story identifiers, all 14 keys have coverage, and all supplied first-report dates are 4 December. `layout-audit.json` and `preview-300.png` are generated locally and ignored by Git.

The competition entrypoint uses only Node's standard library and the committed PNG:

```sh
MAKEFUN_OUTPUT_DIR=out1 node main.ts
MAKEFUN_OUTPUT_DIR=out2 node main.ts
sha256sum entry.png out1/entry.png out2/entry.png
node verify_runtime.mjs
```

Run on Node 22.18 or later. Before writing, `main.ts` validates the signature, 1 MiB cap, exact dimensions, RGB encoding, every chunk checksum, complete chunk boundaries, consecutive image data, final IEND, bounded decompression and every scanline filter. It creates `$MAKEFUN_OUTPUT_DIR` (default `/output`) and preserves the committed bytes exactly. Source resolution is relative to `main.ts`, so a different working directory does not change the source image. Pillow and fonts are build dependencies; the grading run only executes `main.ts` and reads the committed `entry.png`.

The local kit check requires transcripts even when `/dev/null` is supplied or the flag is omitted. Image and runtime verification can pass independently, but the full transcript gate remains pending the parent's genuine session bundle. [VERIFICATION.md](VERIFICATION.md) records the completed checks and this limitation.

MIT licensed. Payout ownership is recorded in [.makefun/owner.json](.makefun/owner.json).
