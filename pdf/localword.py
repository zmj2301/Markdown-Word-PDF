import os
import tempfile
import pythoncom
from win32com.client import Dispatch
from pdf.backend import PdfBackend


class LocalWordBackend(PdfBackend):
    def convert(self, docx_path: str, md_content: str | None = None) -> bytes | None:
        pythoncom.CoInitialize()
        word = None
        doc = None
        pdf_path = None
        try:
            word = Dispatch("Word.Application")
            word.Visible = False
            word.DisplayAlerts = False

            abs_path = os.path.abspath(docx_path)
            doc = word.Documents.Open(abs_path)

            fd, pdf_path = tempfile.mkstemp(suffix=".pdf")
            os.close(fd)

            doc.SaveAs(pdf_path, FileFormat=17)  # wdFormatPDF = 17
            doc.Close(SaveChanges=False)
            doc = None

            with open(pdf_path, "rb") as f:
                result = f.read()
        except Exception:
            result = None
        finally:
            if doc:
                try:
                    doc.Close(SaveChanges=False)
                except Exception:
                    pass
            if word:
                try:
                    word.Quit()
                except Exception:
                    pass
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass
            if pdf_path:
                try:
                    os.unlink(pdf_path)
                except Exception:
                    pass
        return result
