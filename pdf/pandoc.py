import io
import re
import base64
from markdown_it import MarkdownIt
from xhtml2pdf import pisa
from pdf.backend import PdfBackend
from converter.math_converter import BLOCK_MATH_RE, INLINE_MATH_RE
from converter.formula_renderer import render_formula_bytes

_md = MarkdownIt("gfm-like", {"linkify": False})


def _math_to_img(latex, display=False):
    png_bytes = render_formula_bytes(latex, display=display)
    if png_bytes:
        b64 = base64.b64encode(png_bytes).decode("ascii")
        style = "display:block;margin:0.5em auto" if display else "vertical-align:middle"
        return f'<img src="data:image/png;base64,{b64}" style="{style}"/>'
    return None


class PandocBackend(PdfBackend):
    def convert(self, docx_path: str, md_content: str | None = None) -> bytes | None:
        try:
            if not md_content:
                return None

            def _replace_block(m):
                img = _math_to_img(m.group(1).strip(), display=True)
                return img or m.group(0)

            def _replace_inline(m):
                img = _math_to_img(m.group(1).strip(), display=False)
                return img or m.group(0)

            processed = BLOCK_MATH_RE.sub(_replace_block, md_content)
            processed = INLINE_MATH_RE.sub(_replace_inline, processed)
            html = _md.render(processed)
            result = io.BytesIO()
            pisa.CreatePDF(io.StringIO(html), dest=result)
            return result.getvalue()
        except Exception:
            return None
