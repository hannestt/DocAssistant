import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from .models import Conversation, Message, User


async def create_user(
    db: AsyncSession,
    email: str,
    name: str,
    password_hash: str,
    role: str = "guest",
) -> User:
    """Insert a new user and return the row."""
    user = User(
        id=str(uuid.uuid4()),
        email=email,
        name=name,
        password_hash=password_hash,
        role=role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def get_user_by_email(
    db: AsyncSession, email: str
) -> User | None:
    """Return a user by email, or None if not found."""
    result = await db.execute(
        select(User).where(User.email == email)
    )
    return result.scalars().first()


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
