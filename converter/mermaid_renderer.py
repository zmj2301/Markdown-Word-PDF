import os
import hashlib
import base64
import json
import requests
from config import ASSETS_DIR, MERMAID_CACHE


def _has_non_ascii(code: str) -> bool:
    return any(ord(c) > 127 for c in code)


def render_mermaid(code: str, cache_key: str = None) -> str | None:
    if not cache_key:
        cache_key = hashlib.md5(code.encode()).hexdigest()
    png_path = os.path.join(ASSETS_DIR, f"{cache_key}.png")
    if MERMAID_CACHE and os.path.exists(png_path):
        return png_path

    png_bytes = None

    if _has_non_ascii(code):
        png_bytes = _render_via_api(code)
    else:
        png_bytes = _render_via_mmdc(code)

    if png_bytes:
        with open(png_path, "wb") as f:
            f.write(png_bytes)
        return png_path
    return None


def _render_via_mmdc(code: str) -> bytes | None:
    try:
        import mmdc
        diagram = mmdc.render(code)
        return diagram.png()
    except Exception:
        return None


def _render_via_api(code: str) -> bytes | None:
    try:
        encoded = base64.urlsafe_b64encode(code.encode("utf-8")).decode("ascii").rstrip("=")
        url = f"https://mermaid.ink/img/{encoded}"
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            return resp.content
    except Exception:
        pass
    return _render_via_mmdc(code)
