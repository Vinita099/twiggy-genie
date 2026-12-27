
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.genie import (
    ChatRequest,
    ChatResponse
)

from app.agent.session_manager import get_chat_session
from app.agent.orchestrator import run_agent

import asyncio

from fastapi.responses import StreamingResponse
from app.agent.events import format_sse


router = APIRouter(
    prefix="/api/genie",
    tags=["Genie AI"]
)

bearer_scheme = HTTPBearer()

logger = logging.getLogger(__name__)


@router.post("/chat", response_model=ChatResponse)
async def chat_with_genie(
    request: ChatRequest,

    user: User = Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:

        conversation_id, session = get_chat_session(
            user_id=str(user.id),
            conversation_id=request.conversation_id
        )

    except KeyError:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    async with session.lock:

        try:

            result = await run_agent(
                user_message=message,
                token=credentials.credentials,
                state=session.state
            )

        except Exception:

            logger.exception("Genie agent execution failed")

            raise HTTPException(
                status_code=502,
                detail="Genie could not complete your request. "
                       "Please check your cart or orders "
                       "before retrying."
            )

    return ChatResponse(
        conversation_id=conversation_id,
        reply=result["reply"],
        tool_calls=result["tool_calls"]
    )

    
@router.post("/chat/stream")
async def stream_chat_with_genie(
    request: ChatRequest,
    user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        conversation_id, session = get_chat_session(
            user_id=str(user.id),
            conversation_id=request.conversation_id
        )

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    queue = asyncio.Queue()

    async def on_event(event_type, data):
        await queue.put((event_type, data))

    async def execute_agent():

        try:
            async with session.lock:

                result = await run_agent(
                    user_message=message,
                    token=credentials.credentials,
                    state=session.state,
                    on_event=on_event
                )

            await queue.put((
                "final",
                {
                    "conversation_id": conversation_id,
                    "reply": result["reply"],
                    "tool_calls": result["tool_calls"]
                }
            ))

        except Exception:

            logger.exception("Streaming agent failed")

            await queue.put((
                "error",
                {
                    "message": (
                        "Genie could not complete your request. "
                        "Please check your cart or orders "
                        "before retrying."
                    )
                }
            ))

        finally:
            await queue.put(None)

    async def event_generator():

        task = asyncio.create_task(execute_agent())

        try:
            yield format_sse(
                "session",
                {"conversation_id": conversation_id}
            )

            while True:

                try:
                    event = await asyncio.wait_for(
                        queue.get(),
                        timeout=15
                    )

                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
                    continue

                if event is None:
                    break

                event_type, data = event

                yield format_sse(event_type, data)

        finally:
            if not task.done():
                task.cancel()

            await asyncio.gather(
                task,
                return_exceptions=True
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

