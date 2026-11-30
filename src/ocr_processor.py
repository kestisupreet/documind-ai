
import fitz
import pytesseract

from PIL import Image
from io import BytesIO
from langchain_core.documents import Document


def extract_scanned_pdf(pdf_path):

    pdf = fitz.open(pdf_path)

    documents = []

    for page_number, page in enumerate(pdf):

        # Convert PDF page into image
        pix = page.get_pixmap(
            matrix=fitz.Matrix(2, 2)
        )

        image_bytes = pix.tobytes("png")

        image = Image.open(
            BytesIO(image_bytes)
        )

        # Extract handwritten/printed text using OCR
        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        documents.append(
            Document(
                page_content=extracted_text,
                metadata={"page": page_number + 1}
            )
        )

        print(f"Processed page {page_number + 1}/{len(pdf)}")

    pdf.close()

    return documents
