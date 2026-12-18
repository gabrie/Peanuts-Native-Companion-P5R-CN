# Source — Persona 5 Royal Asian release CN companion

Module source changes for the cn6 package in this repository.

- Upstream: https://github.com/igawa6/eden-duo-companions
- Base commit: `d46ce94` (the tree the official 1.1.1 package was built from)
- `p5r-asia-cn.patch` — full diff against that base (20 files changed,
  229 insertions, 203 deletions, plus the new `p5r_sc_glyphs.h`).
  Apply with `git apply p5r-asia-cn.patch` in a checkout of the base commit.
- `native/modules/` — the same 21 files in full, at their upstream paths,
  for reading without applying the patch.
- `tools/` — packaging scripts used for the CN package (manifest
  localization, Chinese font atlas generation, packing, audit). Paths in
  them are the build machine's; adjust before reuse.

What the changes do, and nothing else:

- Retarget the module from the international release
  (`01005CA01580E000`) to the Asian release (`01004B10157F2000`):
  TitleID, `EN/` → `SC/` romfs paths, `ALL_USEU.CPK` → `ALL_ASIA.CPK`,
  `region_useu` → `region_asia`.
- Add Simplified Chinese text decoding: the Asian release encodes Chinese
  as glyph indices (GB2312 order), which the upstream decoder rejects as
  undecodable, leaving item/skill/persona names blank. `p5r_sc_glyphs.h`
  is the glyph-index → UTF-8 table; the reader files route name tables,
  descriptions, social/stat labels through it.
- Translate hardcoded module strings (weekday, time of day, status,
  waiting/equip prompts) to Chinese.

The lower-screen layout (1280x960), localized manifest text, calendar
highlight alignment and the Chinese font atlas live in the package zip
itself (manifest/art recipe), not in the module source.

License: GPL-3.0, see [../LICENSE](../LICENSE).
