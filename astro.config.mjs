// @ts-check

import mdx from "@astrojs/mdx";
import sitemap from "@astrojs/sitemap";
import { defineConfig, fontProviders } from "astro/config";

// https://astro.build/config
export default defineConfig({
  site: 'https://deluxeavid.github.io',
  base: import.meta.env.DEV ? '/' : '/DeluxeAvidSite',
  integrations: [mdx(), sitemap()],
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
