
from pypdf import PdfReader
from app.text_cleaner import clean_text


def extract_text_from_pdf(file_path):
    
    try:
        reader = PdfReader(file_path, strict=True)
    except Exception as error:
        raise ValueError(
            "Invalid or corrupted PDF file."
        ) from error


    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text()

        if page_text:
            page_text = clean_text(page_text)

            if page_text.strip():
                documents.append({
                    "text": page_text,
                    "source": str(file_path),
                    "page": page_number
                })

    if not documents:
        raise ValueError(
            "PDF contains no extractable text."
        )

    return documents
