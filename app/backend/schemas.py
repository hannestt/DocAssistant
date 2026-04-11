from pydantic import BaseModel, EmailStr


class IngestResponse(BaseModel):
    source: str
    chunks: int
    message: str


class QueryRequest(BaseModel):
    question: str
    source: str
    top_k: int = 5
    conversation_id: str | None = None


class ChunkResult(BaseModel):
    text: str
    source: str
    chunk_index: int
    score: float


class QueryResponse(BaseModel):
    answer: str
    intent: str
    chunks_used: int
    chunks: list[ChunkResult] = []
    conversation_id: str


class RegisterRequest(BaseModel):
    email: EmailStr
    name: str
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
