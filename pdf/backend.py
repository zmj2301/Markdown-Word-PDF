import config


class PdfBackend:
    def convert(self, docx_path: str, md_content: str | None = None) -> bytes | None:
        raise NotImplementedError


def get_backend() -> PdfBackend:
    backend_name = config.PDF_BACKEND
    if backend_name == "freekey":
        from pdf.freekey import FreeKeyBackend
        return FreeKeyBackend()
    if backend_name == "local":
        from pdf.localword import LocalWordBackend
        return LocalWordBackend()
    if backend_name == "pandoc":
        from pdf.pandoc import PandocBackend
        return PandocBackend()
    if backend_name == "libreoffice":
        from pdf.libreoffice import LibreOfficeBackend
        return LibreOfficeBackend()
    raise ValueError(f"Unknown PDF backend: {backend_name}")
