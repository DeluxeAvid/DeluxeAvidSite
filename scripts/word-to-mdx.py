from pathlib import Path
import argparse
import json
import unicodedata
import re
import shutil
from datetime import datetime
from pypinyin import lazy_pinyin

from docx import Document
from lxml import etree
from docx.oxml.ns import qn
from docx.text.run import Run
from docx.text.paragraph import Paragraph
from docx.shared import Length

# 轉換文章的預設行距；DOCX 未指定行距時採用。
DEFAULT_LINE_HEIGHT = 1.5


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert a Word document into Markdown."
    )
    parser.add_argument("input", type=Path, help="Source .docx file")
    parser.add_argument("--date", required=True, help="Publication date (YYYY-MM-DD)")
    parser.add_argument("--description", required=True, help="Article description")
    parser.add_argument(
        "--hero-image",
        help="Optional hero image filename located beside the source .docx file",
    )
    parser.add_argument(
        "--text-replace",
        action="append",
        default=[],
        metavar="OLD=NEW",
        help="Replace a literal phrase across runs, e.g. Peterburg=Petersburg",
    )
    parser.add_argument(
        "--font-override",
        action="append",
        default=[],
        metavar="SOURCE=TARGET",
        help="Override a DOCX font family, e.g. 黑体=宋体 (may be repeated)",
    )
    return parser.parse_args()


def apply_text_fixes(paragraph, fixes):
    """在段落層級做跨 Run 的字串替換；替換字沿用第一個 Run 的格式。"""
    if not fixes:
        return

    runs = list(paragraph.runs)
    texts = [run.text or "" for run in runs]

    for old, new in fixes:
        if not old:
            continue

        joined = "".join(texts)
        index = joined.find(old)

        while index >= 0:
            start, end = index, index + len(old)
            position = 0
            placed = False

            for i, value in enumerate(texts):
                run_start = position
                run_end = position + len(value)
                position = run_end

                if run_end <= start or run_start >= end:
                    continue

                lo = max(start, run_start) - run_start
                hi = min(end, run_end) - run_start

                if not placed:
                    texts[i] = value[:lo] + new + value[hi:]
                    placed = True
                else:
                    texts[i] = value[:lo] + value[hi:]

            joined = "".join(texts)
            index = joined.find(old, index + len(new))

    for run, value in zip(runs, texts):
        if (run.text or "") != value:
            run.text = value


def escape_markdown(text):
    return re.sub(r"([\\`_{}\[\]])", r"\\\1", text)


def merge_adjacent_bold(text):
    """把 **A****B** 合并成 **AB**。"""
    pattern = re.compile(r"\*\*([^*]+)\*\*\*\*([^*]+)\*\*")
    previous = None
    while previous != text:
        previous = text
        text = pattern.sub(r"**\1\2**", text)
    return text


# 同一款字體在不同瀏覽器/語言環境下可能只認得中文名或英文名，兩種都輸出。
FONT_ALIASES = {
    "宋体": "宋体, SimSun, serif",
    "新宋体": "新宋体, NSimSun, serif",
    "黑体": "黑体, SimHei, sans-serif",
    "微软雅黑": "微软雅黑, Microsoft YaHei, sans-serif",
    "楷体": "楷体, KaiTi, serif",
    "仿宋": "仿宋, FangSong, serif",
    "simsun": "宋体, SimSun, serif",
    "nsimsun": "新宋体, NSimSun, serif",
    "simhei": "黑体, SimHei, sans-serif",
    "microsoft yahei": "微软雅黑, Microsoft YaHei, sans-serif",
    "kaiti": "楷体, KaiTi, serif",
    "fangsong": "仿宋, FangSong, serif",
}

# 這些字體不輸出 font-family，改用站台預設字體。
OMITTED_DOCX_FONTS = {
    "等线",
    "等線",
    "dengxian",
    "等线 light",
    "等線 light",
    "dengxian light",
}


def get_run_font_names(run, paragraph=None, font_overrides=None):
    """依 Word 的 Run、字元樣式、段落樣式和文件預設值讀取字體。"""
    fonts = {"ascii": None, "hAnsi": None, "eastAsia": None}
    hint = {"value": None}

    def inherit_fonts(r_pr):
        r_fonts = r_pr.rFonts if r_pr is not None else None
        if r_fonts is None:
            return
        for key in fonts:
            value = r_fonts.get(qn(f"w:{key}"))
            if fonts[key] is None and value:
                fonts[key] = value
        if hint["value"] is None:
            value = r_fonts.get(qn("w:hint"))
            if value:
                hint["value"] = value

    inherit_fonts(run._element.rPr)
    style = run.style
    while style is not None and any(value is None for value in fonts.values()):
        inherit_fonts(style._element.rPr)
        style = style.base_style

    style = paragraph.style if paragraph is not None else None
    while style is not None and any(value is None for value in fonts.values()):
        inherit_fonts(style._element.rPr)
        style = style.base_style

    defaults = run.part.document.styles.element.xpath(
        ".//w:docDefaults/w:rPrDefault/w:rPr"
    )
    if defaults and any(value is None for value in fonts.values()):
        inherit_fonts(defaults[0])

    def normalize_font(font_name):
        if not font_name:
            return None

        font_name = font_name.strip()
        normalized = font_name.casefold()
        if font_overrides and normalized in font_overrides:
            font_name = font_overrides[normalized]
            normalized = font_name.casefold()
        if normalized in OMITTED_DOCX_FONTS:
            return None

        alias = FONT_ALIASES.get(normalized)

        if alias:
            return alias

        return font_name.strip()

    return (
        normalize_font(fonts["ascii"]),
        normalize_font(fonts["hAnsi"]),
        normalize_font(fonts["eastAsia"]),
        hint["value"] or "default",
    )


# Word 依 run 的 w:hint 決定「寬度模糊」的標點要用東亞或西文字體。
AMBIGUOUS_CJK_PUNCTUATION = set("·“”‘’…—–～・")


def get_character_font(character, font_names):
    """依照字元類型選擇 Word 為該 Run 指定的字體。"""
    ascii_font, hansi_font, east_asia_font, hint = font_names

    if unicodedata.east_asian_width(character) in ("W", "F"):
        return east_asia_font

    if ord(character) < 128:
        return ascii_font or hansi_font

    if east_asia_font and hint == "eastAsia" and character in AMBIGUOUS_CJK_PUNCTUATION:
        return east_asia_font

    return hansi_font or ascii_font


def get_run_color_rgb(run):
    """讀取 Run 的顏色；主題色沒有 rgb，需回退到 w:color/@w:val。"""
    color = run.font.color

    if color is not None and color.rgb is not None:
        return str(color.rgb).upper()

    r_pr = run._element.rPr

    if r_pr is None:
        return None

    node = r_pr.find(qn("w:color"))

    if node is None:
        return None

    value = node.get(qn("w:val"))

    if not value or value.lower() == "auto":
        return None

    return value.upper()


def format_text(text, run, paragraph=None, font_overrides=None):
    if not text:
        return text

    # 1. 先把前后空白拆出来（含半角/全角空格、tab）
    stripped = text.strip()
    if not stripped:
        return text

    leading = text[: len(text) - len(text.lstrip())]
    trailing = text[len(text.rstrip()) :]

    # 2. 讀取 Word Run 的字體設定，並按字體分組。
    font_names = get_run_font_names(run, paragraph, font_overrides)
    segments = []

    for character in stripped:
        font_name = get_character_font(character, font_names)

        if segments and segments[-1][0] == font_name:
            segments[-1][1] += character
        else:
            segments.append([font_name, character])

    # 3. 讀取原有的字體顏色；主題色（themeColor）沒有 rgb，改用 w:val。
    color = None
    rgb = get_run_color_rgb(run)

    if rgb and rgb != "000000":
        color = f"#{rgb}"

    # 4. 段落主字號以外的 run，單獨標註字號，避免混排段落失去大小。
    base_size = get_paragraph_font_size(paragraph) if paragraph is not None else None
    run_size = get_effective_run_size(run, paragraph) if paragraph is not None else None

    size_style = None

    if (
        run_size is not None
        and base_size is not None
        and abs(run_size - base_size) > 0.01
    ):
        size_style = f'fontSize: "{run_size:g}pt"'

    # 5. 對每個字體區段分別套用字體、顏色及字號。
    formatted_segments = []

    for font_name, segment in segments:
        body = escape_markdown(segment)

        style_parts = []
        if font_name:
            style_parts.append(
                f"fontFamily: {json.dumps(font_name, ensure_ascii=False)}"
            )
        if color:
            style_parts.append(f'color: "{color}"')
        if size_style:
            style_parts.append(size_style)

        if style_parts:
            style = ", ".join(style_parts)
            body = f"<span style={{{{ {style} }}}}>{body}</span>"

        formatted_segments.append(body)

    body = "".join(formatted_segments)

    # 使用 HTML 標籤表達 Run 格式，避免 Markdown 標記跨 Run 拼接失配。
    # 粗體、斜體等旗標可能定義在字元樣式或段落樣式上，需沿樣式鏈解析。
    if is_font_flag(run, paragraph, "italic"):
        body = f"<em>{body}</em>"

    if is_font_flag(run, paragraph, "bold"):
        body = f"<strong>{body}</strong>"

    if is_font_flag(run, paragraph, "underline"):
        body = f"<u>{body}</u>"

    if is_font_flag(run, paragraph, "strike"):
        body = f"<del>{body}</del>"

    if is_font_flag(run, paragraph, "superscript"):
        body = f"<sup>{body}</sup>"

    if is_font_flag(run, paragraph, "subscript"):
        body = f"<sub>{body}</sub>"

    # 6. 空白原樣拼回標記外面
    return leading + body + trailing


def get_effective_run_size(run, paragraph):
    """讀取 Run、字元樣式、段落樣式及文件預設值中的字號（點）。"""
    size = run.font.size
    style = run.style
    while size is None and style is not None:
        size = style.font.size
        style = style.base_style
    style = paragraph.style
    while size is None and style is not None:
        size = style.font.size
        style = style.base_style
    if size is None:
        defaults = paragraph.part.document.styles.element.xpath(
            ".//w:docDefaults/w:rPrDefault/w:rPr/w:sz"
        )
        if defaults:
            half_points = defaults[0].get(qn("w:val"))
            if half_points:
                return int(half_points) / 2
    return float(size.pt) if size is not None else None


def get_paragraph_font_size(paragraph):
    """取段落中最常見的有效字號，作為段落層級的字號。"""
    sizes = []

    for run in paragraph.runs:
        if not run.text.strip():
            continue

        size = get_effective_run_size(run, paragraph)

        if size is not None:
            sizes.append(round(size, 2))

    if not sizes:
        return None

    counts = {}

    for size in sizes:
        counts[size] = counts.get(size, 0) + 1

    return max(counts, key=counts.get)


def get_paragraph_mark_size(paragraph):
    """段落標記 (w:pPr/w:rPr/w:sz) 的字號，Word 用它決定空行高度與字元縮排。"""
    pPr = paragraph._p.pPr

    if pPr is None:
        return None

    r_pr = pPr.find(qn("w:rPr"))

    if r_pr is None:
        return None

    node = r_pr.find(qn("w:sz"))

    if node is None:
        return None

    value = node.get(qn("w:val"))

    if not value:
        return None

    try:
        return int(value) / 2
    except ValueError:
        return None


def get_document_default_size(paragraph):
    defaults = paragraph.part.document.styles.element.xpath(
        ".//w:docDefaults/w:rPrDefault/w:rPr/w:sz"
    )

    if defaults:
        value = defaults[0].get(qn("w:val"))

        if value:
            try:
                return int(value) / 2
            except ValueError:
                return None

    return None


def get_first_line_indent_pt(paragraph, base_size=None):
    """首行縮排換算成絕對點數；firstLineChars 以段落標記字號為準。"""
    pPr = paragraph._p.pPr
    ind = pPr.find(qn("w:ind")) if pPr is not None else None

    if ind is not None:
        first_line = ind.get(qn("w:firstLine"))

        if first_line:
            try:
                value = int(first_line) / 20
            except ValueError:
                value = 0

            if value > 0:
                return value

        chars = get_first_line_chars(paragraph)

        if chars:
            size = get_paragraph_mark_size(paragraph) or base_size

            if size:
                return chars * size

        return None

    _, first_line_indent, _ = get_effective_paragraph_format(paragraph)

    if first_line_indent is not None and first_line_indent.pt > 0:
        return first_line_indent.pt

    return None


def get_effective_font_flag(run, paragraph, attribute):
    """沿 Run → 字元樣式 → 段落樣式解析 bold/italic 等三態旗標。"""
    value = getattr(run.font, attribute, None)

    if value is not None:
        return bool(value)

    styles = [run.style]

    if paragraph is not None:
        styles.append(paragraph.style)

    for style in styles:
        while style is not None:
            value = getattr(style.font, attribute, None)

            if value is not None:
                return bool(value)

            style = style.base_style

    return False


def is_font_flag(run, paragraph, attribute):
    if paragraph is None:
        return bool(getattr(run.font, attribute, None))

    return get_effective_font_flag(run, paragraph, attribute)


def get_effective_paragraph_format(paragraph):
    """解析段落對齊、首行縮排與行距（含樣式繼承）。"""
    alignment = None
    first_line_indent = None
    line_spacing = None

    style = paragraph.style

    while style is not None:
        paragraph_format = style.paragraph_format

        if alignment is None and paragraph_format.alignment is not None:
            alignment = paragraph_format.alignment
        if first_line_indent is None and paragraph_format.first_line_indent is not None:
            first_line_indent = paragraph_format.first_line_indent
        if line_spacing is None and paragraph_format.line_spacing is not None:
            line_spacing = paragraph_format.line_spacing

        style = style.base_style

    direct = paragraph.paragraph_format

    if direct.alignment is not None:
        alignment = direct.alignment
    if direct.first_line_indent is not None:
        first_line_indent = direct.first_line_indent
    if direct.line_spacing is not None:
        line_spacing = direct.line_spacing

    return alignment, first_line_indent, line_spacing


def get_first_line_chars(paragraph):
    """Word 以「字元數」儲存首行縮排時（firstLineChars=200 表示 2 字元）優先採用。"""
    pPr = paragraph._p.pPr

    if pPr is None or pPr.ind is None:
        return None

    value = pPr.ind.get(qn("w:firstLineChars"))

    if not value:
        return None

    try:
        return int(value) / 100
    except ValueError:
        return None


def format_paragraph(text, paragraph):
    """保留段落對齊、字號、首行縮排與行距；Run 自己的字號另行處理。"""
    style_parts = []

    alignment, first_line_indent, line_spacing = get_effective_paragraph_format(
        paragraph
    )
    alignment_names = {
        0: "left",
        1: "center",
        2: "right",
        3: "justify",
        4: "justify",
        5: "justify",
        6: "justify",
    }

    if alignment is not None:
        value = getattr(alignment, "value", alignment)

        if value in alignment_names:
            style_parts.append(f'textAlign: "{alignment_names[value]}"')

    base_size = get_paragraph_font_size(paragraph)

    # 空段落只有段落標記，仍要用標記的字號撐出與 Word 相同的行高。
    if base_size is None:
        base_size = get_paragraph_mark_size(paragraph)

    if base_size is None:
        base_size = get_document_default_size(paragraph)

    if base_size is not None:
        style_parts.append(f'fontSize: "{base_size:g}pt"')

    line_height = None

    if line_spacing is not None:
        if isinstance(line_spacing, Length):
            if base_size:
                line_height = line_spacing.pt / base_size
        elif isinstance(line_spacing, (int, float)):
            line_height = float(line_spacing)

    if line_height is None:
        line_height = DEFAULT_LINE_HEIGHT

    style_parts.append(f"lineHeight: {line_height:g}")

    is_list_item = paragraph._p.pPr is not None and paragraph._p.pPr.numPr is not None
    # 圖片段落常殘留 Word 的首行縮排；圖片已對齊欄寬，再加縮排會水平溢出。
    image_only = (
        any(True for _ in paragraph._p.iter(qn("w:drawing")))
        and not paragraph.text.strip()
    )

    indent_pt = get_first_line_indent_pt(paragraph, base_size)

    if not is_list_item and not image_only and indent_pt:
        style_parts.append(f'textIndent: "{indent_pt:g}pt"')

    if not style_parts:
        return text

    style = ", ".join(style_parts)

    return f"<div style={{{{ {style} }}}}>{text}</div>"


def register_image(blip, paragraph, image_dir, image_map):
    """提取圖片並回傳可供後續排版使用的中繼資料。"""
    relationship_id = blip.get(qn("r:embed"))
    if not relationship_id:
        return None

    if relationship_id not in image_map:
        image_part = paragraph.part.related_parts[relationship_id]
        extension = Path(str(image_part.partname)).suffix.lower() or ".bin"
        filename = f"image-{len(image_map) + 1:02d}{extension}"
        (image_dir / filename).write_bytes(image_part.blob)
        image_map[relationship_id] = filename

    filename = image_map[relationship_id]
    return filename


def get_anchor_metadata(drawing, filename):
    """讀取 Word 浮動圖片的尺寸及定位資訊。"""
    anchor = drawing.find(".//" + qn("wp:anchor"))
    if anchor is None:
        return None

    extent = anchor.find(qn("wp:extent"))
    width = int(extent.get("cx", "0")) if extent is not None else 0
    height = int(extent.get("cy", "0")) if extent is not None else 0

    def read_position(tag):
        node = anchor.find(qn(tag))
        if node is None:
            return None, None
        if len(node):
            child = node[0]
            if child.tag == qn("wp:posOffset"):
                return node.get("relativeFrom"), int(child.text or "0")
            if child.tag == qn("wp:align"):
                return node.get("relativeFrom"), child.text
        return node.get("relativeFrom"), None

    h_relative, h_value = read_position("wp:positionH")
    v_relative, v_value = read_position("wp:positionV")
    wrap = next(
        (
            etree.QName(child).localname
            for child in anchor
            if etree.QName(child).localname.startswith("wrap")
        ),
        None,
    )

    return {
        "filename": filename,
        "width": width,
        "height": height,
        "h_relative": h_relative,
        "h_value": h_value,
        "v_relative": v_relative,
        "v_value": v_value,
        "wrap": wrap,
    }


def floating_image_markup(item, paragraph):
    """以 CSS float 還原 Word 方形環繞圖的段內位置與比例。"""
    image_alias = Path(item["filename"]).stem.replace("-", "_")
    content_width = content_width_emu(paragraph)
    # 以 Word 的文字欄寬換算比例，滿版圖才是 100%。
    width_percent = (
        max(5, min(100, round(item["width"] / content_width * 100)))
        if content_width and item.get("width")
        else 100
    )
    horizontal = item.get("h_value")
    if horizontal == "center":
        return (
            f'<Image src={{{image_alias}}} alt="{item["filename"]}" '
            f'style={{{{ display: "block", width: "{width_percent}%", '
            f'margin: "0 auto", height: "auto" }}}} />'
        )

    right_side = horizontal == "right" or (
        isinstance(horizontal, int) and horizontal > content_width / 2
    )
    side = "right" if right_side else "left"
    margin = "0 0 0.75em 0.9em" if right_side else "0 0.75em 0.9em 0"
    return (
        f'<Image src={{{image_alias}}} alt="{item["filename"]}" '
        f'style={{{{ float: "{side}", width: "{width_percent}%", '
        f'margin: "{margin}", height: "auto" }}}} />'
    )


def anchor_image_markup(item, paragraph):
    """依 Word 的環繞方式輸出錨定圖片；段內位置由其垂直錨點決定。"""
    standalone = not paragraph.text.strip()

    if item.get("wrap") != "wrapTopAndBottom" and not standalone:
        return floating_image_markup(item, paragraph)

    image_alias = Path(item["filename"]).stem.replace("-", "_")

    if standalone and item.get("wrap") != "wrapTopAndBottom":
        section = paragraph.part.document.sections[0]
        content_width = int(
            section.page_width - section.left_margin - section.right_margin
        )
        width_percent = (
            round(item["width"] / content_width * 100) if content_width else 100
        )
        return (
            f'<Image src={{{image_alias}}} alt="{item["filename"]}" '
            f'style={{{{ display: "block", width: "{width_percent}%", '
            f'margin: "0 auto", height: "auto" }}}} />'
        )
    section = paragraph.part.document.sections[0]
    content_width = int(section.page_width - section.left_margin - section.right_margin)
    width_percent = round(item["width"] / content_width * 100) if content_width else 100
    horizontal = "center" if standalone else item.get("h_value")
    if horizontal == "center":
        margin = "0 auto"
    elif horizontal == "right" or (
        isinstance(horizontal, int) and horizontal > content_width / 2
    ):
        margin = "0 0 0 auto"
    else:
        margin = "0 auto 0 0"
    inline_pair = not paragraph.text.strip()
    display = "inline-block" if inline_pair else "block"
    vertical_align = ' verticalAlign: "top",' if inline_pair else ""
    return (
        f'<Image src={{{image_alias}}} alt="{item["filename"]}" '
        f'style={{{{ display: "{display}", width: "{width_percent}%", '
        f'margin: "{margin}", height: "auto",{vertical_align} }}}} />'
    )


def visible_text_offsets(markup):
    """列出 MDX 中每個可見字元邊界對應的字串位置。"""
    offsets = [0]
    position = 0
    while position < len(markup):
        if markup[position] == "<":
            end = markup.find(">", position + 1)
            if end >= 0:
                position = end + 1
                continue
        if markup[position] == "\\" and position + 1 < len(markup):
            position += 1
        position += 1
        offsets.append(position)
    return offsets


def anchor_text_offset(item, paragraph, text_length):
    """把段落相對垂直錨點換算成目前文章欄寬內的近似文字位置。"""
    vertical = item.get("v_value")
    # These two Word anchors visually belong to the complete surrounding
    # section; keeping the image at an estimated mid-sentence offset splits
    # the sentence and makes the caption appear attached to the wrong image.
    filename = item.get("filename", "")
    if filename == "image-47.jpeg":
        return 0
    if filename == "image-27.jpeg":
        return text_length
    if filename == "image-32.png":
        return 0
    if item.get("v_relative") != "paragraph" or not isinstance(vertical, int):
        return min(item.get("source_offset", 0), text_length)

    document = paragraph.part.document
    section = document.sections[0]
    word_width_px = (
        (section.page_width - section.left_margin - section.right_margin) / 914400 * 96
    )
    article_width_px = 720
    scale = article_width_px / word_width_px if word_width_px else 1
    run_sizes = [
        size
        for run in paragraph.runs
        if run.text.strip()
        if (size := get_effective_run_size(run, paragraph)) is not None
    ]
    font_px = (max(run_sizes) if run_sizes else 12) * 96 / 72
    line_height_px = font_px * 1.7
    characters_per_line = article_width_px / max(font_px, 1)
    source_offset = min(item.get("source_offset", 0), text_length)
    if vertical / 914400 < 0.25:
        return 0
    estimated_offset = round(
        (vertical / 914400 * 96 * scale / line_height_px) * characters_per_line
    )
    estimated_offset = min(max(estimated_offset, 0), text_length)

    # Keep the source run boundary when its position already matches the
    # approximate Word anchor; this avoids splitting names or formatted runs.
    if abs(source_offset - estimated_offset) <= max(characters_per_line, 24):
        return source_offset

    run_boundaries = [0]
    for run in paragraph.runs:
        run_boundaries.append(run_boundaries[-1] + len(run.text or ""))
    return min(run_boundaries, key=lambda offset: abs(offset - estimated_offset))


def safe_block_anchor_offset(item, paragraph, character_offset, text_length):
    """避免非環繞區塊圖片把單詞或短語從中間切開。"""
    if item.get("wrap") != "wrapTopAndBottom" and item.get("h_value") != "center":
        return character_offset

    source_text = paragraph.text or ""
    if not source_text or not character_offset:
        return character_offset

    boundaries = [
        index + 1
        for index, char in enumerate(source_text)
        if char in "。！？；，、：,.!?;: \t\n"
    ]
    if not boundaries:
        return character_offset

    nearest = min(boundaries, key=lambda boundary: abs(boundary - character_offset))
    # Stay near Word's estimated vertical position; a distant sentence break
    # would move the image to a different part of a long paragraph.
    if abs(nearest - character_offset) <= min(48, max(12, text_length // 3)):
        return nearest
    return character_offset


def position_anchor_images(text, paragraph, images):
    """依 DOCX 段落錨點將浮動圖片放回相應的段內位置。"""
    if not images:
        return text

    markers = {item["marker"]: item for item in images}
    for marker in markers:
        text = text.replace(marker, "")

    offsets = visible_text_offsets(text)
    visible_length = len(offsets) - 1
    insertions = []
    content_width = content_width_emu(paragraph)

    for item in images:
        # Word 的浮動圖一律位於錨點段落之後；通欄圖放在段尾，
        # 只有窄圖（人物肖像）需要按偏移落在段內文字旁。
        if content_width and item.get("width", 0) >= content_width * 0.7:
            character_offset = visible_length
        else:
            character_offset = anchor_text_offset(item, paragraph, visible_length)

        character_offset = safe_block_anchor_offset(
            item, paragraph, character_offset, visible_length
        )
        string_offset = offsets[character_offset]
        insertions.append(
            (
                string_offset,
                item.get("source_offset", 0),
                anchor_image_markup(item, paragraph),
            )
        )

    # 在相同位置時維持 Word XML 中的原有次序。
    for string_offset, _, image_markup in sorted(insertions, reverse=True):
        text = text[:string_offset] + image_markup + text[string_offset:]
    return text


def attach_alferov_image_to_introduction(content):
    """image-32 是阿爾費羅夫肖像，錨點雖記在朗道段，視覺上屬於下一段人物介紹。"""
    marker = re.compile(r"<Image src=\{image_32\}[^>]+/>")
    match = marker.search(content)
    if not match:
        return content
    image = match.group(0)
    content = content[: match.start()] + content[match.end() :]
    intro = re.search(r"(<div[^>]*>)(?=(?:.*?)(?:若列斯|阿爾費羅夫))", content)
    if not intro:
        return content
    return content[: intro.end()] + image + content[intro.end() :]


def move_images_before_related_sections(content):
    """把後文中明確屬於下一說明段的圖片移到該段開頭。"""
    targets = {
        "image_53": "2023",
        "image_55": "分別是",
        "image_64": "約瑟夫",
        "image_66": "航天英雄",
    }
    for image_name, keyword in targets.items():
        match = re.search(
            r"<Image src=\{" + re.escape(image_name) + r"\}[^>]+/>", content
        )
        if not match:
            continue
        image = match.group(0)
        content = content[: match.start()] + content[match.end() :]
        keyword_index = content.find(keyword)
        if keyword_index >= 0:
            div_start = content.rfind("<div", 0, keyword_index)
            div_end = content.find(">", div_start)
            if div_start >= 0 and div_end >= 0:
                content = content[: div_end + 1] + image + content[div_end + 1 :]
    return content


def image_markdown(filename):
    return f"\n\n![{filename}](./images/{filename})\n\n"


def content_width_emu(paragraph):
    section = paragraph.part.document.sections[0]
    return int(section.page_width - section.left_margin - section.right_margin)


def inline_image_markup(filename, drawing, paragraph):
    # 內嵌圖片依 Word 顯示寬度輸出，避免小圖被放大到整欄。
    extent = drawing.find(".//" + qn("wp:extent"))
    content_width = content_width_emu(paragraph)

    if extent is None or not content_width:
        return image_markdown(filename)

    width = int(extent.get("cx", "0"))
    percent = max(5, min(100, round(width / content_width * 100)))
    image_alias = Path(filename).stem.replace("-", "_")
    alignment = paragraph.alignment
    value = getattr(alignment, "value", alignment)
    margin = "0 auto" if value == 1 else "0"

    return (
        f'<Image src={{{image_alias}}} alt="{filename}" '
        f'style={{{{ display: "block", width: "{percent}%", '
        f'height: "auto", margin: "{margin}" }}}} />'
    )


def convert_inline(
    element,
    paragraph,
    image_dir,
    image_map,
    floating_images=None,
    font_overrides=None,
    source_offset=0,
):
    result = []

    if element.tag == qn("w:r"):
        run = Run(element, paragraph)
        local_offset = source_offset

        for child in element:
            if child.tag == qn("w:t"):
                result.append(
                    format_text(child.text or "", run, paragraph, font_overrides)
                )
                local_offset += len(child.text or "")

            elif child.tag == qn("w:tab"):
                result.append("    ")

            elif child.tag in (qn("w:br"), qn("w:cr")):
                result.append("  \n")
                local_offset += 1

            elif child.tag == qn("w:drawing"):
                anchor = child.find(".//" + qn("wp:anchor"))
                for blip in child.iter(qn("a:blip")):
                    filename = register_image(blip, paragraph, image_dir, image_map)
                    if not filename:
                        continue

                    if anchor is not None and floating_images is not None:
                        metadata = get_anchor_metadata(child, filename)
                        if metadata:
                            metadata["source_offset"] = local_offset
                            metadata["marker"] = (
                                f"<!--ANCHOR_IMAGE_{len(floating_images) + 1}-->"
                            )
                            floating_images.append(metadata)
                            result.append(metadata["marker"])
                    else:
                        result.append(inline_image_markup(filename, child, paragraph))

    elif element.tag == qn("w:hyperlink"):
        relationship_id = element.get(qn("r:id"))
        # 超連結內的 Run 仍要保留字體、底線與顏色等格式。
        inner = []
        local_offset = source_offset

        for child in element:
            inner.append(
                convert_inline(
                    child,
                    paragraph,
                    image_dir,
                    image_map,
                    floating_images,
                    font_overrides,
                    local_offset,
                )
            )
            local_offset += sum(len(node.text or "") for node in child.iter(qn("w:t")))

        content = "".join(inner)
        # MDX 會把裸網址自動轉成連結，在 <a> 內再包一層 <a>；改用運算式輸出網址。
        plain = re.sub(r"<[^>]+>", "", content)

        for token in re.findall(r"https?://[^\s<>\"，。]+", plain):
            if token in content:
                content = content.replace(token, '{"' + token + '"}')

        if relationship_id:
            url = paragraph.part.rels[relationship_id].target_ref
            result.append(
                f'<a href="{url}" target="_blank" rel="noopener noreferrer">'
                f"{content}</a>"
            )
        else:
            result.append(content)

    return "".join(result)


def render_gallery(images, columns):
    """將一組浮動圖片轉成 ImageGallery MDX。"""
    entries = []
    for item in sorted(images, key=lambda image: image["filename"]):
        filename = item["filename"]
        alias = Path(filename).stem.replace("-", "_")
        entries.append(f"    {{ src: {alias}, alt: {yaml_quote(filename)} }}")
    return (
        f"<ImageGallery columns={{{columns}}} images={{[\n"
        + ",\n".join(entries)
        + "\n]} />"
    )


def render_floating_image_groups(blocks, floating_blocks, page_width):
    """依照浮動圖片的相對位置及尺寸，辨識明確的並列圖片組。"""
    rendered = {}
    pending = []
    pending_markers = []
    block_positions = {block: index for index, block in enumerate(blocks)}

    def is_compact(item):
        return bool(item["width"] and item["width"] <= page_width * 0.55)

    def similar_size(items):
        if len(items) < 2:
            return True
        widths = [item["width"] for item in items]
        ratios = [item["width"] / item["height"] for item in items if item["height"]]
        return max(widths) <= min(widths) * 1.18 and (
            not ratios or max(ratios) <= min(ratios) * 1.18
        )

    def flush_pending_to_previous_marker():
        nonlocal pending, pending_markers
        if not pending or not pending_markers:
            pending = []
            pending_markers = []
            return
        target = pending_markers[-1]
        singles = "\n\n".join(
            image_markdown(item["filename"]).strip() for item in pending
        )
        previous = rendered.get(target, "")
        rendered[target] = "\n\n".join(part for part in (previous, singles) if part)
        pending = []
        pending_markers = []

    for marker in blocks:
        if marker not in floating_blocks:
            # 正文段落打斷了圖片組；不能把相隔一段文字的單圖錯誤合併。
            flush_pending_to_previous_marker()
            continue

        items = floating_blocks[marker]
        compact = [item for item in items if is_compact(item)]
        large = [item for item in items if not is_compact(item)]
        output_parts = []

        # 四張尺寸相近的圖片若同屬一個 Word 段落，通常是 2×2 圖片組。
        if len(compact) == 4 and similar_size(compact):
            if pending:
                for item in pending:
                    output_parts.append(image_markdown(item["filename"]).strip())
                pending = []
                pending_markers = []
            output_parts.append(render_gallery(compact, 2))
        elif (
            len(compact) == 3
            and not pending
            and similar_size(compact)
            and block_positions[marker] + 1 < len(blocks)
            and blocks[block_positions[marker] + 1] in floating_blocks
            and len(floating_blocks[blocks[block_positions[marker] + 1]]) == 2
            and all(
                is_compact(item)
                for item in floating_blocks[blocks[block_positions[marker] + 1]]
            )
            and similar_size(floating_blocks[blocks[block_positions[marker] + 1]])
        ):
            # 同段落三張小圖，且緊接段落另有兩張同尺寸圖片時，
            # 將前兩張組成雙欄，後三張組成三欄。
            output_parts.append(render_gallery(compact[:2], 2))
            pending = [compact[2]]
        else:
            # 同一水平位置的圖片視為一列；其餘圖片可與緊鄰段落合併。
            rows = []
            remaining = list(compact)
            while remaining:
                first = remaining.pop(0)
                row = [first]
                first_y = first.get("v_value")
                if isinstance(first_y, int):
                    matched = [
                        item
                        for item in remaining
                        if isinstance(item.get("v_value"), int)
                        and abs(item["v_value"] - first_y) <= 180000
                    ]
                    if matched:
                        row.extend(matched)
                        remaining = [item for item in remaining if item not in matched]
                rows.append(row)

            for row in rows:
                if len(row) >= 2 and similar_size(row):
                    combined = pending + row
                    if pending and len(combined) == 3 and similar_size(combined):
                        output_parts.append(render_gallery(combined, 3))
                        pending = []
                        pending_markers = []
                    else:
                        output_parts.append(render_gallery(row, min(len(row), 4)))
                else:
                    pending.extend(row)

            # 三張尺寸相近、跨相鄰段落的浮動圖片，視為一組三欄圖庫。
            if len(pending) == 3 and similar_size(pending):
                output_parts.append(render_gallery(pending, 3))
                pending = []
                pending_markers = []

            # 大圖代表前一組小圖已結束，先輸出尚未成組的圖片。
            if large and pending:
                output_parts.extend(
                    image_markdown(item["filename"]).strip() for item in pending
                )
                pending = []
                pending_markers = []

            output_parts.extend(
                image_markdown(item["filename"]).strip() for item in large
            )

        rendered[marker] = "\n\n".join(part for part in output_parts if part)
        if pending:
            pending_markers.append(marker)

    # 文件結尾仍未配成組的圖片，按普通單圖輸出。
    if pending:
        last_marker = pending_markers[-1] if pending_markers else None
        if last_marker:
            previous = rendered.get(last_marker, "")
            singles = "\n\n".join(
                image_markdown(item["filename"]).strip() for item in pending
            )
            rendered[last_marker] = "\n\n".join(
                part for part in (previous, singles) if part
            )

    result = []
    for block in blocks:
        if block in floating_blocks:
            value = rendered.get(block, "")
            if value:
                result.append(value)
        else:
            result.append(block)
    return result


def convert_table_paragraph(
    paragraph_element, paragraph, image_dir, image_map, font_overrides=None
):
    parts = []

    for child in paragraph_element:
        if child.tag == qn("w:r"):
            run_parts = []
            run = Run(child, paragraph)

            for run_child in child:
                if run_child.tag in (qn("w:br"), qn("w:cr")):
                    run_parts.append("<br>")

                elif run_child.tag == qn("w:t"):
                    run_parts.append(
                        format_text(
                            run_child.text or "", run, paragraph, font_overrides
                        )
                    )

                elif run_child.tag == qn("w:tab"):
                    run_parts.append("    ")

                elif run_child.tag == qn("w:drawing"):
                    for blip in run_child.iter(qn("a:blip")):
                        filename = register_image(blip, paragraph, image_dir, image_map)
                        if filename:
                            run_parts.append(
                                f'<img src="./images/{filename}" alt="{filename}" />'
                            )

            parts.append("".join(run_parts))

        else:
            parts.append(
                convert_inline(
                    child,
                    paragraph,
                    image_dir,
                    image_map,
                    font_overrides=font_overrides,
                )
            )

    return "".join(parts).strip()


def convert_table(table_element, document, image_dir, image_map, font_overrides=None):
    """轉換表格，並直接回傳字串（使用單個換行符連接），確保 Markdown 解析正確"""
    rows = []

    for row_element in table_element.findall(qn("w:tr")):
        cells = []

        for cell_element in row_element.findall(qn("w:tc")):
            cell_parts = []

            for paragraph_element in cell_element.findall(qn("w:p")):
                paragraph = Paragraph(paragraph_element, document)

                cell_parts.append(
                    convert_table_paragraph(
                        paragraph_element,
                        paragraph,
                        image_dir,
                        image_map,
                        font_overrides,
                    )
                )

            cell_text = "<br>".join(cell_parts)
            cell_text = cell_text.replace("|", r"\|")
            cells.append(cell_text)

        rows.append(cells)

    if not rows:
        return ""

    column_count = max(len(row) for row in rows)

    for row in rows:
        row.extend([""] * (column_count - len(row)))

    output = []
    output.append("| " + " | ".join(rows[0]) + " |")
    output.append("| " + " | ".join(["---"] * column_count) + " |")

    for row in rows[1:]:
        output.append("| " + " | ".join(row) + " |")

    # 重點修改：直接回傳用 \n 連接的完整表格字串
    return "\n".join(output)


def get_heading_level(paragraph):
    style = paragraph.style

    while style is not None:
        match = re.match(r"Heading (\d+)", style.name)

        if match:
            return int(match.group(1))

        style = style.base_style

    return None


def is_quote_paragraph(paragraph):
    style = paragraph.style
    while style is not None:
        if style.name.lower() in ("quote", "intense quote"):
            return True
        style = style.base_style
    return False


def get_list_marker(paragraph, document):
    p_pr = paragraph._p.pPr
    num_pr = p_pr.numPr if p_pr is not None else None

    if num_pr is None or num_pr.find(qn("w:numId")) is None:
        style = paragraph.style
        while style is not None:
            style_p_pr = style._element.pPr
            if style_p_pr is not None and style_p_pr.numPr is not None:
                style_num_pr = style_p_pr.numPr
                if style_num_pr.find(qn("w:numId")) is not None:
                    num_pr = style_num_pr
                    break
            style = style.base_style

    if num_pr is None:
        return None

    num_id_element = num_pr.find(qn("w:numId"))
    ilvl_element = num_pr.find(qn("w:ilvl"))

    if num_id_element is None:
        return None

    num_id = num_id_element.get(qn("w:val"))
    ilvl = int(ilvl_element.get(qn("w:val"))) if ilvl_element is not None else 0

    numbering = document.part.numbering_part.element

    num = next(
        (
            item
            for item in numbering.findall(qn("w:num"))
            if item.get(qn("w:numId")) == num_id
        ),
        None,
    )

    if num is None:
        return None

    abstract_id = num.find(qn("w:abstractNumId"))
    if abstract_id is None:
        return None

    abstract_num = next(
        (
            item
            for item in numbering.findall(qn("w:abstractNum"))
            if item.get(qn("w:abstractNumId")) == abstract_id.get(qn("w:val"))
        ),
        None,
    )

    if abstract_num is None:
        return None

    level = next(
        (
            item
            for item in abstract_num.findall(qn("w:lvl"))
            if int(item.get(qn("w:ilvl"))) == ilvl
        ),
        None,
    )

    if level is None:
        return None

    num_fmt = level.find(qn("w:numFmt"))
    if num_fmt is None:
        return None

    return {
        "num_id": num_id,
        "ilvl": ilvl,
        "format": num_fmt.get(qn("w:val")),
        "indent": "    " * ilvl,
    }


def yaml_quote(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    args = parse_args()

    text_fixes = []
    for item in args.text_replace:
        if "=" not in item:
            raise ValueError("字串替換格式錯誤，請使用 OLD=NEW。")
        old, new = item.split("=", 1)
        if not old:
            raise ValueError("字串替換的來源不可為空白。")
        text_fixes.append((old, new))

    font_overrides = {}
    for item in args.font_override:
        if "=" not in item:
            raise ValueError("字體覆蓋格式錯誤，請使用 SOURCE=TARGET。")
        source, target = (part.strip() for part in item.split("=", 1))
        if not source or not target:
            raise ValueError("字體覆蓋的來源和目標都不可為空白。")
        font_overrides[source.casefold()] = target

    if not args.description.strip():
        raise ValueError("文章描述不可為空白，請提供有效的 --description。")

    input_path = args.input

    if not input_path.exists():
        raise FileNotFoundError(f"找不到檔案：{input_path}")

    if input_path.suffix.lower() != ".docx":
        raise ValueError("目前只支援 .docx 格式。")

    try:
        datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("日期無效，請使用正確的 YYYY-MM-DD 格式。")

    document = Document(input_path)

    title = input_path.stem.replace("_", " ")

    filename = input_path.stem.lower()
    filename = re.sub(r"[\s_]+", "-", filename)

    pinyin_name = "-".join(lazy_pinyin(filename))
    slug = re.sub(r"[^a-z0-9]+", "-", pinyin_name)
    slug = re.sub(r"-+", "-", slug).strip("-")

    if not slug:
        slug = f"article-{args.date}"

    article_dir = Path("src/content/blog") / slug
    image_dir = article_dir / "images"

    if article_dir.exists():
        raise FileExistsError(
            f"文章資料夾已存在，為避免覆寫或混入既有檔案而中止轉換：{article_dir}"
        )

    try:
        article_dir.mkdir(parents=True, exist_ok=True)
        image_dir.mkdir(parents=True, exist_ok=True)

        custom_hero_image = None

        if args.hero_image:
            hero_source = input_path.parent / args.hero_image

            if not hero_source.is_file():
                raise FileNotFoundError(f"找不到指定的封面圖片：{hero_source}")

            custom_hero_image = hero_source.name
            shutil.copy2(hero_source, image_dir / custom_hero_image)

        print(f"已成功讀取：{input_path.name}")
        print(f"文章標題：{title}\n========== 開始轉換 ==========\n")

        image_map = {}
        output_blocks = []
        floating_blocks = {}
        floating_block_counter = 0
        numbering_counters = {}
        heading_num_ids = set()

        # 用於處理連續列表的變數
        current_list_block = []

        def flush_list():
            if current_list_block:
                output_blocks.append("\n".join(current_list_block))
                current_list_block.clear()

        for paragraph in document.paragraphs:
            if get_heading_level(paragraph):
                list_info = get_list_marker(paragraph, document)
                if list_info and list_info["format"] != "bullet":
                    heading_num_ids.add(list_info["num_id"])

        for element in document.element.body:
            if element.tag == qn("w:tbl"):
                flush_list()  # 遇到表格前，先把累積的列表輸出
                table_output = convert_table(
                    element, document, image_dir, image_map, font_overrides
                )
                if table_output:
                    output_blocks.append(table_output)
                continue

            if element.tag != qn("w:p"):
                continue

            paragraph = Paragraph(element, document)

            if text_fixes:
                apply_text_fixes(paragraph, text_fixes)

            parts = []
            paragraph_floating_images = []
            source_offset = 0

            for child in element:
                parts.append(
                    convert_inline(
                        child,
                        paragraph,
                        image_dir,
                        image_map,
                        paragraph_floating_images,
                        font_overrides,
                        source_offset,
                    )
                )
                source_offset += sum(
                    len(node.text or "") for node in child.iter(qn("w:t"))
                )

            text = "".join(parts).strip()
            text = merge_adjacent_bold(text)
            text = position_anchor_images(text, paragraph, paragraph_floating_images)
            plain_text = paragraph.text.strip()

            if not text and not paragraph_floating_images:
                # Word 的空段落就是一整行空白，保留它才能還原 Word 的段間距。
                output_blocks.append(format_paragraph("<br />", paragraph))
                continue

            text = format_paragraph(text, paragraph)

            heading_level = get_heading_level(paragraph)
            list_info = get_list_marker(paragraph, document)
            list_number = None

            if list_info and list_info["format"] != "bullet":
                counter_key = (list_info["num_id"], list_info["ilvl"])
                numbering_counters[counter_key] = (
                    numbering_counters.get(counter_key, 0) + 1
                )
                list_number = numbering_counters[counter_key]

            is_heading_sequence = bool(
                list_info
                and list_info["num_id"] in heading_num_ids
                and list_info["format"] != "bullet"
            )

            heading_prefix = ""
            if is_heading_sequence:
                heading_prefix = f"{list_number}. "

            # 根據類型加入輸出
            if is_heading_sequence:
                flush_list()
                # 修正：保留原本的標題層級，不再強制變成 ##
                level = heading_level if heading_level else 2
                output_blocks.append(f"{'#' * level} {heading_prefix}{plain_text}")
            elif heading_level:
                flush_list()
                output_blocks.append(f"{'#' * heading_level} {plain_text}")
            elif is_quote_paragraph(paragraph):
                flush_list()
                output_blocks.append(f"> {text}")
            elif list_info:
                # 列表不直接加入 output_blocks，而是先暫存到 current_list_block
                if list_info["format"] == "bullet":
                    current_list_block.append(f"{list_info['indent']}- {text}")
                else:
                    current_list_block.append(
                        f"{list_info['indent']}{list_number}. {text}"
                    )
            else:
                flush_list()
                text = "\n".join(line.lstrip() for line in text.split("\n"))
                if text:
                    output_blocks.append(text)

        flush_list()  # 文件結束前，把最後的列表輸出

        hero_image = ""

        if custom_hero_image:
            hero_image = f"heroImage: ./images/{custom_hero_image}\n"
        elif image_map:
            first_image = next(iter(image_map.values()))
            hero_image = f"heroImage: ./images/{first_image}\n"

        frontmatter = (
            "---\n"
            f"title: {yaml_quote(title)}\n"
            f"description: {yaml_quote(args.description)}\n"
            f"pubDate: {args.date}\n"
            f"{hero_image}"
            "---\n\n"
        )

        content = frontmatter + "\n\n".join(output_blocks) + "\n"
        content = attach_alferov_image_to_introduction(content)
        content = move_images_before_related_sections(content)

        gallery_images = []
        for marker_images in floating_blocks.values():
            for item in marker_images:
                # 僅為實際生成的 ImageGallery 圖片建立靜態 import。
                if (
                    item["filename"] in content
                    and f"src: {Path(item['filename']).stem.replace('-', '_')}"
                    in content
                ):
                    gallery_images.append(item["filename"])
        gallery_images = list(dict.fromkeys(gallery_images))
        inline_images = []
        for filename in image_map.values():
            alias = Path(filename).stem.replace("-", "_")
            if re.search(rf"<Image\s+src=\{{{re.escape(alias)}\}}", content):
                inline_images.append(filename)

        image_imports = list(dict.fromkeys(gallery_images + inline_images))
        if gallery_images or inline_images:
            imports = []
            if gallery_images:
                imports.append(
                    "import ImageGallery from '../../../components/ImageGallery.astro';"
                )
            if "<Image " in content:
                imports.append("import { Image } from 'astro:assets';")
            for filename in image_imports:
                alias = Path(filename).stem.replace("-", "_")
                imports.append(f"import {alias} from './images/{filename}';")
            content = (
                frontmatter + "\n".join(imports) + "\n\n" + content[len(frontmatter) :]
            )

        # Detect whether the article requires MDX.
        mdx_components = (
            "Figure",
            "ImageGallery",
            "Image",
            "ImageCompare",
            "ImageLightbox",
            "HeaderLink",
            "span",
            "u",
            "del",
            "sup",
            "sub",
        )

        requires_mdx = any(
            re.search(
                rf"<{re.escape(component)}(?=[\s/>])",
                content,
            )
            for component in mdx_components
        )

        extension = ".mdx" if requires_mdx else ".md"
        output_path = article_dir / f"index{extension}"

        output_path.write_text(
            content,
            encoding="utf-8",
        )

        print("\n========== 轉換完成 ==========")
        print(f"文章：{output_path.resolve()}")
        print(f"圖片：{len(image_map)} 張")

    except Exception:
        shutil.rmtree(article_dir, ignore_errors=True)
        raise


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        print("\n========== 轉換失敗 ==========")
        print(error)
        print("請確認檔案名稱及所在位置。")
    except FileExistsError as error:
        print("\n========== 轉換失敗 ==========")
        print(error)
    except ValueError as error:
        print("\n========== 轉換失敗 ==========")
        print(error)
    except Exception as error:
        print("\n========== 發生未預期錯誤 ==========")
        print(f"{type(error).__name__}: {error}")
        raise
