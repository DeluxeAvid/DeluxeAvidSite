# Noto Sans CJK TC / SC production subsets

Production Chinese faces for Okuime's Home.

## Source

- Family: Noto Sans CJK TC / SC, Version 2.004 (language-specific variable TTF)
- Project: [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk)
- License: SIL Open Font License 1.1
- Complete source file hashes:
  - `NotoSansCJKtc-VF.ttf` — 36,143,328 bytes — `6b40dd16cf1b73b5a7a0ed2472d641b60e3e85e87211abd20009f67d841425da`
  - `NotoSansCJKsc-VF.ttf` — 36,144,788 bytes — `990c807e79c25662a5a9ecf7f971baeb2bf2eab9a559e5ecf15cdfdb8561d21f`

These are the complete language-specific Noto CJK fonts validated during Phase 3,
not the smaller Google Fonts `Noto Sans TC` / `Noto Sans SC` region-specific
families. The complete 36 MB source files are not part of the repository.

## Production subsets

The production character set was extracted from the site's actual source at the
time of implementation: all blog and essay content, pages, layouts, components,
and site constants, excluding the standalone `typography-test.astro` research
page and the unrelated untracked `BilibiliEmbed.astro` component. The exact
character set is recorded in [`production-characters.txt`](./production-characters.txt).

- 2,028 unique characters requested, including printable ASCII.
- All Chinese Han, kana, punctuation, and symbols supported by the complete
  Noto CJK fonts are included; 2,014 of the requested characters are present in
  the full Noto cmap.
- 14 incidental non-CJK characters (Hebrew, Arabic, Thai, emoji/symbol glyphs)
  are not in Noto CJK itself and remain on the browser/system fallback stack.
- Requested weight axis: 300–700. The source `wght` axis is 100–900 and is
  retained in the file; `src/styles/typography.css` exposes the 300–700 range.
- Layout features, including `locl` and `palt`, are preserved.

A later rendered-text audit across all 22 production routes found 2,020 unique
characters. Every Han and kana character in that rendered set was present in
both production subsets; the 14 unsupported non-CJK characters above were the
only fallbacks.

| File | Bytes | Glyphs | SHA-256 |
|---|---:|---:|---|
| `NotoSansCJKtc-VF.woff2` | 1,042,788 | 4,405 | `bc40533b1fdc60ea3b96a69ccee3d65db765c9da8bb5f31d74f5106d3c3bf44c` |
| `NotoSansCJKsc-VF.woff2` | 1,042,120 | 4,405 | `ad3fa3ac10d287d6be04794fbc960a9eecf6edc5d57970774557c6ecd774dfb0` |

The files were subset with fontTools 4.69.1 from the complete source with
`--layout-features=* --layout-scripts=*`. After adding significant new text,
rescan the production source, regenerate `production-characters.txt`, and rebuild
the subsets; do not let new article text depend only on system fallback.

## License and attribution

- [`public/licenses/noto-sans-cjk-OFL.txt`](../../../../public/licenses/noto-sans-cjk-OFL.txt)
- [`public/licenses/noto-sans-cjk-production-NOTICE.txt`](../../../../public/licenses/noto-sans-cjk-production-NOTICE.txt)

The existing test-lab files under `src/assets/fonts/typography-test/` remain
separate from these production subsets.
