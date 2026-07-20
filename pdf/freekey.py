from pdf.backend import PdfBackend
import config


class FreeKeyBackend(PdfBackend):
    def convert(self, docx_path: str) -> bytes | None:
        url = config.PDF_API_URL
        if not url:
            return None
        import requests
        try:
            with open(docx_path, "rb") as f:
                resp = requests.post(url, files={"file": f}, timeout=60)
            if resp.status_code == 200:
                return resp.content
        except Exception:
            pass
        return None
