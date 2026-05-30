from pathlib import Path
from pypdf import PdfReader


def load_pdfs_from_folder(folder_path: str):
    folder = Path(folder_path)
    documents = []

    for pdf_file in folder.glob("*.pdf"):
        reader = PdfReader(str(pdf_file))

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()

            if text:
                documents.append({
                    "document": pdf_file.name,
                    "page": page_number,
                    "text": text
                })

    return documents