from app.ingestion.extractor import extract_pdf_pages
from pathlib import Path

pdf_directory = Path("data/raw")

checks = {
    "HR_policy.pdf": [2, 3],
    "HR_Handbook.pdf": [2, 3],
    "staff_policypdf.pdf": [2, 3],
}

for filename, target_pages in checks.items():

    pdf_path = pdf_directory / filename
    pages = extract_pdf_pages(str(pdf_path))

    print("\n" + "=" * 70)
    print("PDF:", filename)

    for page in pages:
        if page["page_number"] in target_pages:
            print("\n" + "-" * 50)
            print("PAGE:", page["page_number"])
            print("EXTRACTED TEXT:")
            print(repr(page["text"][:1500]))
