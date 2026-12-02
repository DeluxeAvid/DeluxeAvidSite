
function getText(node) {
  if (!node) return "";

  if (node.type === "text") {
    return node.value ?? "";
  }

  if (Array.isArray(node.children)) {
    return node.children.map(getText).join("");
  }

  return "";
}

export default {
  name: "youtube-embed",

  mdxJsxFlowElement(node) {
    if (node.name !== "div") return;

    const children = node.children ?? [];

    const labelNode = children.find(
      (child) =>
        child.type === "mdxJsxTextElement" &&
        child.name === "span"
    );

    const anchorNode = children.find(
      (child) =>
        child.type === "mdxJsxTextElement" &&
        child.name === "a"
    );

    const href = anchorNode?.attributes?.find(
      (attr) =>
        attr.type === "mdxJsxAttribute" &&
        attr.name === "href"
    )?.value;

    const title = getText(labelNode).trim();

    if (title !== "Youtube:" || typeof href !== "string") {
      return;
    }

    let url;

    try {
      url = new URL(href);
    } catch {
      return;
    }

    if (
      url.hostname !== "www.youtube.com" &&
      url.hostname !== "youtube.com"
    ) {
      return;
    }

    if (url.pathname !== "/watch") return;

    const videoId = url.searchParams.get("v");

    if (!videoId || !/^[\w-]+$/.test(videoId)) {
      return;
    }

    return {
      type: "mdxJsxFlowElement",
      name: "VideoEmbed",
      attributes: [
        {
          type: "mdxJsxAttribute",
          name: "id",
          value: videoId,
        },
        {
          type: "mdxJsxAttribute",
          name: "title",
          value: title,
        },
      ],
      children: [],
    };
  },
};
