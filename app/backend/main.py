import os
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from dotenv import load_dotenv

from .schemas import IngestResponse, QueryRequest, QueryResponse, ChunkResult
from .pipeline import ingest as pipeline_ingest, query as pipeline_query
from .agents import build_graph
from .embeddings import Embedder
from .vectorstore import QdrantStore
from .sandbox import CodeRunner

load_dotenv()

app = FastAPI(title="DocAssistant API", version="0.1.0")

UPLOAD_DIR = "/tmp/docassistant_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialise agent graph once at startup
_embedder = Embedder()
_vector_store = QdrantStore(
    host=os.getenv("QDRANT_HOST", "localhost"),
    port=int(os.getenv("QDRANT_PORT", 6333)),
)
_code_runner = CodeRunner()
_graph = build_graph(
    vector_store=_vector_store,
    embedder=_embedder,
    code_runner=_code_runner,
)


@app.get("/health")
def health():
    """Confirm the server is running."""
    return {"status": "ok"}


@app.post("/ingest", response_model=IngestResponse)
async def ingest(file: UploadFile = File(...)):
    """
    Upload and ingest a document.

    Accepts: PDF, Word (.docx), Excel (.xlsx), CSV
    Parses, chunks, embeds, and stores in Qdrant + Neo4j.
    """
    allowed = {".pdf", ".docx", ".xlsx", ".csv"}
    ext = Path(file.filename).suffix.lower()
    if ext not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {allowed}"
        )

    # Save uploaded file to disk
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    contents = await file.read()
    with open(file_path, "wb") as f:
        f.write(contents)

    try:
        result = pipeline_ingest(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return IngestResponse(
        source=result["source"],
        chunks=result["chunks"],
        message=f"Successfully ingested {result['source']} into {result['chunks']} chunks.",
    )


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    """
    Ask a question about an ingested document or spreadsheet.

    The Router Agent decides whether to use semantic search (Qdrant)
    or code execution (E2B sandbox) based on the question and file type.
    """
    try:
        final_state = _graph.invoke({
            "question": request.question,
            "source": request.source,
            "intent": None,
            "retrieved_chunks": None,
            "analysis_result": None,
            "answer": None,
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    chunks = final_state.get("retrieved_chunks") or []
    chunk_results = [
        ChunkResult(
            text=c["text"],
            source=c["source"],
            chunk_index=c["chunk_index"],
            score=c["score"],
        )
        for c in chunks
    ]

    return QueryResponse(
        answer=final_state["answer"],
        intent=final_state["intent"],
        chunks_used=len(chunks),
        chunks=chunk_results,
    )
