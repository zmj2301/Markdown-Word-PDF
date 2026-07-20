import subprocess
import shutil
from pathlib import Path
from pdf.backend import PdfBackend


class LibreOfficeBackend(PdfBackend):
    def convert(self, docx_path: str, md_content: str | None = None) -> bytes | None:
        soffice = _find_soffice()
        if not soffice:
            return None
        docx_abs = str(Path(docx_path).resolve())
        out_dir = str(Path(docx_path).parent.resolve())
        try:
            subprocess.run(
                [soffice, "--headless", "--convert-to", "pdf",
                 "--outdir", out_dir, docx_abs],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=60
            )
            pdf_path = Path(docx_path).with_suffix(".pdf")
            if pdf_path.exists():
                result = pdf_path.read_bytes()
                pdf_path.unlink()
                return result
        except Exception:
            pass
        return None


def _find_soffice() -> str | None:
    candidates = [
        r"D:\LibreOffice\program\soffice.exe",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        r"D:\LibreOfficePortable\App\LibreOffice\program\soffice.exe",
    ]
    for p in candidates:
        if Path(p).exists():
            return p
    return shutil.which("soffice")
