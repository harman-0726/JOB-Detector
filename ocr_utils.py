"""
ocr_utils.py
------------
Extracts text from an uploaded job-post image (screenshot, poster, etc.)
using Tesseract OCR through the pytesseract library.

Requirements:
    - Tesseract OCR engine installed on the system (see README.md)
    - pip packages: pytesseract, pillow
"""

from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ---------------------------------------------------------------------
# WINDOWS USERS: pytesseract only calls the Tesseract OCR *engine* -
# it does not install it. If you get "TesseractNotFoundError", it means
# the Tesseract program itself isn't installed / isn't on your PATH.
#
# 1. Install it from: https://github.com/UB-Mannheim/tesseract/wiki
# 2. Uncomment the line below and set it to your install path
#    (this is the default path the installer uses):
#
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
#
# macOS (brew install tesseract) and Linux (apt install tesseract-ocr)
# usually don't need this - the binary is already on PATH after install.
# ---------------------------------------------------------------------


def extract_text_from_image(image_file) -> str:
    """
    Extract text from an image file.

    Args:
        image_file: a file-like object (e.g. from Streamlit's file_uploader)

    Returns:
        str: extracted text (empty string if nothing detected)
    """
    image = Image.open(image_file)

    # Convert to grayscale - improves OCR accuracy on most job-post screenshots
    image = image.convert("L")

    text = pytesseract.image_to_string(image)
    return text.strip()
