
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Fields shared by every article collection. Keeping them in one place means a
// new collection (notes, projects, …) only has to add its own extras.
const basePost = z.object({
	title: z.string(),
	description: z.string(),
	// Transform string to Date object
	pubDate: z.coerce.date(),
	updatedDate: z.coerce.date().optional(),
	// Drafts are excluded from listings, feeds and the sitemap.
	draft: z.boolean().default(false),
	// Primary writing language; falls back to the site default (Traditional Chinese).
	lang: z.enum(["zh-Hant", "zh-Hans", "ja", "en"]).default("zh-Hant"),
});

const blog = defineCollection({
	// Load Markdown and MDX files in the `src/content/blog/` directory.
	loader: glob({ base: './src/content/blog', pattern: '**/*.{md,mdx}' }),
	// Type-check frontmatter using a schema
	schema: ({ image }) => basePost.extend({ heroImage: z.optional(image()) }),
});

const essays = defineCollection({
	// Load Markdown and MDX files in the `src/content/essays/` directory.
	loader: glob({ base: './src/content/essays', pattern: '**/*.{md,mdx}' }),
	schema: ({ image }) => basePost.extend({ heroImage: z.optional(image()) }),
});

export const collections = { blog, essays };
