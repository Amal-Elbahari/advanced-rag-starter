import pytest
from app.ingestion.chunker import split_text

def test_empty_text_returns_empty_list():
    assert split_text("   ") == []

def test_text_is_split_into_chunks():
    text = " ".join(["word"] * 100)
    chunks = split_text(text, chunk_size=80, overlap=10)
    assert len(chunks) > 1
    assert all(len(chunk) <= 80 for chunk in chunks)

def test_invalid_overlap_raises():
    with pytest.raises(ValueError):
        split_text("hello world", chunk_size=10, overlap=10)
