
import asyncio
from uuid import uuid4
from dataclasses import dataclass, field

from app.agent.memory import ConversationState


@dataclass
class ChatSession:

    state: ConversationState = field(
        default_factory=ConversationState
    )

    lock: asyncio.Lock = field(
        default_factory=asyncio.Lock
    )


sessions: dict[tuple[str, str], ChatSession] = {}


def get_chat_session(
    user_id: str,
    conversation_id: str | None = None
):

    if conversation_id is None:

        conversation_id = str(uuid4())

        key = (user_id, conversation_id)

        sessions[key] = ChatSession()

    else:

        key = (user_id, conversation_id)

        if key not in sessions:
            raise KeyError("Conversation not found")

    return conversation_id, sessions[key]
