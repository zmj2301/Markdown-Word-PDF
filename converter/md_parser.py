from markdown_it import MarkdownIt
from converter.math_converter import extract_block_math

md = MarkdownIt("gfm-like", {"linkify": False})


def parse(md_text: str) -> list[dict]:
    tokens = md.parse(md_text)
    blocks = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t.type == "heading_open":
            level = int(t.tag[1])
            inline = tokens[i + 1] if i + 1 < len(tokens) and tokens[i + 1].type == "inline" else None
            if inline and inline.children:
                content = _parse_inline(inline.children)
            else:
                content = inline.content if inline else ""
            blocks.append({"type": "heading", "level": level, "content": content})
            i += 2
            if i < len(tokens) and tokens[i].type == "heading_close":
                i += 1
        elif t.type == "paragraph_open":
            inline = tokens[i + 1] if i + 1 < len(tokens) and tokens[i + 1].type == "inline" else None
            content = inline.content if inline else ""
            if inline and inline.children:
                raw_parts = _parse_inline(inline.children)
            else:
                raw_parts = [("text", content)]
            parts = []
            for tag, text in raw_parts:
                if tag == "text":
                    parts.extend(extract_block_math(text))
                else:
                    parts.append((tag, text))
            blocks.append({"type": "paragraph", "content": parts})
            i += 2
            if i < len(tokens) and tokens[i].type == "paragraph_close":
                i += 1
        elif t.type == "fence":
            info = t.info.strip()
            lang = info.split()[0] if info else ""
            blocks.append({"type": "code_block", "lang": lang, "content": t.content})
            i += 1
        elif t.type == "code_block":
            blocks.append({"type": "code_block", "lang": "", "content": t.content})
            i += 1
        elif t.type == "blockquote_open":
            depth = 1
            quote_tokens = []
            i += 1
            while i < len(tokens) and depth > 0:
                if tokens[i].type == "blockquote_open":
                    depth += 1
                elif tokens[i].type == "blockquote_close":
                    depth -= 1
                if depth > 0:
                    quote_tokens.append(tokens[i])
                i += 1
            content = _render_inline_from_tokens(quote_tokens)
            blocks.append({"type": "blockquote", "content": content})
        elif t.type == "bullet_list_open":
            list_items, i = _collect_list_items(tokens, i, "bullet_list_open", "bullet_list_close")
            blocks.append({"type": "list", "ordered": False, "items": list_items})
        elif t.type == "ordered_list_open":
            list_items, i = _collect_list_items(tokens, i, "ordered_list_open", "ordered_list_close")
            blocks.append({"type": "list", "ordered": True, "items": list_items})
        elif t.type == "table_open":
            table, i = _parse_table(tokens, i)
            blocks.append({"type": "table", "headers": table[0], "rows": table[1]})
        elif t.type == "hr":
            blocks.append({"type": "hr"})
            i += 1
        else:
            i += 1
    return blocks


def _render_inline_from_tokens(tokens):
    parts = []
    for tok in tokens:
        if tok.type == "inline":
            parts.append(tok.content)
    return "".join(parts)


def _parse_inline(children):
    """将 inline token 的 children 转为格式化部分列表。
    返回 [("text", "..."), ("bold", "..."), ("italic", "..."), ("bold_italic", "..."), ...]
    """
    if not children:
        return []
    parts = []
    current_bold = False
    current_italic = False
    text_buf = ""

    for ch in children:
        if ch.type == "strong_open":
            if text_buf:
                parts.append(("text", text_buf))
                text_buf = ""
            current_bold = True
        elif ch.type == "strong_close":
            if text_buf:
                parts.append(("bold", text_buf))
                text_buf = ""
            current_bold = False
        elif ch.type == "em_open":
            if text_buf:
                parts.append(("text", text_buf))
                text_buf = ""
            current_italic = True
        elif ch.type == "em_close":
            if text_buf:
                parts.append(("italic", text_buf))
                text_buf = ""
            current_italic = False
        elif ch.type == "text":
            text_buf += ch.content

    if text_buf:
        tag = "text"
        if current_bold and current_italic:
            tag = "bold_italic"
        elif current_bold:
            tag = "bold"
        elif current_italic:
            tag = "italic"
        parts.append((tag, text_buf))

    return parts


def _collect_list_items(tokens, i, open_type, close_type):
    items = []
    depth = 1
    i += 1
    while i < len(tokens) and depth > 0:
        t = tokens[i]
        if t.type == open_type:
            depth += 1
        elif t.type == close_type:
            depth -= 1
        elif t.type == "list_item_open":
            inline = tokens[i + 2] if i + 2 < len(tokens) and tokens[i + 2].type == "inline" else None
            if inline and inline.children:
                content = _parse_inline(inline.children)
            else:
                content = inline.content if inline else ""
            items.append(content)
            i += 2
            if i < len(tokens) and tokens[i].type == "list_item_close":
                pass
        i += 1
    return items, i


def _parse_table(tokens, i):
    headers = []
    rows = []
    i += 1
    current_row = None
    in_thead = False
    while i < len(tokens) and tokens[i].type != "table_close":
        t = tokens[i]
        if t.type == "thead_open":
            in_thead = True
        elif t.type == "thead_close":
            in_thead = False
        elif t.type == "tbody_open":
            pass
        elif t.type == "tbody_close":
            pass
        elif t.type == "tr_open":
            current_row = []
        elif t.type == "tr_close":
            if current_row is not None:
                if in_thead:
                    headers = current_row
                else:
                    rows.append(current_row)
            current_row = None
        elif t.type in ("th_open", "td_open") and current_row is not None:
            i += 1
            if i < len(tokens) and tokens[i].type == "inline":
                current_row.append(tokens[i].content.strip())
        i += 1
    return (headers, rows), i
