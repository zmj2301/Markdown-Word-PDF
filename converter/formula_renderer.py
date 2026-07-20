import os
import hashlib
from pathlib import Path

FORMULA_CACHE_DIR = Path(__file__).parent / "data" / "assets" / "formulas"
FORMULA_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def render_formula_to_png(latex_str: str, display: bool = False) -> str | None:
    cache_key = hashlib.md5(latex_str.encode()).hexdigest()
    png_path = FORMULA_CACHE_DIR / f"{cache_key}.png"

    if png_path.exists():
        return str(png_path)

    try:
        import matplotlib

        matplotlib.use("Agg")
        from matplotlib import pyplot as plt

        fontsize = 24 if display else 16
        latex_render = f"${latex_str}$"

        fig = plt.figure(figsize=(0.1, 0.1), dpi=150)
        fig.patch.set_alpha(0)

        fig.text(0.5, 0.5, latex_render, fontsize=fontsize, ha="center", va="center", usetex=False)

        fig.savefig(png_path, dpi=150, transparent=True, bbox_inches="tight", pad_inches=0.02)
        plt.close(fig)

        return str(png_path)
    except Exception as e:
        print(f"Formula render failed: {e}")
        import traceback

        traceback.print_exc()
        return None


def render_formula_bytes(latex_str: str, display: bool = False) -> bytes | None:
    path = render_formula_to_png(latex_str, display)
    if path and os.path.exists(path):
        with open(path, "rb") as f:
            return f.read()
    return None


if __name__ == "__main__":
    import os

    test_formulas = [
        ("E = mc^2", False),
        ("\\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}", True),
        ("\\int_0^\\infty e^{-x^2} dx = \\frac{\\sqrt{\\pi}}{2}", True),
    ]
    for formula, display in test_formulas:
        path = render_formula_to_png(formula, display)
        if path:
            print(f"OK: {formula} -> {path} ({os.path.getsize(path)} bytes)")
        else:
            print(f"FAIL: {formula}")
