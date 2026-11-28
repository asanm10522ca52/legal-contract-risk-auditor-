
import fitz
import pytesseract
import os
from PIL import Image
from io import BytesIO

# Standard Windows Tesseract installation path
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def extract_text_from_pdf(pdf_file):

    try:
        document = fitz.open(
            stream=pdf_file.getvalue(),
            filetype="pdf"
        )

        extracted_text = ""

        for page_number, page in enumerate(document):

            text = page.get_text("text").strip()

            # Use OCR when the PDF page has no readable text
            if len(text) < 30:

                if not os.path.exists(
                    pytesseract.pytesseract.tesseract_cmd
                ):
                    return (
                        "OCR_ERROR: Tesseract is not installed "
                        "or its path is incorrect."
                    )

                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )

                image = Image.open(
                    BytesIO(pix.tobytes("png"))
                )

                text = pytesseract.image_to_string(
                    image,
                    lang="eng"
                )

            extracted_text += (
                f"\n--- Page {page_number + 1} ---\n"
                + text
                + "\n"
            )

        document.close()

        if not extracted_text.strip():
            return "No readable text found."

        return extracted_text

    except Exception as e:
        return f"PDF extraction error: {str(e)}"
