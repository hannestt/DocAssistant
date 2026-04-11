import os
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from dotenv import load_dotenv

from .schemas import (
    IngestResponse, QueryRequest, QueryResponse, ChunkResult,
    RegisterRequest, LoginRequest, UserResponse,
)
from .pipeline import ingest as pipeline_ingest
from .agents import build_graph
from .embeddings import Embedder
from .vectorstore import QdrantStore
from .sandbox import CodeRunner
from .database import (
    get_db, init_db, create_conversation, save_message, get_history,
    create_user, get_user_by_email,
)
from .auth import hash_password, verify_password

load_dotenv()

app = FastAPI(title="DocAssistant API", version="0.1.0")

_raw_origins = os.getenv("ALLOWED_ORIGIN", "http://localhost:3000")
_allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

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


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/health")
def health():
    """Confirm the server is running."""
    return {"status": "ok"}


@app.post("/auth/register", response_model=UserResponse, status_code=201)
async def register(
    request: RegisterRequest, db: AsyncSession = Depends(get_db)
):
    """Create a new user account (role defaults to 'guest')."""
    existing = await get_user_by_email(db, request.email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = await create_user(
        db,
        email=request.email,
        name=request.name,
        password_hash=hash_password(request.password),
    )
    return UserResponse(
        id=user.id, email=user.email, name=user.name, role=user.role
    )


@app.post("/auth/login", response_model=UserResponse)
async def login(
    request: LoginRequest, db: AsyncSession = Depends(get_db)
):
    """Verify credentials and return user info."""
    user = await get_user_by_email(db, request.email)
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=401, detail="Invalid email or password"
        )
    return UserResponse(
        id=user.id, email=user.email, name=user.name, role=user.role
    )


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

    spreadsheet_extensions = {".xlsx", ".csv"}
    if ext in spreadsheet_extensions:
        # Spreadsheets are not indexed — the Analysis Agent reads the file directly
        return IngestResponse(
            source=file_path,
            chunks=0,
            message=f"Spreadsheet ready for analysis: {file.filename}",  # noqa: E501
        )

    try:
        result = pipeline_ingest(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return IngestResponse(
        source=result["source"],
        chunks=result["chunks"],
        message=(
            f"Successfully ingested {result['source']}"
            f" into {result['chunks']} chunks."
        ),
    )


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest, db: AsyncSession = Depends(get_db)):
    """
    Ask a question about an ingested document or spreadsheet.

    Pass conversation_id to continue an existing conversation.
    A new conversation_id is created automatically if omitted.
    """
    # 1. Get or create conversation
    if request.conversation_id:
        conv_id = request.conversation_id
    else:
        conv_id = await create_conversation(db)

    # 2. Load history
    history = await get_history(db, conv_id)

    # 3. Run agent graph
    try:
        final_state = _graph.invoke({
            "question": request.question,
            "source": request.source,
            "intent": None,
            "retrieved_chunks": None,
            "analysis_result": None,
            "answer": None,
            "history": history,
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 4. Persist messages
    await save_message(db, conv_id, "user", request.question)
    await save_message(db, conv_id, "assistant", final_state["answer"])

    # 5. Return answer + conversation_id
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
        conversation_id=conv_id,
    )
