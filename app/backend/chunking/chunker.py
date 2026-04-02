from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def chunk_document(
    parsed_doc: dict,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    """
    Split a parsed document into overlapping text chunks.

    Only handles 'document' type (PDF, Word).
    Tabular data (Excel, CSV) is not chunked — it goes directly to the Analysis Agent.

    Args:
        parsed_doc: Output of parse_document() with type='document'.
        chunk_size: Target number of characters per chunk.
        chunk_overlap: Number of characters shared between adjacent chunks.

    Returns:
        List of chunk dicts:
        {
            'text': str,
            'source': str,
            'format': str,
            'chunk_index': int,
            'total_chunks': int,
        }
    """
    if parsed_doc["type"] != "document":
        raise ValueError(
            f"chunk_document only handles 'document' type, got '{parsed_doc['type']}'"
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    texts = splitter.split_text(parsed_doc["content"])

    return [
        {
            "text": text,
            "source": parsed_doc["source"],
            "format": parsed_doc["format"],
            "chunk_index": i,
            "total_chunks": len(texts),
        }
        for i, text in enumerate(texts)
    ]
