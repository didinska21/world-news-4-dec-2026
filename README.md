# 47 dated stories, 14 regions, illustrated scenes, map key, UTC strip, date check — Friday 4 December 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![Live rank](https://make.fun/badge/news-image-20261204/didinska21/world-news-4-dec-2026/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Live reward](https://make.fun/badge/news-image-20261204/didinska21/world-news-4-dec-2026/reward.svg)](https://make.fun/bounty/news-image-20261204)

An illustrated newspaper for **Friday 4 December 2026**: six lead scenes, 41 numbered briefs, a schematic world map, a key covering 14 regions, and six UTC reading slots. The lead stories cover North Korea's submarine, Venezuela's returning opposition leader, billionaire wealth, Canada's cyberattack, India's legislation, and Gaza's flooding. Every shape and line of code was written fresh during this build.

![The World in One Day](entry.png)

The image measures 1024 × 1024 pixels. The six scenes are symbolic illustrations, rather than photographs or claims to document a particular aircraft, building, or vessel. Region codes connect each story to the map key. The UTC strip labels reading slots, not the times of events.

The 14 regions are North America; Central America & Caribbean; South America; Western Europe; Eastern Europe; Middle East; North Africa; Sub-Saharan Africa; South Asia; East Asia; Southeast Asia; Oceania; Central Asia; and Global. All 14 have at least one story.

Date check: story dates and source names were compared with the dated source digest supplied in the build brief, whose cutoff is **06:00 UTC on 4 December 2026**. Original reports were not opened. Their first-publication timestamps and availability by that cutoff have therefore **not been independently verified**. The footer's source check refers to this supplied digest. No source links or timestamps have been invented.

[stories.json](stories.json) records every numbered story, its supplied first-report date, source, region, and the four substitutions. Original briefs 17, 22, 23, and 24 were replaced with reserves R1 (Ukraine), R22 (T. Rowe Price), R8 (Vietnam), and R12 (Uzbekistan). Their source text, identity or role, or first-publication timing could not be resolved from the prompt; the last explicitly described a Thursday event. The reserves provide dedicated Eastern Europe, Southeast Asia and Central Asia coverage, and a TechCrunch item supporting the required footer source list.

Build the image with Python 3 and Pillow 10.2, using installed DejaVu fonts:

```sh
python3 draw_frontpage.py
```

The renderer measures every text box and writes a layout audit. The competition entrypoint uses only Node's standard library and the committed PNG:

```sh
MAKEFUN_OUTPUT_DIR=out1 node main.ts
MAKEFUN_OUTPUT_DIR=out2 node main.ts
sha256sum entry.png out1/entry.png out2/entry.png
```

Run on Node 22.18 or later. The entrypoint checks PNG signature, dimensions and size, creates the output directory, and writes the same committed bytes every run. It defaults to `/output/entry.png`. Pillow and fonts are build dependencies; the grading run only executes `main.ts`.

MIT licensed. Payout ownership is recorded in [.makefun/owner.json](.makefun/owner.json).
