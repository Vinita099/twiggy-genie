
from dataclasses import dataclass, field


@dataclass
class ConversationState:

    messages: list = field(default_factory=list)

    pending_confirmation_id: str | None = None

    requires_extra_confirmation: bool = False

    first_confirmation_received: bool = False


def clear_pending_confirmation(
    state: ConversationState
):

    state.pending_confirmation_id = None

    state.requires_extra_confirmation = False

    state.first_confirmation_received = False


def get_recent_messages(
    state: ConversationState,
    max_turns: int = 4
) -> list:

    clean_messages = []

    for message in state.messages:

        role = message.get("role")

        if role not in ("user", "assistant"):
            continue

        if message.get("tool_calls"):
            continue

        content = message.get("content")

        if not content:
            continue

        clean_messages.append({
            "role": role,
            "content": content
        })

    user_indices = [
        index
        for index, message in enumerate(clean_messages)
        if message["role"] == "user"
    ]

    if len(user_indices) > max_turns:
        start_index = user_indices[-max_turns]
        clean_messages = clean_messages[start_index:]

    return clean_messages
