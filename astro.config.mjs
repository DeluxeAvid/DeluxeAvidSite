// @ts-check

import mdx from "@astrojs/mdx";
import sitemap from "@astrojs/sitemap";
import { defineConfig, fontProviders } from "astro/config";
import { satteri } from "@astrojs/markdown-satteri";
import { defineHastPlugin } from "satteri";
import remarkYoutubeEmbed from "./src/lib/remark-youtube-embed.mjs";

const externalLinks = defineHastPlugin({
  name: "external-links",
  element: {
    filter: ["a"],
    visit(node, ctx) {
      const href = node.properties?.href;

      if (typeof href === "string" && /^https?:\/\//i.test(href)) {
        const url = new URL(href);

        if (url.origin !== "https://deluxeavid.github.io") {
          ctx.setProperty(node, "target", "_blank");
          ctx.setProperty(node, "rel", "noopener noreferrer");
        }
      }
    },
  },
});

// https://astro.build/config
export default defineConfig({
  site: 'https://deluxeavid.github.io',
  base: process.env.NODE_ENV === 'development' ? '/' : '/DeluxeAvidSite',
  markdown: {
    processor: satteri({
      mdastPlugins: [remarkYoutubeEmbed],
      hastPlugins: [externalLinks],
  }),
  },
  integrations: [mdx({ extendMarkdownConfig: true }), sitemap()],
  // Astro's environments load these CJS helpers through Vite's module runner;
  // pre-bundle them so content sync and builds work with Vite 8.
  vite: {
    optimizeDeps: {
      include: ['yaml', 'picomatch'],
    },
    environments: {
      astro: {
        optimizeDeps: {
          include: ['yaml', 'picomatch'],
        },
      },
    },
  },
  fonts: [
    {
      provider: fontProviders.local(),
      name: "Atkinson",
      cssVariable: "--font-atkinson",
      // `fallbacks` are appended before the generic family, so Chinese glyphs
      // resolve to a concrete CJK face instead of whatever the OS happens to pick.
      fallbacks: [
        "system-ui",
        "PingFang TC",
        "Hiragino Sans TC",
        "Microsoft JhengHei",
        "Noto Sans TC",
        "sans-serif",
      ],
      options: {
        variants: [
          {
            src: ["./src/assets/fonts/atkinson-regular.woff"],
            weight: 400,
            style: "normal",
            display: "swap",
          },
          {
            src: ["./src/assets/fonts/atkinson-bold.woff"],
            weight: 700,
            style: "normal",
            display: "swap",
          },
        ],
      },
    },
  ],
});
