# General Sans web fonts

Source: [General Sans — Fontshare](https://www.fontshare.com/fonts/general-sans)

The two WOFF2 files in this directory are copied unmodified from the official
Fontshare `GeneralSans_Complete` package:

- `GeneralSans-Light.woff2` — weight 300, normal
- `GeneralSans-MediumItalic.woff2` — weight 500, italic

They are shared by the homepage hero and the standalone `hero-typography`
prototype through `src/styles/general-sans.css` and `HeroTitle.astro`. The
family is declared as `"General Sans"` with an explicit weight and style for
each file, so the italic line resolves to the real Medium Italic file rather
than a synthesized oblique.

The Fontshare license is included at `public/licenses/general-sans-ffl.txt`.
