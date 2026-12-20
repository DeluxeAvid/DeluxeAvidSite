# Homepage Hero · Asymmetric Overlay 升级报告

日期：2026-12-21

范围：仅首页 Home Hero。Navbar、intro、Latest、Closing Visual、Footer、Spotify Player 均未修改。

> 说明：本轮开始前，工作区已包含上一轮 Hero Typography 整合的未提交改动（例如先前已有的 `HomeHero.astro`、`HeroTitle.astro`、`index.astro` 等）。本轮只修改 [HomeHero.astro](../src/components/HomeHero.astro)，并新增本报告与 `docs/hero-marquee/` 下的检查产物；没有改动上一轮的其他文件。

## 1. 修改文件清单

| 类型 | 路径 | 说明 |
|---|---|---|
| 修改 | [src/components/HomeHero.astro](../src/components/HomeHero.astro) | 新增编号图片读取、CSS 图片 Marquee、Asymmetric Overlay 图层、移动端参数与 reduced-motion 处理 |
| 新增 | [docs/hero-marquee-report.md](hero-marquee-report.md) | 本报告 |
| 新增 | [docs/hero-marquee/](hero-marquee/) | 桌面端、移动端、暗色与 reduced-motion 检查截图 |
| 新增 | [docs/hero-marquee/verification.json](hero-marquee/verification.json) | 本次检查的关键测量数据 |

没有修改以下文件：

- [src/components/HeroTitle.astro](../src/components/HeroTitle.astro)（字号、字体、字重、斜体、行高、字距、分行规则全部保留）
- [src/pages/index.astro](../src/pages/index.astro)
- [src/styles/global.css](../src/styles/global.css)
- [src/components/Header.astro](../src/components/Header.astro)
- [src/components/Footer.astro](../src/components/Footer.astro)
- [src/components/music-player/MusicPlayer.astro](../src/components/music-player/MusicPlayer.astro)
- 其他首页 Section 及其样式

没有新增依赖。`sharp` 已在项目的 `dependencies` 中，仅用于构建时读取图片宽高。

## 2. 主要实现说明

### 2.1 按编号读取图片

- 构建时从 `public/images/hero-marquee/` 读取图片，支持 `avif / jpg / jpeg / png / webp`。
- 按文件名自然排序，对应 `1.webp` → `13.webp` 的顺序；非图片文件会被忽略。
- 使用 `sharp` 读取每张图片的显示宽高，并写入 `<img>` 的 `width` / `height`，同时按原始比例设置 slide 的 `aspect-ratio`。
- 未对源图片重新编码或裁剪。图片高度统一、宽度由各自比例决定，因此不同图片可以拥有不同宽度且不拉伸。

### 2.2 图片从左向右、无缝无限循环

- 轨道内渲染两份完全相同的图片序列，共 `13 × 2 = 26` 个 slide。
- 每个 slide 通过 `margin-right` 携带统一的 trailing gap；两份副本的宽度完全相同，因此轨道总宽恰好是副本宽度的两倍。
- 使用 CSS Animation，将轨道从 `translate3d(-50%, 0, 0)` 移动到 `translate3d(0, 0, 0)`。位移在时间上递增，视觉方向为从左向右。
- `linear infinite`，桌面端 `80s`，移动端 `60s`。两份副本使用同一批 URL，浏览器只需下载每个 URL 一次。
- 不使用传统 Carousel 的切页、指示点、拖拽或 JS；Hero 内没有新增客户端脚本。

### 2.3 Asymmetric Overlay 构图

- 标题从原先的垂直居中改为**左上**，并且只在 Hero 内排版；基础字号变量仍保持 `clamp(2.75rem, 6.65vw, 108.27px)` 不变。
- 图片轨道作为独立的通栏视觉带位于标题之后，通过负的 `margin-top` 向上进入标题最后一行区域，形成局部叠压，而不是把图片当作普通背景铺满整个标题。
- 层级关系：
  - 图片与遮罩：`z-index: 1`
  - 标题层：`z-index: 2`
  - 标题永远在图片之上
- 图片带顶部加入与页面底色一致的渐隐遮罩（`--hero-band-fade`），按当前 light / dark 主题变量计算，在保留图片可见性的同时保证标题叠压区域的对比度。
- 图片带为 100% 通栏、无圆角、统一间距；图片之间是明确的独立画面，不是 background 填充。
- 为保持原 Typography 的可用内容宽度，标题容器的 `max-width` 将左右 gutter 计算在内（`calc(96rem + var(--hero-gutter) * 2)`），因此宽屏下标题的换行行为与升级前一致。

### 2.4 响应式参数

| 参数 | 桌面端 | `<= 720px` |
|---|---|---|
| 标题字号 | `clamp(2.75rem, 6.65vw, 108.27px)`（未改） | 同左（未单独缩小） |
| 图片带高度 | `clamp(19rem, 30vw, 27rem)` | `clamp(13rem, 38svh, 20rem)` |
| 标题与图片带的叠压 | `0.7 × --hero-size` | `0.5 × --hero-size` |
| 图片带顶部渐隐高度 | `1.25 × --hero-size` | 同比例 |
| 图片间距 | `clamp(0.75rem, 1.5vw, 1.25rem)` | `0.65rem` |
| 动画时长 | `80s` | `60s` |
| Hero 上下留白 | `clamp(2.5rem, 5.5svh, 4rem)` / `clamp(2.5rem, 6svh, 4.5rem)` | `2rem` / `2.5rem` |

移动端同时获得：更矮的图片带、更少的首屏可见图片数量、更小的叠压量，以及为小屏单独设置的动画时长。图片带高度使用 `svh`，避免移动浏览器地址栏变化造成的跳动。

### 2.5 加载性能与可访问性

- 每个副本的前 4 张使用 `loading="eager"`，其余使用 `loading="lazy"`；所有 Marquee 图片设置 `fetchpriority="low"`、`decoding="async"`。
- 两份副本共用 URL，不会产生额外的图片下载请求。
- 写入 `width` / `height` 与 `aspect-ratio`，避免图片加载前后的布局跳动。
- Marquee 容器标记 `aria-hidden="true"`，图片 `alt=""`；标题仍为页面唯一 `<h1>`，主要信息由标题承担。
- `prefers-reduced-motion: reduce` 时：
  - 动画变为 `none`，轨道 `transform: none`；
  - 隐藏重复副本，只保留静态图片带；
  - 取消 `will-change`。
- 没有新增依赖、没有客户端动画库、没有 JavaScript 驱动 Marquee。

### 2.6 性能边界

图片源文件仍位于 `public/`，并保持用户提供的原始 WebP 文件不变，因此本次没有加入自动生成多尺寸 `srcset` 的管线。当前实现通过 `eager/lazy`、共享 URL、尺寸预留和低优先级标记控制加载；如果后续需要进一步降低移动端图片流量，推荐下一步把 Hero 图片纳入 Astro 的 `src/assets` 图片管线或预生成响应式 WebP 尺寸。实际懒加载请求数量会受浏览器视口/网络启发式与缓存影响，不保证在所有环境下只请求固定张数。

## 3. 检查结果

### 3.1 构建与功能

- `npm run build` 成功，生成 23 个页面。
- Hero 内检查到的图片顺序为 `1 → 13`，随后重复 `1 → 13`。
- 26 个 slide、13 张唯一图片；两份副本宽度一致、间距一致、首尾衔接几何检查通过。
- 标题仍为唯一 `<h1>`；首页 Section 顺序保持 `home-hero > intro > latest > home-closing`。
- Header 保留，导航链接为 6 个；intro、latest、home-closing 均存在。
- 320–2560px 各测试视口均无横向溢出。
- 无客户端 Hero 脚本被输出到页面。

### 3.2 桌面端测量

| 视口 | Hero 高度 | 标题字号 | 视觉行数（Light / Italic） | 图片带高度 | 可见图片数 | 动画时长 |
|---|---:|---:|---:|---:|---:|---:|
| 1440×900 | 660px | 95.76px | 1 / 1 | 432px | 5 | 80s |
| 1680×1000 | 687.75px | 108.27px | 1 / 1 | 432px | 6 | 80s |
| 1920×1000 | 687.75px | 108.27px | 1 / 1 | 432px | 7 | 80s |
| 2560×1000 | 687.75px | 108.27px | 1 / 1 | 432px | 9 | 80s |
| 1280×800 | 586.67px | 85.12px | 1 / 1 | 384px | 5 | 80s |
| 1024×768 | 484.03px | 68.096px | 1 / 1 | 307.19px | 5 | 80s |

1440px 下标题计算样式（保持原设计）：

- `font-family`: `"General Sans", "GS Fallback", Arial, sans-serif`
- Light 行：`font-size: 95.76px`、`font-weight: 300`、`font-style: normal`
- Italic 行：`font-size: 95.76px`、`font-weight: 500`、`font-style: italic`
- `line-height`: `95.76px`
- 两行均为 `text-wrap: balance`

### 3.3 移动端测量

| 视口 | Hero 高度 | 标题字号 | 视觉行数（Light / Italic） | 图片带高度 | 可见图片数 | 动画时长 |
|---|---:|---:|---:|---:|---:|---:|
| 834×1112（平板） | 504px | 55.461px | 1 / 1 | 304px | 4 | 80s |
| 768×1000（平板） | 485.41px | 51.072px | 1 / 1 | 304px | 4 | 80s |
| 720×844 | 463.81px | 47.88px | 1 / 1 | 320px | 4 | 60s |
| 640×844 | 502px | 44px | 1 / 2 | 320px | 4 | 60s |
| 390×844 | 502px | 44px | 1 / 2 | 320px | 2 | 60s |
| 360×844 | 546px | 44px | 1 / 3 | 320px | 2 | 60s |
| 320×844 | 590px | 44px | 2 / 3 | 320px | 2 | 60s |

移动端标题仍然保持 44px 下限，并继续由原 `HeroTitle` 规则自然折行；例如 390px 下标题为 3 行、320px 下为 5 行，未被压小或裁切。

### 3.4 暗色与 reduced-motion

- 暗色主题：标题颜色切换为 `rgb(235, 239, 247)`，图片带顶部遮罩使用暗色页面底色 `#171a21`，没有出现白色雾条或对比度突变。
- `prefers-reduced-motion: reduce`：动画名称为 `none`、`transform: none`，重复副本隐藏，图片带保持静态展示。
- 动画方向与循环：通过暂停在 0s / 10s / 30s / 60s 分别读取 transform，位移从 `-3977.81px` 递增到 `-3480.59px`、`-2486.13px`、`-994.45px`，确认图片从左向右移动；循环连接点与副本宽度几何检查一致。

### 3.5 截图

![桌面端 1440×900](hero-marquee/desktop-1440.png)

![桌面端 1440×900 · 动画中段](hero-marquee/desktop-1440-phase-30s.png)

![桌面端 1920×1000](hero-marquee/desktop-1920.png)

![平板 834×1112](hero-marquee/tablet-834.png)

![移动端 390×844](hero-marquee/mobile-390.png)

![移动端 320×844](hero-marquee/mobile-320.png)

![暗色主题 1440×900](hero-marquee/desktop-dark.png)

![reduced-motion 1440×900](hero-marquee/reduced-motion.png)

## 4. 验证限制

- 截图与测量来自 Chrome 159 headless（本地 preview），未覆盖 Safari、Firefox 或真实移动设备。
- 未在真实慢速网络下测量完整的 LCP / 图片流量；懒加载请求数量受浏览器启发式与缓存影响。
- 图片仍为用户提供的原始 WebP 尺寸，没有自动多尺寸 `srcset` 优化。
- 未执行 Git commit、push、发布或部署。
