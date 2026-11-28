"""PDF parsing module for MatchLens with text extraction and scanned PDF detection."""
import io
from typing import Dict, Any, Union
from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PDFParsingError(Exception):
    """Raised when PDF cannot be read or lacks extractable text."""
    pass


def extract_text_from_pdf(pdf_input: Union[bytes, io.BytesIO, str]) -> Dict[str, Any]:
    """
    Extracts text from a PDF document.
    
    Args:
        pdf_input: File path (str), raw bytes, or BytesIO buffer.
        
    Returns:
        Dict containing:
            - text: Extracted plain text string.
            - num_pages: Total number of pages.
            - is_scanned_or_empty: True if pages had virtually no extractable text.
            - warning: Warning message if scanned/empty.
            
    Raises:
        PDFParsingError: If file is corrupted, encrypted, or invalid.
    """
    try:
        if isinstance(pdf_input, str):
            reader = PdfReader(pdf_input)
        elif isinstance(pdf_input, bytes):
            reader = PdfReader(io.BytesIO(pdf_input))
        elif isinstance(pdf_input, io.BytesIO):
            reader = PdfReader(pdf_input)
        else:
            raise PDFParsingError("Unsupported input type for PDF extraction.")

        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception:
                raise PDFParsingError("PDF is password protected. Please provide an unencrypted PDF or paste plain text.")

        num_pages = len(reader.pages)
        if num_pages == 0:
            return {
                "text": "",
                "num_pages": 0,
                "is_scanned_or_empty": True,
                "warning": "The uploaded PDF has 0 pages."
            }

        extracted_pages = []
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            extracted_pages.append(page_text.strip())

        full_text = "\n\n".join(extracted_pages).strip()
        char_count = len(full_text)
        words = full_text.split()

        # Check if PDF appears to be a scanned image without an OCR layer
        is_scanned = (char_count < 40 or len(words) < 10)

        warning = None
        if is_scanned:
            warning = (
                "The uploaded PDF contains little or no extractable digital text (likely a scanned image). "
                "Please paste plain text or upload a text-layer searchable PDF."
            )

        return {
            "text": full_text,
            "num_pages": num_pages,
            "is_scanned_or_empty": is_scanned,
            "warning": warning
        }

    except PdfReadError as e:
        raise PDFParsingError(f"Corrupted or invalid PDF file: {str(e)}")
    except Exception as e:
        if isinstance(e, PDFParsingError):
            raise
        raise PDFParsingError(f"Failed to parse PDF document: {str(e)}")

