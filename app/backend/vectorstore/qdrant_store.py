import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointStruct,
    VectorParams,
)

COLLECTION_NAME = "documents"
VECTOR_DIM = 1024  # BAAI/bge-large-en-v1.5


class QdrantStore:
    """
    Manages all interactions with the Qdrant vector database.

    Handles:
    - Collection creation
    - Upserting embedded chunks
    - Semantic search (with optional source filter)
    - Deleting a document's chunks

    Usage:
        store = QdrantStore(host='localhost', port=6333)
        store.upsert_chunks(embedded_chunks)
        results = store.search(query_vector, top_k=5)
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6333,
        collection_name: str = COLLECTION_NAME,
        vector_dim: int = VECTOR_DIM,
    ) -> None:
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = collection_name
        self.vector_dim = vector_dim
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        """Create the collection if it does not already exist."""
        existing = {
            c.name for c in self.client.get_collections().collections
        }
        if self.collection_name not in existing:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_dim,
                    distance=Distance.COSINE,
                ),
            )

    def upsert_chunks(self, chunks: list[dict]) -> int:
        """
        Upsert a list of embedded chunks into Qdrant.

        Each chunk must have 'embedding', 'source', 'format',
        'chunk_index', 'total_chunks', 'text'.
        IDs are deterministic (source + chunk_index) so
        re-uploading the same document overwrites cleanly.

        Returns the number of points upserted.
        """
        points = [self._chunk_to_point(c) for c in chunks]
        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )
        return len(points)

    def search(
        self,
        query_vector: list[float],
        top_k: int = 5,
        source_filter: str | None = None,
    ) -> list[dict]:
        """
        Search for the most relevant chunks.

        Args:
            query_vector: Embedded query from Embedder.embed_query().
            top_k: Number of results to return.
            source_filter: Restrict results to this source filename.

        Returns:
            List of dicts: { text, source, chunk_index, score }
        """
        payload_filter = None
        if source_filter:
            payload_filter = Filter(
                must=[
                    FieldCondition(
                        key="source",
                        match=MatchValue(value=source_filter),
                    )
                ]
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=payload_filter,
            limit=top_k,
            with_payload=True,
        ).points

        return [
            {
                "text": r.payload["text"],
                "source": r.payload["source"],
                "chunk_index": r.payload["chunk_index"],
                "score": round(r.score, 4),
            }
            for r in results
        ]

    def delete_document(self, source: str) -> int:
        """
        Delete all chunks belonging to a document.

        Args:
            source: The source filename (e.g. 'report.pdf').

        Returns:
            Number of points deleted.
        """
        before = self.client.count(
            collection_name=self.collection_name
        ).count
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(
                            key="source",
                            match=MatchValue(value=source),
                        )
                    ]
                )
            ),
        )
        after = self.client.count(
            collection_name=self.collection_name
        ).count
        return before - after

    @staticmethod
    def _chunk_to_point(chunk: dict) -> PointStruct:
        point_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"{chunk['source']}::{chunk['chunk_index']}",
            )
        )
        return PointStruct(
            id=point_id,
            vector=chunk["embedding"],
            payload={
                "text": chunk["text"],
                "source": chunk["source"],
                "format": chunk["format"],
                "chunk_index": chunk["chunk_index"],
                "total_chunks": chunk["total_chunks"],
            },
        )
