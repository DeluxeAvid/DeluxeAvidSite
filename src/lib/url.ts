/**
 * URL helpers that respect the `base` configured in astro.config.mjs.
 *
 * `import.meta.env.BASE_URL` is `/DeluxeAvidSite` in production and `/` in
 * development. Concatenating it directly with a path produces
 * `/DeluxeAvidSiteshowcase/...`, so every internal link and asset reference
 * should go through `withBase`.
 */
const BASE = import.meta.env.BASE_URL.replace(/\/+$/, "");

/** Prefix an absolute site path (e.g. `/blog`) with the configured base. */
export function withBase(path = "/"): string {
	const normalized = path.startsWith("/") ? path : `/${path}`;

	return `${BASE}${normalized.replace(/\/+$/, "")}` || "/";
}

/** True when `href` is the current page or one of its ancestors. */
export function isActivePath(currentPath: string, href: string): boolean {
	const current = trim(currentPath);
	const target = trim(href);

	if (!target) {
		return false;
	}

	if (current === target) {
		return true;
	}

	// The site root is only active on the root itself.
	return target !== trim(withBase("/")) && current.startsWith(`${target}/`);
}

function trim(path: string): string {
	const value = path.replace(/\/+$/, "");

	return value === "" ? "/" : value;
}
