# AGENTS.md

## Project overview

This is DeluxeAvid's personal website, built with Astro, MDX, and content collections. Preserve the existing architecture and visual conventions when making changes.

## Structure and workflow

- `src/pages/` defines routes, including blog, essays, and showcase pages.
- `src/content/blog/` and `src/content/essays/` hold authored content; article folders may contain an `index.md`/`index.mdx` and an `images/` directory.
- `src/components/`, `src/layouts/`, and `src/styles/` contain reusable UI, page layouts, and global styling.
- `public/` contains static assets; `scripts/word-to-mdx.py` is the project converter.
- `docs/word-to-mdx-guide.md` documents converter usage; `drafts/` and backup folders are not canonical published content unless explicitly requested.
- Run project commands from the root. `npm run dev` starts Astro locally; `npm run build` performs the production build. Python converter dependencies are listed in `requirements.txt`; use the project's Python environment where available.
- For converter work, treat the supplied `word-to-mdx(7).py` as the baseline context. Compare it with `scripts/word-to-mdx.py` and establish the intended implementation before editing. Do not silently replace one with the other.

## DOCX is the authoritative layout standard

For Word-to-MDX work, the current DOCX is the sole authority for article wording, paragraph and character formatting, image placement, wrapping, order, and final appearance. MDX is a conversion output to inspect and correct; it is not a formatting reference. Do not rewrite, omit, or rearrange source text without explicit direction. Compare the rendered site with the DOCX, not just the generated source.

## Known conversion defects to investigate

Reported issues in the current converter baseline include:

- Chinese 黑体 and Arial not rendering as intended. Distinguish whether the converter reads and emits font settings correctly from whether the visitor's browser has or loads the font.
- Font authority: use the font specified by the current DOCX for each run, including inherited/style/theme font settings. Only when DOCX resolves the run to 等线 or 等线 Light should the converter omit an explicit `font-family` so the site's CSS default applies. Do not replace other DOCX fonts with the site's default unless the user explicitly requests a font override for a specific article. For `完整解說2011版俄羅斯國家形象宣傳片.docx`, the user has requested that all runs resolved to 黑体 render as 宋体; preserve other fonts such as Arial. The user suspects this may be related to a previously observed 黑体 issue in Bilibili danmu; this is a hypothesis, not a confirmed shared root cause, and does not authorize a global Bilibili font change.
- Paragraph alignment and font size being lost, including an image caption that should be centered, bold, and 五号 while body text is 四号.
- Bold and italic becoming malformed across adjacent Word Runs, including literal or broken Markdown emphasis markers and incorrect emphasis boundaries.
- Floating or anchored images losing wrapping or position and appearing in the wrong place, including an image moving into the middle of the “犹太自治区” passage; image and text order may also be wrong. A confirmed converter cause was that anchored images were extracted from their paragraph and appended after it, dropping Word's paragraph-relative vertical anchor. The converter now places these images back at estimated paragraph offsets while preserving float/wrap alignment; block images snap to nearby punctuation/whitespace boundaries to avoid splitting words. Compare against the DOCX because this is an estimate of Word layout, not a full Word layout engine.

These reports are not a complete defect list. Inspect the DOCX structure, converter behavior, generated MDX, and rendered result to identify related failures and root causes before proposing changes. A visible CSS font-family declaration alone does not prove which font the browser used.

## Minimal-change development rules

- Make the smallest targeted change that addresses a demonstrated root cause. Avoid broad rewrites, unrelated cleanup, formatting churn, and speculative changes.
- Preserve existing article wording and site behavior. Keep converter changes in the converter unless evidence requires a site component or style change.
- Before editing, inspect relevant source files and current working-tree changes. Do not overwrite user changes.
- Keep generated content and media scoped to the intended article. Do not modify the authoritative DOCX.
- Explain scope and important tradeoffs plainly. Ask only when a real decision cannot be inferred from the project or request.
- Do not create Git commits, push changes, publish, or deploy unless explicitly asked.

## Verification requirements

After a converter or site change, use checks relevant to the change: Python syntax validation, focused conversion or regression checks, Astro production build, and visual comparison of the converted article against the DOCX for typography, alignment, size, emphasis, image order, placement, and wrapping. A successful script run or build alone does not establish faithful conversion. Do not add or run tests unless the user asks to test or verify. When verification is requested or required, report what ran and what remains unchecked. Never alter the source DOCX to make a check pass.

## Collaboration preferences

- Inspect carefully and explain likely causes before making focused changes.
- Treat the DOCX as the final presentation target and preserve its wording.
- Work incrementally; state what changed and why, and report verification results and limits clearly.
- Avoid unsolicited refactors. Do not publish or make Git commits or pushes without authorization.

## Existing Astro guidance

Start the development server in background mode (`astro dev --background`) and manage it with `astro dev stop`, `astro dev status`, and `astro dev logs`.

For Astro-specific changes, consult the relevant official guide at https://docs.astro.build, including routing, components, content collections, styling, or internationalization as applicable.
