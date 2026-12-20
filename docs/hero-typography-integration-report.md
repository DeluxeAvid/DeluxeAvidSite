# Hero Typography Integration 实施报告

Okuime's Home · 首页首屏 Hero Typography 整合
日期：2026-12-20

## 1. 结论

新版 Typography-led Hero 已接入首页首屏，位置在 Navbar 之后、原 `.intro` 模块之前：

> **A divergent place**
> *To explore and perceive the world.*

- 第一行：General Sans Light，`300 normal`。
- 第二行：General Sans Medium Italic，`500 italic`。
- 两行使用同一个 `--hero-size`；桌面、平板、手机始终保持同字号。
- 桌面 1440px 下两行各占一行；平板 834px 下两行各占一行；手机 390px 下斜体行自然折为两行。
- 首页原有 `.intro`、`.latest`、`.home-closing`、Footer、Spotify Player 全部保留，没有删除、隐藏、替换或简化任何模块。
- 本轮未新增页面路由，未修改 Blog、Essays、RSS 等内容系统，未执行 Git commit 或 push。

默认文案已使用当前优先版本，没有替换 `divergent`，也没有改写第二行。文案集中定义在 [index.astro](../src/pages/index.astro) 的 `heroCopy` 对象中，后续调整只需改这一处。

## 2. Phase 1：当前首页基线

整合前首页包含以下模块，顺序与内容均为本次整合的保护对象：

| 顺序 | 模块 | 原有关键内容 |
|---:|---|---|
| 1 | Navbar | 品牌、6 个导航链接、主题选择器 |
| 2 | `.intro` | `Okuime · 個人站`、`Welcome to Dystopia`、导语、`關於這個站` / `訂閱 RSS` |
| 3 | `.latest` | `最近`、`全部文章`、最近 4 篇文章（标题、日期、摘要、链接） |
| 4 | `.home-closing` | 背景照片、5 张栏目卡片、卡片图片/占位图、描述与链接 |
| 5 | Footer | 日文题辞、站点名、GitHub / RSS 链接、版权 |
| 6 | Spotify Player | 固定在右下角的播放器条与展开面板 |

整合前已捕获并保存基线截图：

- [整合前 Desktop 首屏](hero-typography-integration/baseline/home-before-desktop-top.png)
- [整合前 Desktop 完整页面](hero-typography-integration/baseline/home-before-desktop-full.png)
- [整合前 Tablet 完整页面](hero-typography-integration/baseline/home-before-tablet-full.png)
- [整合前 Mobile 完整页面](hero-typography-integration/baseline/home-before-mobile-full.png)

基线数据（含模块数量、尺寸与文案）保存在
[baseline.json](hero-typography-integration/baseline/baseline.json)。

整合前的字体工作区状态也已确认：

- `src/assets/fonts/general-sans/` 已有真实的 General Sans Light 与 Medium Italic WOFF2。
- 字体声明位于此前的原型样式表中，首页当时尚未加载 General Sans。
- 原 `/hero-typography` 路由仍是独立原型页，文案仍为占位内容。

## 3. Phase 2：整合方案

### 插入位置

在首页 `<main>` 内、`.intro` 之前插入新的 `.home-hero` 模块。Navbar 保持不变，Hero 紧接 Navbar 之后开始；文件顺序变为：

```text
Header → HomeHero → intro → latest → home-closing → Footer → MusicPlayer
```

### Hero 视觉与空间

- Hero 是通栏区块，自身不设置背景色或卡片边框，让首页原有的 `body` 渐变背景直接透出。
- 标题靠近页面两侧但保留安全边距；桌面容器最大宽度 1536px，使用 `clamp(1rem, 3vw, 3rem)` 作为左右边距。
- 初始高度使用 `clamp(32rem, 68svh, 47rem)`；1440×900 下实际高度为 612px，占视口高度约 68%。
- 在 860px 以下改用 `clamp(28rem, 62svh, 42rem)`；移动端保留 44px 最小标题字号，避免为了“放下”而把标题整体缩得很小。
- Hero 下方保留下一模块的露出空间，原 intro 仍可从首屏自然进入，而不是被封闭在一屏展示框内。

### 保留原 intro 的方式

原 `.intro` 的标题、导语、快捷链接全部保留。为了只保留一个页面级 `<h1>`：

- 新 Hero 两行标题成为唯一的 `<h1>`。
- 原 `Welcome to Dystopia` 改为 `<h2 class="intro-title">`，文本不变。
- 该标题由原来的 `clamp(2.2rem, 6vw, 3.2rem)` 调整为 `clamp(1.5rem, 2.4vw, 2rem)`，作为次级标题，避免它在新 Hero 下方与主标题争夺层级。
- 原标题的阅读顺序、居中栏宽、导语和快捷链接保持不变。

这是本轮除间距外，对既有模块做的唯一视觉层级调整；没有修改它的功能、链接或内容。

### 字体与样式复用

- 将原型中有效的 General Sans `@font-face` 和两行标题规则抽成共享实现。
- 首页与 `/hero-typography` 共同使用 `HeroTitle.astro` 和 `general-sans.css`，避免两套字体声明和两套标题样式逐渐偏离。
- 原型页的占位文案和既有版式继续保留；首页使用新的标准文案。

## 4. 修改和新增文件清单

| 类型 | 路径 | 说明 |
|---|---|---|
| 修改 | [src/pages/index.astro](../src/pages/index.astro) | 插入 `HomeHero`；原 intro 标题改为 `h2` 并调整层级；仅在首页取消 `main` 顶部内边距 |
| 新增 | [src/components/HomeHero.astro](../src/components/HomeHero.astro) | 首页 Hero 容器、通栏布局、高度与响应式间距 |
| 新增 | [src/components/HeroTitle.astro](../src/components/HeroTitle.astro) | 共享的两行 H1、字体、字重、斜体与字距 |
| 新增 | [src/styles/general-sans.css](../src/styles/general-sans.css) | 共享 General Sans `@font-face` 与本地 Arial 后备别名 |
| 修改 | [src/pages/hero-typography.astro](../src/pages/hero-typography.astro) | 改用共享 `HeroTitle`，保留原型页及其占位文案 |
| 修改 | [src/styles/hero-typography.css](../src/styles/hero-typography.css) | 移除重复的字体/标题规则，保留原型布局样式 |
| 修改 | [src/assets/fonts/general-sans/README.md](../src/assets/fonts/general-sans/README.md) | 更新字体由首页 Hero 与原型页共享的说明 |
| 修改 | [docs/hero-typography-report.md](hero-typography-report.md) | 添加后续整合状态说明，不改变先前原型记录 |
| 新增 | [docs/hero-typography-integration-report.md](hero-typography-integration-report.md) | 本报告 |
| 新增 | [docs/hero-typography-integration/verification.json](hero-typography-integration/verification.json) | 字体、布局、模块、播放器与客户端导航验证数据 |
| 新增 | [docs/hero-typography-integration/baseline/](hero-typography-integration/baseline/) | 整合前基线截图与基线测量数据 |

没有修改以下文件：

- `src/components/Header.astro`
- `src/components/Footer.astro`
- `src/components/music-player/MusicPlayer.astro`
- `src/layouts/BaseLayout.astro`
- `src/components/BaseHead.astro`
- Blog / Essays / RSS 相关内容与系统
- Footer 的粒子画布、题辞和视觉设计
- Spotify 的播放逻辑与 `transition:persist` 持久化机制

字体文件沿用既有真实文件，没有重新下载或复制：

- `src/assets/fonts/general-sans/GeneralSans-Light.woff2`
- `src/assets/fonts/general-sans/GeneralSans-MediumItalic.woff2`
- 许可证：`public/licenses/general-sans-ffl.txt`

## 5. 字体与加载方式

`general-sans.css` 中的声明保持如下精确映射：

```css
@font-face {
  font-family: "General Sans";
  src: url("../assets/fonts/general-sans/GeneralSans-Light.woff2")
    format("woff2");
  font-weight: 300;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "General Sans";
  src: url("../assets/fonts/general-sans/GeneralSans-MediumItalic.woff2")
    format("woff2");
  font-weight: 500;
  font-style: italic;
  font-display: swap;
}
```

- `HeroTitle.astro` 导入 `general-sans.css`；只有使用该组件的首页与 `/hero-typography` 原型页会包含这些声明。
- 字体栈为 `"General Sans", "GS Fallback", Arial, sans-serif`。
- `"GS Fallback"` 使用本地 Arial 的 normal/italic 别名，不增加额外网络字体。
- 没有使用 `font-synthesis` 或 CSS 变形来伪造斜体。
- `font-display: swap`，字体文件约为 24KB / 25KB，由 Vite 输出为带哈希的 WOFF2 资源。
- 没有改动 Atkinson、Google Fonts、Oswald 或 Zen Old Mincho 等现有字体；这些字体仍然只影响原本使用它们的范围。

浏览器实际渲染验证（Chrome DevTools Protocol `CSS.getPlatformFontsForNode`）：

| 行 | 实际渲染字体 | 字重/样式 | 是否使用真实字体文件 |
|---|---|---|---|
| 第一行 | `GeneralSans-Light` | 300 / normal | 是 |
| 第二行 | `GeneralSans-MediumItalic` | 500 / italic | 是 |

首页 `document.fonts` 中 `General Sans` 的两个 face 均为 `loaded`，性能资源记录中可见两个实际 WOFF2 请求。

## 6. 最终 CSS 参数

首页 Hero 的字号与布局由 `HomeHero.astro` 定义：

```css
--hero-size: clamp(2.75rem, 6.65vw, 108.27px);
--hero-leading: 1;
--hero-gutter: clamp(1rem, 3vw, 3rem);

min-height: clamp(32rem, 68svh, 47rem);
padding: clamp(3rem, 7svh, 6rem) var(--hero-gutter)
  clamp(3.5rem, 8svh, 6rem);
```

`HeroTitle.astro` 中的两行样式：

| 属性 | 第一行 | 第二行 |
|---|---|---|
| `font-family` | `"General Sans", "GS Fallback", Arial, sans-serif` | 同第一行 |
| `font-size` | `var(--hero-size)` | 同第一行 |
| `font-weight` | `300` | `500` |
| `font-style` | `normal` | `italic` |
| `line-height` | `var(--hero-leading, 1)` | 同第一行 |
| `letter-spacing` | `-0.035em` | `-0.04em` |
| `color` | `inherit`，来自站点 `--text-primary` | 同第一行 |
| `text-wrap` | `balance` | `balance` |
| `-webkit-font-smoothing` | `antialiased` | 同第一行 |

桌面 1440px 下的实际计算值：

- 字号：**95.76px**（两行相同）。
- 行高：**95.76px**（两行相同）。
- 第一行字距：`-3.3516px`；第二行字距：`-3.8304px`。
- 亮色标题为 `rgb(15, 18, 25)`；暗色标题为 `rgb(235, 239, 247)`。没有硬编码参考站的 `#ECE8E1`，而是沿用站点的主题变量。

为什么 1440px 下是 95.76px 而不是 108.27px：

- 新文案第二行 `To explore and perceive the world.` 在 108.27px 时实测宽度约 **1491px**。
- 1440px 视口下 Hero 可用宽度约 1354px；如果强行使用 108.27px，要么裁切，要么折行。
- 要求两行同字号且不单独缩小第二行，因此两行一起按流式比例缩放。
- 在 1680px 及以上宽度，字号达到并保持 **108.27px**，与参考上限一致；已验证 1680、1920、2560px。

原 intro 标题的新字号：

```css
font-size: clamp(1.5rem, 2.4vw, 2rem);
```

## 7. 响应式结果

| 视口 | 标题字号 | Light / Italic 视觉行数 | Hero 高度 | 结果 |
|---:|---:|---:|---:|---|
| 2560×1000 | 108.27px | 1 / 1 | 680px | 无溢出 |
| 1920×1000 | 108.27px | 1 / 1 | 680px | 无溢出 |
| 1680×1000 | 108.27px | 1 / 1 | 680px | 无溢出 |
| 1600×1000 | 106.4px | 1 / 1 | 680px | 无溢出 |
| 1440×900 | 95.76px | 1 / 1 | 612px | 两行各一行 |
| 834×1112 | 55.461px | 1 / 1 | 672px | 平板两行结构 |
| 768×1000 | 51.072px | 1 / 1 | 620px | 两行各一行 |
| 720×844 | 47.88px | 1 / 1 | 523.27px | 进入移动端间距 |
| 640×844 | 44px | 1 / 2 | 523.27px | 斜体行开始折行 |
| 390×844 | 44px | 1 / 2 | 523.27px | 手机三行标题 |
| 360×844 | 44px | 1 / 3 | 523.27px | 极窄宽度折行 |
| 320×844 | 44px | 2 / 3 | 523.27px | 最小宽度仍无溢出 |

所有尺寸的两行都使用同一个 `--hero-size`。在窄屏上第二行只是允许自然换行，并没有单独缩小字体。320–2560px 扫描均无横向滚动、文字裁切或脱离 Hero 容器。

## 8. 首页原有模块保留情况

自动化检查结果：

- 页面 section 顺序保持为 `home-hero > intro > latest > home-closing`。
- 页面只有一个 `<h1>`，即新 Hero；原 `Welcome to Dystopia` 仍是可见的 `h2`。
- Navbar 保留品牌、6 个导航链接和主题选择器。通过主题选择器切换亮色/暗色可生效。
- `.intro` 保留：
  - `Okuime · 個人站`
  - `Welcome to Dystopia`（仅层级与字号调整）
  - 完整导语
  - `關於這個站` 与 `訂閱 RSS` 链接，目标路径不变
- `.latest` 保留：
  - 标题 `最近`
  - `全部文章`
  - 4 篇文章的日期、标题、摘要和原有详情链接
- `.home-closing` 保留：
  - 5 张栏目卡片：博客、隨筆、展示、專題、關於
  - 原有描述、链接与卡片图片/占位图
  - 背景图片和原有视觉样式
- Footer 保留：
  - 日文题辞
  - `Okuime's Home`
  - GitHub / RSS 链接
  - 版权信息
- Spotify Player 保留：
  - 固定位置与尺寸
  - 播放器条、展开面板与 `transition:persist`
  - 展开/关闭交互验证通过：`data-expanded` 在 `false → true → false` 之间切换，面板 `inert` 同步变化
  - 初始首屏下 Hero 标题与播放器没有重叠
  - 既有固定在视口底部的行为仍在，滚动时仍可能覆盖下方内容；这是整合前已有的行为，本次按要求未修改播放器。

原模块的 DOM、文案、图片数量（Closing 中 2 张图片）、链接目标和交互都已纳入验证数据。

## 9. 与原型页相比的调整

| 项目 | 此前 `/hero-typography` 原型 | 本次首页整合 |
|---|---|---|
| 文案 | 占位文案 `A quiet home` / `for everything worth keeping.` | 标准文案 `A divergent place` / `To explore and perceive the world.` |
| 位置 | 独立页面、独立主内容宽度 | 首页 `main` 的第一模块，Navbar 之后 |
| 字号 | 固定上限 108.27px；1440px 时为 108.27px | 1440px 下 95.76px，1680px 以上达到 108.27px；两行始终同字号 |
| 高度 | 近似整屏并带底部说明区 | 桌面 68svh / 平板 62svh，给下一模块留出进入空间 |
| 说明文字 | 有原型标签、研究编号和占位说明 | 首页不保留原型标签；Hero 只保留正式标题 |
| 背景 | 独立页面的纯色背景与底线 | 不设置 Hero 背景，延续首页原有渐变，无卡片框 |
| 结构 | 页面自有的原型 Hero 区块 | 抽成 `HomeHero.astro` + `HeroTitle.astro`，由首页与原型页共享标题实现 |
| 移动端 | 48px 下限，斜体行折为两行 | 44px 下限，第二行按新长句折行；两行仍然同字号 |
| 页面影响 | 仅影响原型路由 | 仅首页新增 Hero、intro 标题层级调整和间距联动；其他路由不变 |

原型页仍可通过 `/hero-typography` 访问，占位文案保持原样，以便与正式文案版对比。原型页的共享重构未改变其字体加载与两行 108.27px 结构。

## 10. 预览与截图

本地预览使用成功构建的静态产物（`npm run build` + `npm run preview`）：

- 首页：`http://127.0.0.1:4322/DeluxeAvidSite/`
- 原型页：`http://127.0.0.1:4322/DeluxeAvidSite/hero-typography/`

截图：

- Desktop 1440×900，light：[desktop.png](hero-typography-integration/desktop.png)
- Tablet 834×1112，light（2× 采集）：[tablet.png](hero-typography-integration/tablet.png)
- Mobile 390×844，light（2× 采集）：[mobile.png](hero-typography-integration/mobile.png)
- Desktop 1440×900，dark：[desktop-dark.png](hero-typography-integration/desktop-dark.png)
- 完整首页 Desktop：[full-desktop.png](hero-typography-integration/full-desktop.png)
- 完整首页 Tablet：[full-tablet.png](hero-typography-integration/full-tablet.png)
- 完整首页 Mobile：[full-mobile.png](hero-typography-integration/full-mobile.png)

![首页 Desktop 首屏](hero-typography-integration/desktop.png)

![首页 Tablet 首屏](hero-typography-integration/tablet.png)

![首页 Mobile 首屏](hero-typography-integration/mobile.png)

完整页面截图可见 `.latest`、Closing Visual 与 Footer 均保持存在；整合前的对应截图用于对照。

## 11. 验证结果

- `npm run build` 成功，生成 23 个页面。
- 字体检查：
  - `GeneralSans-Light` 为实际平台字体，加载为 300 normal。
  - `GeneralSans-MediumItalic` 为实际平台字体，加载为 500 italic。
  - 没有回退到 Arial，也没有合成斜体。
- 布局检查：
  - 桌面 1440×900 两行各一行，标题完整位于 Hero 内。
  - 平板 834×1112 两行各一行，Hero 高度 672px。
  - 手机 390×844 第二行折为两行，标题总高度 3 行，无裁切。
  - 320–2560px 扫描无横向溢出。
  - Hero 起点紧接 Navbar 下边缘，标题不与 Navbar 或 Spotify 播放器重叠。
- 既有模块检查：
  - `home-hero > intro > latest > home-closing` 顺序正确。
  - 最近文章 4 条、Closing 卡片 5 张（其中实际图片 2 张，其余 3 张沿用既有占位图）、Footer 内容存在。
  - 原有链接、文案、摘要均保留。
- 交互检查：
  - 主题选择器可以切换暗色，标题颜色随站点 token 变化。
  - Spotify Player 的展开/关闭状态切换正常。
  - 从 `/hero-typography` 通过 Astro 客户端导航返回首页后，Hero 与 General Sans 字体正常加载，仍只有 1 个 `<h1>`。
  - 首页、Blog、Essays 等构建路由保持可访问。

## 12. 范围与后续

已完成：

- 首页 Hero Typography 整合预览；
- 全部既有首页模块保留；
- 字体、响应式、交互与内容回归检查；
- Desktop / Tablet / Mobile 截图及本报告。

未完成或未执行：

- Git commit、push、发布或部署；
- Blog / Essays / RSS 的修改；
- Spotify 播放逻辑修改；
- Footer 设计修改；
- 请求范围之外的首页整体重构。

当前仍在等待确认是否将本次整合视为最终首页版本。确认前没有提交或推送任何变更。

验证限制：

- 截图为 Chromium 159 的桌面/移动视口模拟；未覆盖 Safari、Firefox 或真实移动设备。
- 当前环境下 `npm run dev` 仍会在启动阶段报 `yaml` / `shiki` 模块解析错误，因此使用 `npm run build` + `npm run preview` 验收；该问题不属于本次首页整合引入，也未在本次范围内修复。
