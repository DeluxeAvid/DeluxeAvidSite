import { getCollection, type CollectionEntry } from "astro:content";

export type CollectionName = "blog" | "essays";

/** A published entry together with the collection it came from. */
export type EntryRef =
	| { collection: "blog"; entry: CollectionEntry<"blog"> }
	| { collection: "essays"; entry: CollectionEntry<"essays"> };

/** Entries that are safe to publish; drafts never leave the repository. */
export async function getPublished<C extends CollectionName>(collection: C) {
	const entries = await getCollection(collection);

	return entries.filter((entry) => !entry.data.draft);
}

/** Every published entry across all article collections. */
export async function getPublishedEntries(): Promise<EntryRef[]> {
	const [blog, essays] = await Promise.all([
		getPublished("blog"),
		getPublished("essays"),
	]);

	return [
		...blog.map((entry) => ({ collection: "blog" as const, entry })),
		...essays.map((entry) => ({ collection: "essays" as const, entry })),
	];
}

/** Newest first, without mutating the input array. */
export function byNewest<T extends { data: { pubDate: Date } }>(
	entries: T[],
): T[] {
	return [...entries].sort(
		(a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf(),
	);
}

/** Newest first for `EntryRef` values. */
export function byNewestRef(entries: EntryRef[]): EntryRef[] {
	return [...entries].sort(
		(a, b) => b.entry.data.pubDate.valueOf() - a.entry.data.pubDate.valueOf(),
	);
}
