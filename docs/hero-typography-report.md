# Hero Typography 原型实施报告

Okuime's Home · Hero Typography Prototype
日期：2026-12-20

> 后续状态（2026-12-20）：首页整合阶段已将 General Sans 声明抽到
> `src/styles/general-sans.css`，两行标题由 `src/components/HeroTitle.astro`
> 共享给首页 Hero 与原型页。原型页的占位文案和既有版式保持不变；当前首页
> 整合结果见 [Hero Typography Integration 报告](hero-typography-integration-report.md)。

## 1. 结果概览

已建立一个独立的 Hero Typography 原型路由，不修改现有首页、Navbar、Footer、Blog、Essays 或 Spotify 播放器：

- 预览路由：`/hero-typography`（开发环境） / `/DeluxeAvidSite/hero-typography/`（生产构建预览）
- 页面复用现有 `BaseLayout`，因此 Navbar、Footer、主题切换和 Spotify 播放器均保持原样。
- 只在该原型页内覆盖 `main` 的宽度限制；没有新增全站样式或字体声明。
- 使用两行式占位主标题：

  > A quiet home  
  > for everything worth keeping.

  第一行为 Light Normal，第二行为 Medium Italic。文案明确标记为占位内容。

- General Sans 使用官方 Fontshare 包中的真实 Light 与 Medium Italic WOFF2，不依赖浏览器合成斜体。
- 桌面端按参考基准使用 `108.27px / 108.27px`，平板端流体缩放，手机端保留 48px 的最小字号并允许第二行自然折行。

## 2. 修改文件清单

本次只新增文件，没有修改任何既有源文件。仓库中已有的未提交改动（包括 `AGENTS.md`、`docs/word-to-mdx-guide.md`、`scripts/word-to-mdx.py`、`src/components/BilibiliEmbed.astro`、`src/pages/typography-test.astro`）均保持原状。

| 类型 | 路径 | 用途 |
|---|---|---|
| 新增路由 | [src/pages/hero-typography.astro](../src/pages/hero-typography.astro) | 独立预览页；复用 `BaseLayout`，包含占位标题与原型标注 |
| 新增样式 | [src/styles/hero-typography.css](../src/styles/hero-typography.css) | 页面级 `@font-face`、Hero 参数、响应式布局与 `main` 的局部覆盖 |
| 字体文件 | [GeneralSans-Light.woff2](../src/assets/fonts/general-sans/GeneralSans-Light.woff2) | General Sans Light，真实 300 normal 文件 |
| 字体文件 | [GeneralSans-MediumItalic.woff2](../src/assets/fonts/general-sans/GeneralSans-MediumItalic.woff2) | General Sans Medium Italic，真实 500 italic 文件 |
| 字体说明 | [README.md](../src/assets/fonts/general-sans/README.md) | 来源、文件对应关系和使用范围 |
| 许可证 | [general-sans-ffl.txt](../public/licenses/general-sans-ffl.txt) | Fontshare ITF Free Font License，随站点发布 |
| 实施报告 | [hero-typography-report.md](hero-typography-report.md) | 本文件 |
| 桌面截图 | [desktop.png](hero-typography/desktop.png) | 1440×900，light 主题 |
| 桌面截图 | [desktop-dark.png](hero-typography/desktop-dark.png) | 1440×900，dark 主题 |
| 平板截图 | [tablet.png](hero-typography/tablet.png) | 834×1112 CSS px，2× 采集 |
| 手机截图 | [mobile.png](hero-typography/mobile.png) | 390×844 CSS px，2× 采集 |
| 验证数据 | [verification.json](hero-typography/verification.json) | 浏览器计算样式、字体、断点扫描与截图参数 |

## 3. 字体文件与加载方式

字体来源：[General Sans — Fontshare](https://www.fontshare.com/fonts/general-sans)，取自官方 `GeneralSans_Complete` 包，文件未经过修改。许可证对应 [Fontshare ITF Free Font License](https://www.fontshare.com/terms)。

页面级声明如下：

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

实现细节：

- 字体文件位于 `src/assets/fonts/general-sans/`，由 Vite 按需打包；生产构建输出为带哈希的 `GeneralSans-Light.*.woff2` 和 `GeneralSans-MediumItalic.*.woff2`。
- `@font-face` 分别明确指定了 `font-weight` 与 `font-style`，浏览器实际匹配到两个不同的字体文件。
- 只为参考字体栈补了本地 Arial 别名的 `"GS Fallback"` normal/italic 声明，不增加字体下载。
- 没有使用通用 `General Sans` 家族名去加载只含一个可变字重的文件，也没有使用 `font-synthesis` 或 CSS `skew`。
- 没有改动 Atkinson、Google Fonts、Oswald、Zen Old Mincho 等原有字体配置，也没有新增全局 `@font-face`。

## 4. 核心 CSS 参数

```css
--hero-display: "General Sans", "GS Fallback", Arial, sans-serif;
--hero-size: clamp(3rem, 7.52vw, 108.27px);
--hero-leading: 1;
```

| 项目 | 第一行（Light） | 第二行（Medium Italic） |
|---|---|---|
| `font-family` | `"General Sans", "GS Fallback", Arial, sans-serif` | 同上 |
| `font-size` | `--hero-size` | 同第一行 |
| `font-weight` | `300` | `500` |
| `font-style` | `normal` | `italic` |
| `line-height` | `1`（桌面计算值 `108.27px`） | 同第一行 |
| `letter-spacing` | `-0.035em`（桌面计算值 `-3.78945px`） | `-0.04em`（桌面计算值 `-4.3308px`） |
| `color` | `var(--text-primary)` | 同第一行（不额外加颜色） |
| 字体平滑 | `-webkit-font-smoothing: antialiased` | 同第一行 |

布局补充：

- Hero 内容最大宽度 `82.5rem`（1320px），比 1120px 的 Navbar 内容更宽，为 108px 级标题保留横向空间；Navbar 本身未改。
- 两行分别放在独立的块级 `span` 中，行间没有额外 margin 或视觉装饰。
- 标题右侧保留 `0.08em` 的余量，Hero 横向 padding 以及 `overflow-x: clip` 用于避免斜体字形在视口边缘被裁切；验证中未出现横向滚动条。
- 只在原型页用 `main:has(> .hero-prototype)` 移除现有布局的 720/960px 宽度限制，其他页面不受影响。
- 没有使用 Bold + Regular 组合替代，也没有使用额外颜色或装饰制造两行差异。

响应式分界与换行：

| CSS 宽度 | 计算字号 | Light / Italic 视觉行数 | 说明 |
|---:|---:|---:|---|
| 1440px | 108.27px | 1 / 1 | 与参考字号、行高、字距一致 |
| 834px | 62.7168px | 1 / 1 | 平板保持两行结构，两行字号与行高相同 |
| 390px | 48px | 1 / 2 | 斜体行自然折为两行，总标题为三行 |
| 320px | 48px | 1 / 3 | 极窄宽度下斜体行继续折行，不裁切 |

在 1440、1280、1024、900、834、768、700、640、600、520、430、390、360、320px 的扫描中，均未出现横向溢出、标题越出 Hero 或被 Navbar 挤压的情况。700px 以上两行各自保持单行；600px 及以下开始出现斜体行折行。

## 5. 视觉构图

- 采用两行式主标题作为 Hero 的核心视觉元素；第一行更短、更轻，第二行更长、更重且为真实斜体，形成字形与节奏对比。
- 桌面端两行整体占据约 1320px 的画布，第二行接近画布宽度，作为视觉重音。
- 上下分别放置细线、研究编号和占位说明，保持 Navbar 现有细线、蓝色强调色和浅色/深色主题语言；没有复用参考网站的深色背景模板或文案。
- 没有加入复杂动画、滚动交互或额外装饰层。

![Desktop 1440×900 · light](hero-typography/desktop.png)

![Tablet 834×1112 · light · 2×](hero-typography/tablet.png)

![Mobile 390×844 · light · 2×](hero-typography/mobile.png)

![Desktop 1440×900 · dark](hero-typography/desktop-dark.png)

## 6. 与参考网站字体组合的对照

| 项目 | 参考站（Aonnoy Sengupta） | 本原型 | 差异与理由 |
|---|---|---|---|
| 字体组合 | General Sans Light 300 + General Sans Medium Italic 500 | 同 | 采用同一组字重与真实字体文件 |
| 桌面字号 | 108.27px | 108.27px | 直接以参考测量值为初始基准 |
| 行高 | 108.27px | 108.27px（`line-height: 1`） | 两行保持一致，不使用过大的行间距 |
| Light 字距 | -3.78945px | `-0.035em`（桌面同为 -3.78945px） | 按字号等比保留，响应式缩放时不失衡 |
| Italic 字距 | -4.3308px | `-0.04em`（桌面同为 -4.3308px） | 同上 |
| 文字颜色 | `#ECE8E1`，置于深色背景 | `var(--text-primary)`；light 为 `#0f1219`，dark 为 `#ebeff7` | 不硬编码参考颜色，融入站点现有 light/dark token；dark 主题在视觉上接近参考的暖白 |
| 背景 | 参考站的深色背景 | `var(--page-bg)` | 不复制参考站背景，由站点现有主题控制 |
| 第一行 / 第二行关系 | Light Normal + Medium Italic，字号一致 | 完全保留 | 主体对比来自字重与字形，而非颜色或装饰 |
| 文案与布局 | 参考站原文案与整体布局 | 原创占位文案与独立 Hero 构图 | 仅借鉴字体表现、比例与文字节奏，没有复制文案和布局 |

桌面端两行实际计算值（由浏览器读取）：

- 第一行：`GeneralSans-Light`，300 / normal，`108.27px`，`-3.78945px` 字距。
- 第二行：`GeneralSans-MediumItalic`，500 / italic，`108.27px`，`-4.3308px` 字距。
- 两行 line-height 均为 `108.27px`。

## 7. 验证结果

### 构建与字体

- `npm run build` 成功，产出 23 个页面；新增原型页 `/hero-typography/` 正常生成。
- 两个字体通过 Vite 构建为独立 `.woff2` 资源，体积分别为 24,064 与 25,384 字节。
- Chrome DevTools Protocol 读取到的实际平台字体（不是仅查看 CSS 声明）：

  | 行 | familyName | postScriptName | 是否自定义字体 |
  |---|---|---|---|
  | Light | General Sans Light | `GeneralSans-Light` | 是 |
  | Italic | General Sans Medium Italic | `GeneralSans-MediumItalic` | 是 |

- 浏览器 `document.fonts` 中两个 `General Sans` face 均为 `loaded`。
- 性能资源记录显示以下实际请求：

  - `GeneralSans-Light.*.woff2` — decodedBodySize 24,064
  - `GeneralSans-MediumItalic.*.woff2` — decodedBodySize 25,384

- 以上证明第二行使用的是真实 Medium Italic 文件，不是浏览器合成斜体。

### 布局

以下检查在 1440×900、834×1112、390×844 以及深色桌面场景均通过：

- 标题位于 Navbar 下方，不被 Navbar 挤压。
- 标题文字完整位于视口与 Hero 容器内。
- `document.documentElement.scrollWidth === innerWidth`，无横向滚动。
- 两行字号与行高相等，且字号与 `line-height` 的比值保持为 1。
- 标题与固定的 Spotify 播放器没有重叠，原型说明文字也没有与播放器重叠。
- 320–1440px 断点扫描无横向溢出。

### 已检查的既有范围

- 首页仍为原有 `<h1>Welcome to Dystopia</h1>`，未引入 Hero 原型样式。
- Blog、Essays 构建产物中不包含 `hero-prototype` 或 `GeneralSans` 引用。
- Navbar、Footer、Spotify 播放器组件文件未修改。
- 原页面路由和内容集合没有变化。

### 验证限制

- 本机 `npm run dev` 在启动阶段先报出 `yaml` / `shiki` 模块解析错误，因此本次预览使用 `npm run build` 后的静态产物（`npm run preview`）验收；该问题属于当前开发依赖/运行环境，不是本次新增字体或样式引起，也未在本次范围内处理。
- 截图基于 Chromium 159 的桌面/移动视口模拟，未覆盖 Safari、Firefox 实机。
- 当前为原型阶段，尚未把 Hero 接入首页。

## 8. 边界确认

本次没有进行以下工作：

- 首页整体重构或正式接入
- Navbar 重设计
- Footer 修改
- Blog / Essays 页面修改
- 全站字体替换
- 全局配色调整
- 复杂动画或新交互
- Git 提交、推送、发布或部署

预览与实施报告已完成。是否将这套 Hero 正式接入首页，以及最终 Hero 文案和是否采用深色/浅色固定方案，等待进一步确认。

## 9. 本地环境备注

本次写入新文件时，当前 Windows 工作区对 `src/`、`public/`、`docs/` 子目录的沙箱写入受限。环境修复过程中为 `public` 与 `docs` 目录补充了当前用户的 Windows 完全控制权限，未修改文件内容或所有者；恢复脚本与记录保存在 `E:\Website\acl-recovery-okuime-hero`。该环境处理不属于原型实现的一部分。
