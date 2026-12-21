# Okuime's Home

個人網站：文章、隨筆、收藏與專題。以 Astro 建置，輸出靜態檔案並部署在 GitHub Pages。

## 技術棧

- **Astro 7**（靜態輸出、內容集合、`astro:assets` 圖片處理）
- **MDX**：長文與需要元件的文章
- **字體**：[`src/styles/typography.css`](src/styles/typography.css) 集中管理；拉丁 General Sans、中文完整 Noto Sans CJK TC／SC（PingFang 優先）、日文 Zen Old Mincho。本站版面使用字體全部自託管，沒有 Google Fonts／Fontshare 等外部字體請求；Spotify 嵌入播放器的介面字體由 Spotify 提供。`/typography-test/` 是 noindex 的獨立研究頁，不列入 sitemap。
- 沒有前端框架；只有少量原生腳本（主題切換、圖片燈箱、音樂播放器、頁面轉場）

## 目錄結構

```text
src/
  components/   共用介面元件（Header、Footer、PostCard、Icon、燈箱…）
  content/      文章集合：blog、essays
  layouts/      頁面骨架：BaseLayout、BlogPost
  lib/          站內工具：url、content、tags
  pages/        路由（含 /tags）
  styles/       全域樣式
scripts/        Word 轉換器、品牌資產產生器
docs/           文件與專案紀錄
public/         靜態資源（favicon 等）
```

## 開發與建置

```sh
npm install
npm run dev      # http://localhost:4321
npm run build    # 輸出到 dist/
npm run preview
```

## 新增文章

1. 建立 `src/content/blog/<slug>/index.md`（需要元件時用 `.mdx`）。
2. 圖片放在同層的 `images/`，在 frontmatter 以相對路徑引用。
3. Frontmatter：

```yaml
title: 文章標題
description: 一句話摘要，會用在列表與分享卡片
pubDate: 2026-11-30
updatedDate: 2026-12-02   # 選填
heroImage: ./images/cover.jpg
tags: ["鐵道", "東京"]     # 選填，會產生標籤頁
draft: false              # 選填，true 時不會出現在任何產物
lang: zh-Hant             # 選填，文章語言與站點不同時使用
```

`draft: true` 的文章不會進入列表、RSS、sitemap 或建置結果。`lang` 可使用 `zh-Hant`、`zh-Hans`、`ja` 或 `en`；未設定時沿用站點預設的 `zh-Hant`。文章頁以該值設定文件與文章語言，站點導覽、Footer 與播放器維持 `zh-Hant`。

## 站點配置與擴充

- **導覽與社交連結**：`src/consts.ts` 的 `NAV_ITEMS` / `SOCIAL_LINKS`。首頁分區卡片、關於頁列表都由此生成，新增板塊只改一處。
- **站內路徑**：一律使用 `src/lib/url.ts` 的 `withBase()`，不要手動拼接 `BASE_URL`（部署在子路徑時會出錯）。
- **文章查詢**：`src/lib/content.ts` 的 `getPublished()` / `getPublishedEntries()`；新增內容集合時沿用同一入口。
- **標籤**：`src/lib/tags.ts` 彙整 `tags`，頁面在 `src/pages/tags/`。
- **新增集合**：在 `src/content.config.ts` 以共用的 `basePost` 擴充，再於 `CollectionName` 加入名稱。

## Word → MDX

長稿先在 Word 完成，再由 `scripts/word-to-mdx.py` 轉換：

```sh
python scripts/word-to-mdx.py <file.docx> --date 2026-11-30 --description "摘要"
```

用法與已知限制見 `docs/word-to-mdx-guide.md`。**DOCX 是排版基準**：轉換後要對照文件檢查字級、對齊、強調與圖片位置，建置成功不代表還原正確。

## 品牌資產

```sh
python scripts/generate-brand-assets.py
```

產生 `src/assets/og-default.png`（1200×630 分享卡）與 `public/favicon.ico`，視覺與 `public/favicon.svg` 一致。

## 部署

推送到 `master` 後由 `.github/workflows/deploy.yml` 建置並發布到 GitHub Pages，站點位於 `/DeluxeAvidSite` 子路徑。

## 相關文件

- [typography-production-implementation-report.md](typography-production-implementation-report.md)：2026-12-21 全局字體系統實作、驗證與部署報告
- `AGENTS.md`：協作方式、DOCX 排版規範與驗證要求
- `docs/project-history/`：階段性成果與後續規劃
