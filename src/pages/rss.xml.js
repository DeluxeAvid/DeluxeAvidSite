import rss from "@astrojs/rss";
import { SITE_DESCRIPTION, SITE_TITLE } from "../consts";
import { withBase } from "../lib/url";
import { getPublished } from "../lib/content";

export async function GET(context) {
  const posts = await getPublished("blog");
  const essays = await getPublished("essays");

  const items = [
    ...posts.map((post) => ({
      ...post.data,
      link: withBase(`/blog/${post.id}`),
    })),
    ...essays.map((essay) => ({
      ...essay.data,
      link: withBase(`/essays/${essay.id}`),
    })),
  ].sort((a, b) => b.pubDate.getTime() - a.pubDate.getTime());

  return rss({
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    site: new URL(`${withBase("/")}/`, context.site).toString(),
    customData: "<language>zh-TW</language>",
    items,
  });
}
