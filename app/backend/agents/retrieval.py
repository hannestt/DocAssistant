from .state import AgentState

# Will be injected by graph.py at build time
_vector_store = None
_embedder = None


def set_dependencies(vector_store, embedder) -> None:
    global _vector_store, _embedder
    _vector_store = vector_store
    _embedder = embedder


def retrieval_agent(state: AgentState) -> dict:
    """
    Retrieves relevant chunks from Qdrant for the user's question.

    Reads:  state['question'], state['source']
    Writes: state['retrieved_chunks']
    """
    query_vector = _embedder.embed_query(state["question"])
    chunks = _vector_store.search(
        query_vector=query_vector,
        top_k=5,
        source_filter=state.get("source"),
    )
    return {"retrieved_chunks": chunks}
