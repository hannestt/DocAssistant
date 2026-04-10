"""
End-to-end ingestion and query pipeline.

ingest(file_path) — parse → chunk → embed → Qdrant + Neo4j
query(question)   — embed query → Qdrant search → ranked chunks
"""

import os
import uuid
from pathlib import Path

from dotenv import load_dotenv

from .parsing import parse_document
from .chunking import chunk_document
from .embeddings import Embedder
from .vectorstore import QdrantStore
from .graphstore import Neo4jStore, EntityExtractor

load_dotenv()


def _make_pipeline():
    """Initialise all pipeline components from environment variables."""
    embedder = Embedder()
    vector_store = QdrantStore(
        host=os.getenv("QDRANT_HOST", "localhost"),
        port=int(os.getenv("QDRANT_PORT", 6333)),
    )
    graph_store = Neo4jStore(
        uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        user=os.getenv("NEO4J_USER", "neo4j"),
        password=os.getenv("NEO4J_PASSWORD", ""),
    )
    extractor = EntityExtractor()
    return embedder, vector_store, graph_store, extractor


# Module-level singletons — initialised once on first import
_embedder, _vector_store, _graph_store, _extractor = _make_pipeline()


def ingest(file_path: str) -> dict:
    """
    Ingest a document through the full pipeline.

    Parses, chunks, embeds, and stores in Qdrant (semantic search)
    and Neo4j (entity graph).

    Args:
        file_path: Path to a PDF or Word (.docx) file.

    Returns:
        { 'source': filename, 'chunks': int }
    """
    parsed = parse_document(file_path)

    if parsed["type"] != "document":
        raise ValueError(
            f"ingest() only handles PDF/Word. "
            f"For spreadsheets use the Analysis Agent directly."
        )

    chunks = chunk_document(parsed)
    chunks = _embedder.embed_chunks(chunks)
    _vector_store.upsert_chunks(chunks)

    extractions = _extractor.extract_all(chunks)
    for extraction in extractions:
        _graph_store.store_extraction(extraction)

    return {"source": parsed["source"], "chunks": len(chunks)}


def query(
    question: str,
    source: str | None = None,
    top_k: int = 5,
) -> list[dict]:
    """
    Retrieve the most relevant chunks for a question.

    Args:
        question: The user's question.
        source: Optional filename to restrict search to one document.
        top_k: Number of results to return.

    Returns:
        List of { text, source, chunk_index, score }
    """
    query_vector = _embedder.embed_query(question)
    return _vector_store.search(
        query_vector=query_vector,
        top_k=top_k,
        source_filter=source,
    )
