import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from .models import Conversation, Message


async def create_conversation(db: AsyncSession) -> str:
    """Insert a new conversation row and return its ID."""
    conv = Conversation(id=str(uuid.uuid4()))
    db.add(conv)
    await db.commit()
    return conv.id


async def save_message(
    db: AsyncSession,
    conversation_id: str,
    role: str,
    content: str,
) -> None:
    """Append a message to an existing conversation."""
    msg = Message(
        id=str(uuid.uuid4()),
        conversation_id=conversation_id,
        role=role,
        content=content,
    )
    db.add(msg)
    await db.commit()


async def get_history(
    db: AsyncSession,
    conversation_id: str,
    last_n: int = 6,
) -> list[dict]:
    """
    Return the last N messages for a conversation.
    Format matches what the LLM expects: [{ role, content }, ...]
    """
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    messages = result.scalars().all()
    recent = messages[-last_n:]
    return [{"role": m.role, "content": m.content} for m in recent]
