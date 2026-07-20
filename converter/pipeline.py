import os
import uuid
from converter import md_parser, docx_builder
from config import OUTPUT_DIR


def convert_to_docx(md_content: str, filename: str = None) -> str:
    blocks = md_parser.parse(md_content)
    doc = docx_builder.build(blocks)
    if not filename:
        filename = f"{uuid.uuid4().hex}.docx"
    if not filename.endswith(".docx"):
        filename += ".docx"
    output_path = os.path.join(OUTPUT_DIR, filename)
    doc.save(output_path)
    return output_path


def convert_to_pdf(md_content: str, filename: str = None) -> str | None:
    docx_path = convert_to_docx(md_content, filename)
    from pdf.backend import get_backend
    backend = get_backend()
    pdf_bytes = backend.convert(docx_path, md_content=md_content)
    if pdf_bytes is None:
        return None
    pdf_filename = (filename or "output").replace(".docx", ".pdf")
    if not pdf_filename.endswith(".pdf"):
        pdf_filename += ".pdf"
    pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)
    with open(pdf_path, "wb") as f:
        f.write(pdf_bytes)
    return pdf_path
