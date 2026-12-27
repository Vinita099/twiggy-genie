
from contextvars import ContextVar
from contextlib import contextmanager

import jwt

from starlette.responses import JSONResponse

from app.database import SessionLocal
from app.models import User
from app.core.security import decode_access_token


current_user_id = ContextVar(
    "mcp_user_id",
    default=None
)


class MCPAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if (
            scope["type"] != "http"
            or scope["path"].rstrip("/") != "/mcp"
        ):
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))

        authorization = headers.get(
            b"authorization", b""
        ).decode("latin-1")

        scheme, _, token = authorization.partition(" ")

        if scheme.lower() != "bearer" or not token.strip():
            await self.unauthorized(scope, receive, send)
            return

        try:
            user_id = decode_access_token(token.strip())

        except jwt.InvalidTokenError:
            await self.unauthorized(scope, receive, send)
            return

        context_token = current_user_id.set(user_id)

        try:
            await self.app(scope, receive, send)

        finally:
            current_user_id.reset(context_token)

    async def unauthorized(self, scope, receive, send):

        response = JSONResponse(
            {"detail": "Invalid or expired bearer token"},
            status_code=401,
            headers={"WWW-Authenticate": "Bearer"}
        )

        await response(scope, receive, send)


@contextmanager
def authenticated_session():

    user_id = current_user_id.get()

    if not user_id:
        raise PermissionError("Authentication required")

    db = SessionLocal()

    try:
        user = db.get(User, user_id)

        if user is None:
            raise PermissionError("User not found")

        yield db, user

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
