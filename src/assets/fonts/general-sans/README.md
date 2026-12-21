# General Sans web fonts

Source: [General Sans — Fontshare](https://www.fontshare.com/fonts/general-sans)

All files in this directory are unmodified WOFF2 files from the official
Fontshare `GeneralSans_Complete` package:

| File | Weight | Style |
|---|---:|---|
| `GeneralSans-Light.woff2` | 300 | normal |
| `GeneralSans-Regular.woff2` | 400 | normal |
| `GeneralSans-Medium.woff2` | 500 | normal |
| `GeneralSans-Semibold.woff2` | 600 | normal |
| `GeneralSans-Bold.woff2` | 700 | normal |
| `GeneralSans-Italic.woff2` | 400 | italic |
| `GeneralSans-MediumItalic.woff2` | 500 | italic |

The Light 300 and Medium Italic 500 faces were already used by the homepage
hero. The missing regular/medium/semibold/bold normal faces and the true body
italic were added for the global multilingual system so that English text does
not depend on browser-synthesized weights.

Production pages declare this family in
[`src/styles/typography.css`](../../../styles/typography.css) and select it
first for Latin text. The standalone typography test page still uses
[`src/styles/general-sans.css`](../../../styles/general-sans.css) for its own
comparison layout.

The Fontshare license is included at
[`public/licenses/general-sans-ffl.txt`](../../../../public/licenses/general-sans-ffl.txt).
