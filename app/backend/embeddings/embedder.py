from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-large-en-v1.5"
QUERY_PREFIX = "Represent this sentence: "


class Embedder:
    """
    Wraps the sentence-transformers model for embedding document chunks and queries.

    The model is loaded once on instantiation and reused for all calls.
    First instantiation downloads the model (~1.3GB) and caches it locally.

    Usage:
        embedder = Embedder()
        chunks = embedder.embed_chunks(chunks)       # adds 'embedding' key to each chunk
        vector = embedder.embed_query("What is...") # returns a single vector
    """

    def __init__(self, model_name: str = MODEL_NAME) -> None:
        self.model = SentenceTransformer(model_name)
        self.dimensions = self.model.get_sentence_embedding_dimension()

    def embed_chunks(self, chunks: list[dict], batch_size: int = 32) -> list[dict]:
        """
        Embed a list of chunk dicts in-place.
        Adds an 'embedding' key (list of floats) to each chunk.

        Args:
            chunks: Output of chunk_document().
            batch_size: Number of chunks to embed per batch.

        Returns:
            The same list with 'embedding' added to each chunk.
        """
        texts = [chunk["text"] for chunk in chunks]
        vectors = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
        )

        for chunk, vector in zip(chunks, vectors):
            chunk["embedding"] = vector.tolist()

        return chunks

    def embed_query(self, query: str) -> list[float]:
        """
        Embed a single query string.
        BGE models perform better with a prefix for queries.

        Args:
            query: The user's question or search string.

        Returns:
            A normalized vector as a list of floats.
        """
        prefixed = f"{QUERY_PREFIX}{query}"
        vector = self.model.encode(prefixed, normalize_embeddings=True)
        return vector.tolist()
