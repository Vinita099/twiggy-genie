
from typing import Any
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )

    conversation_id: str | None = Field(
        default=None,
        max_length=100
    )


class ToolCallResponse(BaseModel):

    tool: str

    arguments: dict[str, Any]

    result: dict[str, Any]


class ChatResponse(BaseModel):

    conversation_id: str

    reply: str

    tool_calls: list[ToolCallResponse]
