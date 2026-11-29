// Global site data. Import from here instead of hard-coding strings in pages,
// so navigation, metadata and the home page stay in sync.

export const SITE_TITLE = "Okuime's Home";
export const SITE_DESCRIPTION = "Welcome to Dystopia";
export const SITE_AUTHOR = "Okuime";

export interface NavItem {
	href: string;
	label: string;
	/** Shown on the home page as a section card. Omit for plain nav entries. */
	description?: string;
}

export const NAV_ITEMS: NavItem[] = [
	{ href: "/", label: "首頁" },
	{
		href: "/blog",
		label: "博客",
		description: "遊戲評論、體驗與各類正式文章。",
	},
	{
		href: "/essays",
		label: "隨筆",
		description: "日常觀察、生活記錄與較短的思考。",
	},
	{
		href: "/showcase",
		label: "展示",
		description: "收藏、作品與資料的整理。",
	},
	{
		href: "/projects",
		label: "專題",
		description: "長期企劃、研究與持續跟進的內容。",
	},
	{
		href: "/about",
		label: "關於",
		description: "關於這個站與寫它的人。",
	},
];

export interface SocialLink {
	href: string;
	label: string;
	icon: "github" | "rss";
}

export const SOCIAL_LINKS: SocialLink[] = [
	{
		href: "https://github.com/DeluxeAvid",
		label: "GitHub",
		icon: "github",
	},
	{
		href: "/rss.xml",
		label: "RSS",
		icon: "rss",
	},
];
