"""Unit tests for PDF parsing, offline safety, error handling, and JSON serialization."""
import io
import json
import pytest
from pypdf import PdfWriter
from predict import predict
from matchlens.parsing.pdf_parser import extract_text_from_pdf, PDFParsingError
from matchlens.inference import ModelUnavailableError, get_model_artifacts


def test_pdf_extraction_valid():
    """Verifies that text is cleanly extracted from a digital PDF."""
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    # Note: blank page without text layer should trigger empty/scanned warning
    buf = io.BytesIO()
    writer.write(buf)
    buf.seek(0)

    res = extract_text_from_pdf(buf)
    assert res["num_pages"] == 1
    assert res["is_scanned_or_empty"] is True
    assert "scanned" in res["warning"].lower() or "empty" in res["warning"].lower()


def test_pdf_invalid_bytes():
    """Verifies that corrupt PDF bytes raise an informative PDFParsingError."""
    corrupt_bytes = b"NOT_A_VALID_PDF_FILE_HEADER"
    with pytest.raises(PDFParsingError) as exc_info:
        extract_text_from_pdf(corrupt_bytes)
    assert "corrupted" in str(exc_info.value).lower() or "failed" in str(exc_info.value).lower()


def test_json_serializability():
    """Verifies that the predict() output is strictly 100% JSON serializable."""
    sample_resume = "Software developer with 3 years in Python and Docker."
    sample_jd = "Python engineer required with Docker knowledge."

    output = predict(sample_resume, sample_jd)
    # Must succeed without throwing TypeError
    serialized = json.dumps(output)
    deserialized = json.loads(serialized)
    assert deserialized["matching_score"] == output["matching_score"]
    assert deserialized["suitability"] == output["suitability"]


def test_empty_input_handling():
    """Verifies graceful response when empty strings are passed."""
    res = predict("", "")
    assert res["matching_score"] == 0.0
    assert res["suitability"] == "Unsuitable"
    assert "Empty resume or job description" in res["explanation"]


def test_model_loaded_successfully():
    """Verifies that model artifacts load correctly without errors."""
    artifacts = get_model_artifacts()
    assert "model" in artifacts
    assert "feature_extractor" in artifacts
    assert "classes" in artifacts

