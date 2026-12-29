import pymupdf
from pathlib import Path

def clean_page_text(text:str) -> str:
    """Remove the appended digital signature block from PDF text."""
    signature_marker = "Digitally signed by"

    if signature_marker in text:
        text = text.split(signature_marker,1)[0]
    return text.strip()

def extract_pdf_pages(pdf_path:str) -> list[dict]:
    pages = []
    pdf_path = Path(pdf_path)

    with pymupdf.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf,start=1):
            text = page.get_text ("text")
            text = clean_page_text(text)
            if text:
                pages.append({
                    "page_number" : page_number,
                    "text" : text,
                })
    return pages