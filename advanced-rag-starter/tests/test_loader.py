import pytest
from app.ingestion.loader import extract_text

def test_text_file_is_decoded():
    assert extract_text("notes.txt", b"Hello RAG") == "Hello RAG"

def test_unsupported_extension_raises():
    with pytest.raises(ValueError):
        extract_text("file.exe", b"anything")

def test_empty_text_raises():
    with pytest.raises(ValueError):
        extract_text("empty.md", b"   ")
