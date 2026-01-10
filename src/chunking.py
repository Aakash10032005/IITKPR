def chunk_text(
    text: str,
    chunk_size: int = 800,
    overlap: int = 200
):
    """
    Deterministic word-based chunking with overlap.
    Preserves order implicitly.
    """
    words = text.split()
    chunks = []

    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks
