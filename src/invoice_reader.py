
import os
from io import BytesIO

import pymupdf
import pytesseract

from PIL import (
    Image,
    ImageOps,
    ImageEnhance,
    ImageFilter
)

from dotenv import load_dotenv


# --------------------------------------------------
# 1. TESSERACT CONFIGURATION
# --------------------------------------------------

load_dotenv()

tesseract_path = os.getenv("TESSERACT_CMD")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path


OCR_CONFIG = "--oem 3 --psm 6"
OCR_REGION_CONFIG = "--oem 3 --psm 11"


# --------------------------------------------------
# 2. IMAGE PREPROCESSING
# --------------------------------------------------

def preprocess_image(image):
    image = ImageOps.exif_transpose(image)
    image = ImageOps.grayscale(image)

    if image.width < 2000:
        scale = 2000 / image.width

        image = image.resize(
            (2000, int(image.height * scale)),
            Image.Resampling.LANCZOS
        )

    image = ImageOps.autocontrast(image, cutoff=1)
    image = ImageEnhance.Contrast(image).enhance(1.5)

    image = image.filter(
        ImageFilter.MedianFilter(size=3)
    )

    image = image.filter(
        ImageFilter.UnsharpMask(
            radius=2,
            percent=150,
            threshold=3
        )
    )

    return image


# --------------------------------------------------
# 3. REMOVE DUPLICATE OCR LINES
# --------------------------------------------------

def combine_ocr_text(*text_blocks):
    """
    Combine OCR results while removing repeated lines.
    """

    combined_lines = []
    seen_lines = set()

    for block in text_blocks:
        for line in block.splitlines():

            cleaned = line.strip()

            if not cleaned:
                continue

            normalized = cleaned.lower()

            if normalized not in seen_lines:
                seen_lines.add(normalized)
                combined_lines.append(cleaned)

    return "\n".join(combined_lines)


# --------------------------------------------------
# 4. MULTI-PASS IMAGE OCR
# --------------------------------------------------

def extract_image_text(image_bytes):
    """
    Perform full-page OCR and additional OCR on
    the lower financial section of an invoice.
    """

    try:
        original_image = Image.open(
            BytesIO(image_bytes)
        )

        image = preprocess_image(original_image)

        # Pass 1: Full invoice.
        full_text = pytesseract.image_to_string(
            image,
            lang="eng",
            config=OCR_CONFIG
        )

        # Pass 2: Lower 45% of invoice.
        width, height = image.size

        lower_region = image.crop(
            (0, int(height * 0.55), width, height)
        )

        lower_text = pytesseract.image_to_string(
            lower_region,
            lang="eng",
            config=OCR_REGION_CONFIG
        )

        # Pass 3: Focus on the right-hand financial
        # summary area in the lower portion.
        financial_region = image.crop(
            (
                int(width * 0.35),
                int(height * 0.55),
                width,
                height
            )
        )

        financial_text = pytesseract.image_to_string(
            financial_region,
            lang="eng",
            config=OCR_REGION_CONFIG
        )

        return combine_ocr_text(
            full_text,
            lower_text,
            financial_text
        )

    except Exception as error:
        raise RuntimeError(
            f"Image OCR failed: {error}"
        ) from error


# --------------------------------------------------
# 5. PDF TEXT EXTRACTION WITH OCR FALLBACK
# --------------------------------------------------

def extract_pdf_text(file_bytes):
    """
    Extract digital PDF text.
    Use multi-pass OCR when a page has insufficient
    embedded text.
    """

    extracted_pages = []

    try:
        with pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        ) as pdf_document:

            for page_number, page in enumerate(pdf_document):

                page_text = page.get_text("text").strip()

                meaningful_characters = sum(
                    character.isalnum()
                    for character in page_text
                )

                if meaningful_characters >= 20:

                    extraction_method = "PDF text"

                else:

                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(300 / 72, 300 / 72),
                        colorspace=pymupdf.csRGB,
                        alpha=False
                    )

                    image = Image.frombytes(
                        "RGB",
                        [pix.width, pix.height],
                        pix.samples
                    )

                    image_buffer = BytesIO()

                    image.save(
                        image_buffer,
                        format="PNG"
                    )

                    page_text = extract_image_text(
                        image_buffer.getvalue()
                    )

                    extraction_method = "OCR"

                extracted_pages.append(
                    f"\n--- Page {page_number + 1} "
                    f"({extraction_method}) ---\n"
                    f"{page_text}"
                )

        return "\n".join(extracted_pages).strip()

    except Exception as error:
        raise RuntimeError(
            f"PDF extraction failed: {error}"
        ) from error


# --------------------------------------------------
# 6. UNIVERSAL INVOICE EXTRACTION
# --------------------------------------------------

def extract_invoice_text(file_bytes, file_type):
    """
    Extract text from PDF, JPG and PNG invoices.
    """

    if file_type == "application/pdf":
        return extract_pdf_text(file_bytes)

    elif file_type in (
        "image/png",
        "image/jpeg",
        "image/jpg"
    ):
        return extract_image_text(file_bytes)

    else:
        raise ValueError(
            f"Unsupported file format: {file_type}"
        )
