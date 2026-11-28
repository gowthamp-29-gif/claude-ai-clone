
from pypdf import PdfReader


def extract_pdf_text(uploaded_pdf):

    reader = PdfReader(uploaded_pdf)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text() or ""
        text += page_text + "\n"

    return text
