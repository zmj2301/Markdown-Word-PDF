import re
import latex2mathml.converter
from lxml import etree

OMML_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
try:
    etree.register_namespace("m", OMML_NS)
except Exception:
    pass

BLOCK_MATH_RE = re.compile(r'\$\$(.+?)\$\$', re.DOTALL)
INLINE_MATH_RE = re.compile(r'(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)')

MATHML_NS = "http://www.w3.org/1998/Math/MathML"


def _m_elem(name):
    return etree.Element(f"{{{OMML_NS}}}{name}")


def _msub(name, parent):
    return etree.SubElement(parent, f"{{{OMML_NS}}}{name}")


def _local(tag):
    return tag.split("}")[-1]


def _mathml_to_omml(mathml_node, omml_parent):
    tag = _local(mathml_node.tag)
    if tag == "math":
        for child in mathml_node:
            _mathml_to_omml(child, omml_parent)
    elif tag == "mrow":
        for child in mathml_node:
            _mathml_to_omml(child, omml_parent)
    elif tag == "mfrac":
        e = _msub("f", omml_parent)
        num = _msub("num", e)
        den = _msub("den", e)
        kids = list(mathml_node)
        if len(kids) >= 1:
            _mathml_to_omml(kids[0], num)
        if len(kids) >= 2:
            _mathml_to_omml(kids[1], den)
    elif tag == "msqrt":
        e = _msub("rad", omml_parent)
        _msub("deg", e)
        target = _msub("e", e)
        for child in mathml_node:
            _mathml_to_omml(child, target)
    elif tag == "mroot":
        e = _msub("rad", omml_parent)
        kids = list(mathml_node)
        deg = _msub("deg", e)
        if len(kids) >= 2:
            _mathml_to_omml(kids[1], deg)
        target = _msub("e", e)
        if len(kids) >= 1:
            _mathml_to_omml(kids[0], target)
    elif tag in ("msup", "msub", "msubsup"):
        kids = list(mathml_node)
        tag_map = {"msup": "sSup", "msub": "sSub", "msubsup": "sSubSup"}
        e = _msub(tag_map[tag], omml_parent)
        base = _msub("e", e)
        if len(kids) >= 1:
            _mathml_to_omml(kids[0], base)
        if tag == "msup":
            sup = _msub("sup", e)
            if len(kids) >= 2:
                _mathml_to_omml(kids[1], sup)
        elif tag == "msub":
            sub = _msub("sub", e)
            if len(kids) >= 2:
                _mathml_to_omml(kids[1], sub)
        else:
            sub = _msub("sub", e)
            if len(kids) >= 2:
                _mathml_to_omml(kids[1], sub)
            sup = _msub("sup", e)
            if len(kids) >= 3:
                _mathml_to_omml(kids[2], sup)
    elif tag in ("mi", "mn", "mo", "mtext"):
        text = (mathml_node.text or "").strip()
        if not text:
            for child in mathml_node:
                _mathml_to_omml(child, omml_parent)
            return
        e = _msub("r", omml_parent)
        t = _msub("t", e)
        t.text = text
    elif tag == "mstyle":
        for child in mathml_node:
            _mathml_to_omml(child, omml_parent)
    elif tag == "mspace":
        pass
    elif tag == "mfenced":
        e = _msub("d", omml_parent)
        open_d = _msub("begChr", e)
        open_d.text = mathml_node.get("open", "(")
        close_d = _msub("endChr", e)
        close_d.text = mathml_node.get("close", ")")
        sep_d = _msub("sepChr", e)
        sep = mathml_node.get("separators", ",")
        sep_d.text = sep[0] if sep else ","
        inner = _msub("e", e)
        for child in mathml_node:
            _mathml_to_omml(child, inner)
    elif tag == "mtable":
        e = _msub("m", omml_parent)
        for row in mathml_node:
            if _local(row.tag) == "mtr":
                mr = _msub("mr", e)
                for cell in row:
                    if _local(cell.tag) == "mtd":
                        mc = _msub("mc", mr)
                        _msub("mcPr", mc)
                        for child in cell:
                            _mathml_to_omml(child, mc)
    elif tag == "munder":
        kids = list(mathml_node)
        if len(kids) >= 2:
            e = _msub("limLow", omml_parent)
            target = _msub("e", e)
            _mathml_to_omml(kids[0], target)
            lim = _msub("lim", e)
            _mathml_to_omml(kids[1], lim)
        else:
            for child in mathml_node:
                _mathml_to_omml(child, omml_parent)
    elif tag == "mover":
        kids = list(mathml_node)
        if len(kids) >= 2:
            e = _msub("limUpp", omml_parent)
            target = _msub("e", e)
            _mathml_to_omml(kids[0], target)
            lim = _msub("lim", e)
            _mathml_to_omml(kids[1], lim)
        else:
            for child in mathml_node:
                _mathml_to_omml(child, omml_parent)
    elif tag == "munderover":
        kids = list(mathml_node)
        if len(kids) >= 3:
            e = _msub("nary", omml_parent)
            _msub("naryPr", e)
            target = _msub("e", e)
            _mathml_to_omml(kids[0], target)
            sub = _msub("sub", e)
            _mathml_to_omml(kids[1], sub)
            sup = _msub("sup", e)
            _mathml_to_omml(kids[2], sup)
        else:
            for child in mathml_node:
                _mathml_to_omml(child, omml_parent)
    elif tag == "mphantom":
        for child in mathml_node:
            _mathml_to_omml(child, omml_parent)
    else:
        for child in mathml_node:
            _mathml_to_omml(child, omml_parent)


def latex_to_omml_xml(latex_str: str, display: bool = False) -> str | None:
    try:
        mathml_str = latex2mathml.converter.convert(latex_str)
    except Exception:
        return None
    try:
        mathml_root = etree.fromstring(mathml_str.encode("utf-8"))
    except Exception:
        return None
    root = _m_elem("oMath")
    _mathml_to_omml(mathml_root, root)
    return etree.tostring(root, encoding="unicode")


def extract_block_math(text):
    parts = []
    last_end = 0
    for m in BLOCK_MATH_RE.finditer(text):
        parts.append(("text", text[last_end:m.start()]))
        parts.append(("block_math", m.group(1).strip()))
        last_end = m.end()
    parts.append(("text", text[last_end:]))
    return parts


def extract_inline_math(text):
    parts = []
    last_end = 0
    for m in INLINE_MATH_RE.finditer(text):
        parts.append(("text", text[last_end:m.start()]))
        parts.append(("inline_math", m.group(1).strip()))
        last_end = m.end()
    parts.append(("text", text[last_end:]))
    return parts
