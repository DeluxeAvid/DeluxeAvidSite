# Zen Old Mincho production subset

The site's established Japanese display face, used for Japanese content that is
explicitly marked with `lang="ja"`.

Current production scopes:

- Footer brand sentence `人生のすべては時間で測ることはできない。`
- The two long Japanese source quotations in `src/content/blog/qi-yu-qi/index.md`

- Source: [Google Fonts — Zen Old Mincho](https://fonts.google.com/specimen/Zen+Old+Mincho)
- Source file: `ZenOldMincho-Regular.ttf` (Google Fonts repository, OFL)
- Source hash: `4c051a78a21c4e8e9dccf1c754776d33f356b8cc6ef95d9b64761b9bae814b84`
- Weight: Regular 400 only, matching the previously selected Google Fonts face.
- License: SIL Open Font License 1.1

The production subset covers the unique characters in those marked scopes:

- 106 unique characters requested.
- 122 glyphs in the WOFF2 file.
- 27,328 bytes.
- SHA-256: `8e810e8b1b7024a0c2a309a487637f28abbe5327e512023505a067106c936bf7`.

The exact character list is in
[`zen-explicit-characters.txt`](./zen-explicit-characters.txt). Inline Japanese
names inside Chinese articles that are not explicitly marked as Japanese remain
under those articles' Chinese language scope. If new explicitly marked Japanese
content is added, extend the character list and regenerate this subset.

## License

[`public/licenses/zen-old-mincho-OFL.txt`](../../../../public/licenses/zen-old-mincho-OFL.txt)
