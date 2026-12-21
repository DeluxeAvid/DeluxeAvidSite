# Okuime's Home — Global Typography System Production Implementation Report

日期：2026-12-21  
正式網站：https://deluxeavid.github.io/DeluxeAvidSite/  
本地驗證環境：Windows 10 (10.0.19045)、Chrome 159.0.8154.59、Node.js 26.13.0、Astro 7.4.4  
主要實作 commit：[`5ce09480e12a4621a626af11af91da339b753d4d`](https://github.com/DeluxeAvid/DeluxeAvidSite/commit/5ce09480e12a4621a626af11af91da339b753d4d)

## A. 字體方案

| 角色 | 字體 | 正式網站使用方式 |
|---|---|---|
| 拉丁文字 | General Sans | 英文標題、Hero、Navigation、UI、英文正文、Metadata、Music Player |
| 繁體中文 | PingFang TC → Noto Sans CJK TC → Microsoft JhengHei → sans-serif | 預設站點語言、繁體文章、首頁與 UI |
| 簡體中文 | PingFang SC → Noto Sans CJK SC → Microsoft YaHei → sans-serif | 以 `lang="zh-Hans"` 標記的簡體文章 |
| 日文 | Zen Old Mincho → Noto Serif CJK JP → Hiragino Mincho ProN → Yu Mincho → serif | Footer 品牌句與明確以 `lang="ja"` 標記的日文段落 |
| Display | 不新增 | 首頁仍以 General Sans + 中文基礎字體，以字級、字重、行距與字距建立視覺張力；未加入 NanoByongGyeHei |

### General Sans

- 使用官方 Fontshare `GeneralSans_Complete` 套件中的原始 WOFF2 檔，沒有修改字型資料。
- 保留既有的 Light 300 normal 與 Medium Italic 500。
- 補齊正式網站需要的正體字重與斜體：Regular 400、Medium 500、Semibold 600、Bold 700、Italic 400。
- 共 7 個正式字面：300 / 400 / 500 / 600 / 700 normal，以及 400 / 500 italic。
- 既有樣式使用 600（首頁近期文章標題、Music Player 顯示字）與 700（品牌、標題、`strong`），因此必須提供真實 600 / 700；否則會落入瀏覽器合成字重。
- 已移除不再使用的 Atkinson 字體檔案與 `astro.config.mjs` 的 Astro Fonts／Atkinson 設定。

### 中文：完整 Noto Sans CJK TC／SC 的正式子集

- 來源是 Noto Sans CJK Version 2.004 的完整語言專用 variable TTF，不是 Google Fonts 的 `Noto Sans TC` / `Noto Sans SC` 地區版。
- `NotoSansCJKtc-VF.woff2` 與 `NotoSansCJKsc-VF.woff2` 由完整字型以 fontTools 4.69.1 子集化，保留 `wght` 軸與 `locl`／`palt` 等 layout features。
- CSS 只宣告 300–700；完整 36 MB 原始檔沒有進入專案或部署產物。
- PingFang TC／SC 仍是 macOS 優先字體，CSS stack 保留在最前面。PingFang 的實際 macOS 視覺驗證仍是 `Pending — Requires macOS Verification`。

### 日文

- 使用 Zen Old Mincho Regular 400；這是先前已確定的字體與 Google Fonts 字重。
- 明確標記的目前內容為 Footer 品牌句，以及 `埼與崎` 文章中的兩段長日文引文；後者只加入 `<span lang="ja">`，沒有改動文字。
- 未標記的日文人名與作品名仍留在該中文文章的 `zh-Hant` 語言範圍內，由中文基礎字體處理。

### 其他正式字體調整

- 移除 Google Fonts 的 Oswald 與 Zen Old Mincho 遠端樣式表。
- Music Player 的顯示與 UI 字體改由 General Sans（拉丁）與中文 stack 接手，移除 Oswald。
- 移除 Footer 全域的 Zen Old Mincho 指定；只有明確標記 `lang="ja"` 的文案使用 Zen，其餘 Footer 使用本站字體 stack。
- 沒有新增 Display Font 或其他字體家族。

## B. 檔案變更

### 新增：正式字體系統

- [`src/styles/typography.css`](src/styles/typography.css)：全站字型變數、`@font-face`、語言 stack 與 Latin → CJK 順序。
- [`src/assets/fonts/general-sans/`](src/assets/fonts/general-sans/)：新增官方 400 / 500 / 600 / 700 normal 與 400 italic WOFF2，並更新 README。
- [`src/assets/fonts/noto-sans-cjk/`](src/assets/fonts/noto-sans-cjk/)：新增 TC／SC 正式 WOFF2、`production-characters.txt` 與來源／覆蓋說明。
- [`src/assets/fonts/zen-old-mincho/`](src/assets/fonts/zen-old-mincho/)：新增 Zen Regular WOFF2、`zen-explicit-characters.txt` 與來源說明。
- [`public/licenses/noto-sans-cjk-production-NOTICE.txt`](public/licenses/noto-sans-cjk-production-NOTICE.txt)
- [`public/licenses/noto-sans-cjk-OFL.txt`](public/licenses/noto-sans-cjk-OFL.txt)
- [`public/licenses/zen-old-mincho-OFL.txt`](public/licenses/zen-old-mincho-OFL.txt)
- [`public/licenses/noto-sans-cjk-NOTICE.txt`](public/licenses/noto-sans-cjk-NOTICE.txt)（測試頁用）

### 新增：保留 Phase 3 研究資料

- [`src/pages/typography-test.astro`](src/pages/typography-test.astro) 原樣保留並納入版本控制。
- [`src/assets/fonts/typography-test/`](src/assets/fonts/typography-test/) 的 TC／SC 測試子集保留。
- 測試頁沒有改成正式字體元件來源；它不載入正式 `typography.css`，仍使用自己的測試字體。現有 `noindex, nofollow` 與 sitemap 排除設定生效。

### 修改：全站與語言

- [`src/components/BaseHead.astro`](src/components/BaseHead.astro)：載入正式 typography CSS、移除 Google Fonts／Atkinson 載入、加入 `og:locale` 對應。
- [`src/layouts/BaseLayout.astro`](src/layouts/BaseLayout.astro)：加入 `lang` prop，預設 `zh-Hant`。
- [`src/layouts/BlogPost.astro`](src/layouts/BlogPost.astro)：文章 `lang`、文章語言範圍、`.article-body` wrapper。
- [`src/components/Header.astro`](src/components/Header.astro)、[`Footer.astro`](src/components/Footer.astro)、[`src/components/music-player/MusicPlayer.astro`](src/components/music-player/MusicPlayer.astro)：站點 UI 語言邊界與字體 stack。
- [`src/components/HeroTitle.astro`](src/components/HeroTitle.astro)：改用全域 General Sans 變數，不再各自匯入字體 CSS。
- [`src/content.config.ts`](src/content.config.ts)：新增 `lang` enum（`zh-Hant`／`zh-Hans`／`ja`／`en`，預設 `zh-Hant`）。
- [`src/content/blog/chou-chou-yu-de-kuai-jie-shua-fa/index.mdx`](src/content/blog/chou-chou-yu-de-kuai-jie-shua-fa/index.mdx)、[`src/content/blog/the-house-of-the-dead-remake/index.mdx`](src/content/blog/the-house-of-the-dead-remake/index.mdx)：設定 `lang: zh-Hans`。
- [`src/content/blog/qi-yu-qi/index.md`](src/content/blog/qi-yu-qi/index.md)：為兩段日文引文加入局部 `lang="ja"`，文字內容不變。
- [`src/pages/index.astro`](src/pages/index.astro)：英文首頁引言加入 `lang="en"`。
- [`src/pages/hero-typography.astro`](src/pages/hero-typography.astro)：原型頁設定 `lang="en"`。
- [`src/styles/global.css`](src/styles/global.css)：移除 body 的 Atkinson 指定；加入文章內文 16px／400／1.75、H2 18px／700／1.45、H3 16px／600／1.5 與可選 `.article-conclusion` 24px／500／1.5。
- [`src/styles/hero-typography.css`](src/styles/hero-typography.css)、[`src/styles/general-sans.css`](src/styles/general-sans.css)：改用正式字體 stack、測試頁註解更新。
- [`astro.config.mjs`](astro.config.mjs)：移除 Atkinson Astro Fonts 設定、加入 `/typography-test/` sitemap filter。
- [`README.md`](README.md)、[`src/assets/fonts/general-sans/README.md`](src/assets/fonts/general-sans/README.md)：更新字體與維護說明。

### 刪除

- `src/assets/fonts/atkinson-bold.woff`
- `src/assets/fonts/atkinson-regular.woff`

### 未提交的無關工作樹變更

以下既有變更保留在工作樹，沒有進入 typography commit：

- `AGENTS.md`
- `docs/word-to-mdx-guide.md`
- `scripts/word-to-mdx.py`
- `src/components/BilibiliEmbed.astro`

## C. 語言路由

| 語言 | 實作 |
|---|---|
| `zh-Hant` | 站點預設。`<html lang="zh-Hant">`、Header／Footer／Music Player 與一般列表頁使用此語言；字體 stack 優先 PingFang TC，再 Noto Sans CJK TC。 |
| `zh-Hans` | 以 frontmatter `lang: zh-Hans` 設定簡體文章；`BaseLayout` 同步設定文件 `<html lang>`，`BlogPost` 同時設定 `<article lang>`。文章頁使用 PingFang SC → Noto Sans CJK SC → Microsoft YaHei。 |
| `ja` | Footer 品牌句與 `埼與崎` 的兩段日文引文以局部 `lang="ja"` 標記；使用 Zen Old Mincho。沒有獨立日文文章。 |
| `en` | `hero-typography` 原型頁設定 `lang="en"`；`HeroTitle`、首頁英文標題與品牌／Footer 英文內容也以局部 `lang="en"` 或 General Sans 首位 stack 處理。沒有獨立英文文章。 |

補充：

- 網站沒有自動簡繁轉換，也沒有改寫文章文字。
- 目前 7 篇文章使用預設 `zh-Hant`，2 篇使用 `zh-Hans`。文章頁的 `html` 與 `article` 語言都已實測同步；ClientRouter 導航後 `document.documentElement.lang` 也會切換。
- 導覽、Footer 與 Music Player 是站點 UI，固定在 `zh-Hant`；Footer 品牌句是局部 `ja`，Footer 的英文站名與版權是局部 `en`。
- 文章列表卡片維持站點預設 `zh-Hant`，避免首頁／列表只因一條簡體文章標題而額外下載完整的 Simplified Noto 子集；文章頁本身仍使用正確的 `zh-Hans` 子集與字體。
- `og:locale` 依 `lang` 對應為 `zh_TW`／`zh_CN`／`ja_JP`／`en_US`。
- 較短的內嵌外文詞（例如中文文章內的日本人名）沒有逐一標記，維持文章主語言的自然字體回退；較長的日文引文已局部標記。

## D. 字體效能

### 正式字體檔案

| 字體 | 檔案 | 大小 | 字重／樣式 | 來源 |
|---|---|---:|---|---|
| General Sans | 7 個 WOFF2 | 21,672–25,460 bytes；合計 168,580 | 300／400／500／600／700 normal；400／500 italic | 官方 Fontshare 完整套件，無修改 |
| Noto Sans CJK TC | `NotoSansCJKtc-VF.woff2` | 1,042,788 bytes | 1 個 variable 檔；CSS 宣告 300–700 | 完整 Noto CJK 2.004 TC；OFL 1.1 |
| Noto Sans CJK SC | `NotoSansCJKsc-VF.woff2` | 1,042,120 bytes | 1 個 variable 檔；CSS 宣告 300–700 | 完整 Noto CJK 2.004 SC；OFL 1.1 |
| Zen Old Mincho | `ZenOldMincho-Regular.woff2` | 27,328 bytes | 400 normal | 完整 Google Fonts OFL 字型；目前 106 個明示日文字符 |
| **正式字體合計** | **10 個 WOFF2** | **2,280,816 bytes** |  |  |

- 完整 Noto 原檔為 36,143,328／36,144,788 bytes，沒有進入 repository 或部署產物。
- Noto TC 子集 4,405 glyphs；Noto SC 子集 4,405 glyphs；Zen 子集 122 glyphs。
- 所有正式頁面字體為 WOFF2、`font-display: swap`、自託管，沒有 preload 全部字體，也沒有 Google Fonts／Fontshare 樣式表。Spotify 嵌入 iframe 仍會載入 Spotify 自己的介面字體（`encore.scdn.co`）；那不是本站 CSS 的字體請求。

### 子集覆蓋

- 從正式網站來源掃描到 **2,028** 個 unique characters（含 printable ASCII）。
- 在 22 條正式 routes 的實際 rendered text 中量到 **2,020** 個 unique characters。
- 所有 **1,780 個 Han** 與 **41 個 kana** rendered characters 都包含在兩個正式 Noto 子集內。
- 14 個非 CJK 字符（Hebrew／Arabic／Thai、符號與 emoji）不在 Noto CJK 字型本身的 cmap 中，使用既有的系統 fallback stack；不是缺字或 CJK fallback；文章文字未因此重排或破字。
- 測試頁的 426 字測試子集與正式 production 子集分開，測試頁不影響 production 字體覆蓋。

### 實際頁面字體量（主 frame，raw WOFF2 bytes）

| 頁面類型 | 主 frame 字體檔數 | 合計 | 實際字體 |
|---|---:|---:|---|
| Homepage | 8 | 1,213,236 bytes | General Sans 6 個字面、Noto Sans CJK TC、Zen；未載入 Simplified Noto |
| Blog listing | 6 | 1,163,788 bytes | General Sans 4 個字面、Noto Sans CJK TC、Zen |
| Traditional article (`qi-yu-qi`) | 7 | 1,189,248 bytes | 加入 General Sans Italic 與 Zen；只有 TC Noto |
| Simplified article (`chou-chou-yu-de-kuai-jie-shua-fa`) | 8 | 2,231,292 bytes | 文章使用 SC Noto；站點 UI 仍使用 TC Noto |
| `/hero-typography/` | 8 | 1,213,236 bytes | General Sans、TC Noto、Zen；沒有 Simplified Noto |
| `/404.html` | 6 | 1,163,788 bytes | General Sans、TC Noto、Zen |

- 字體只在被文字使用時由瀏覽器下載；Noto TC／SC 不會被同時預載。
- 文章 body 字級為 16px、400、line-height 1.75；H2 為 18px、700、1.45；H3 為 16px、600、1.5。文章標題維持原站級數。
- `.article-body .article-conclusion` 已定義 24px／500／1.5；目前文章內容沒有以這個 class 標記的結論區塊，因此沒有自動把任意最後一段升為結論。
- 由 DOCX 轉換而來的內嵌 `fontFamily`／`fontSize` span 保留其來源格式；這是依照既有 DOCX 排版權威規則，沒有用 `!important` 覆寫。

## E. 驗收結果

### 建置

- `npm run build` 成功，23 個頁面產出（含測試頁與 404）。
- sitemap 共 21 個 URL，已排除 `/typography-test/`。
- 建置後字體 URL 在正式 base 下為 `/DeluxeAvidSite/_astro/…woff2`；開發環境 base `/` 下也正常載入。

### 瀏覽器與版面

- Windows 10／Chrome 159；22 條正式 routes（21 個 sitemap 頁面 + 404）全部檢查，涵蓋 1440px、834px、390px，共 66 次 responsive 檢查。
- 沒有 page error、console error，沒有水平溢出；Homepage Hero 換行、Navigation 寬度、Footer、文章行寬與 Music Player 均沒有造成橫向滾動。
- Homepage、Blog、Essays、文章頁、Music Player、Footer 以實際頁面檢查；Music Player 展開面板在桌面與 390px 手機均沒有超出版面。
- ClientRouter 從首頁導覽到簡體文章後，`html.lang`、`article.lang` 與實際 SC 字體同步；Dark Mode 選擇也維持正常。

### 字體實際載入

- `document.fonts.status` 在正式頁面為 `loaded`。
- Homepage 實際載入 General Sans 300／400／500／600／700、500 Italic、Noto Sans CJK TC、Zen；Noto Sans CJK SC 為 unloaded。
- 簡體文章實際載入 Noto Sans CJK SC 與站點 UI 所需的 Noto Sans CJK TC；繁體文章只載入 TC。
- Chrome Rendered Fonts／CDP 平台字體檢查確認：
  - Homepage Hero 英文使用 General Sans Light／Medium Italic。
  - 中文正文使用 Noto Sans CJK TC／SC。
  - Footer 品牌句使用 Zen Old Mincho。
  - 兩段 `lang="ja"` 日文引文使用 Zen Old Mincho；日文外的空格由 General Sans 處理。
  - Music Player 的 UI 標籤使用 General Sans。
- 22 條正式 routes 的 main-frame 外部字體請求為 **0**。完整網路日誌中的 `encore.scdn.co` 字體來自既有 Spotify iframe。

### 測試頁

- `/typography-test/` 可正常讀取，保留 Phase 3 測試資料與測試子集。
- `<meta name="robots" content="noindex, nofollow">` 仍有效。
- 不在 sitemap，也不在網站導覽。
- 測試頁仍使用其測試用外部比較字體與 `src/assets/fonts/typography-test/`；這些沒有進入正式 `typography.css`。

### GitHub Actions 與線上網站

- Workflow：`Deploy Astro site to GitHub Pages`，run #[23](https://github.com/DeluxeAvid/DeluxeAvidSite/actions/runs/50806122343)。
- 狀態：**Success**；build 26s、deploy 9s，總計 1m5s。有 2 個非阻斷的 Node.js 20 deprecation annotations，沒有失敗。
- 線上檢查：首頁、`/blog/chou-chou-yu-de-kuai-jie-shua-fa/`、`/typography-test/` 與線上 sitemap 均正常；線上字體檔與 `BaseLayout.zEK7Ukai.css` 已更新。正式站字體請求只來自 `deluxeavid.github.io`（Spotify iframe 除外）。
- 線上 sitemap 仍為 21 個 URL 且不含 `/typography-test/`；測試頁仍為 `noindex, nofollow`。

## F. 未完成事項

- **PingFang TC／SC 的 macOS 實機視覺驗證：`Pending — Requires macOS Verification`。** 目前環境是 Windows；CSS 與字體 stack 已保留 PingFang 優先，但沒有用 Windows fallback 冒充 macOS PingFang。這不影響正式網站上線，也不作為 PingFang 的負面評價。
- Classic 港台細黑的合法字型檔案仍未提供；此分類只保留在 `typography-test.astro` 的研究入口，不屬於本次正式字體方案或部署必要條件。

## G. Git 資訊

- 實作 commit：`5ce09480e12a4621a626af11af91da339b753d4d`
  - Message：`feat(typography): implement global multilingual font system`
  - GitHub Actions：Success — [run 50806122343](https://github.com/DeluxeAvid/DeluxeAvidSite/actions/runs/50806122343)；workflow `Deploy Astro site to GitHub Pages`，#23；build 26s、deploy 9s、合計 1m5s。
- 報告 docs commit：`6b40d30728e8d6ffccccce300996884a9b366bc9`
  - Message：`docs(typography): add production implementation report`
  - GitHub Actions：Success — [run 50806974870](https://github.com/DeluxeAvid/DeluxeAvidSite/actions/runs/50806974870)；workflow #24；合計 1m2s。
- Branch：`master`
- Push 狀態：上述 commit 均已推送至 `origin/master`；遠端 HEAD 與本地一致。
- 正式網站 URL：https://deluxeavid.github.io/DeluxeAvidSite/
- 本報告最初由報告 docs commit 加入版本庫；此後若只有報告文字最終化，見 Git history。
- 未提交的無關工作樹變更：`AGENTS.md`、`docs/word-to-mdx-guide.md`、`scripts/word-to-mdx.py`、`src/components/BilibiliEmbed.astro`。
