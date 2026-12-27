

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router
from app.routes.restaurants import router as restaurant_router
from app.routes.cart import router as cart_router
from app.routes.orders import router as order_router
from app.routes.genie import router as genie_router

from app.mcp_server.server import mcp
from app.mcp_server.auth import MCPAuthMiddleware

import app.mcp_server.tools



mcp_app = mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):

    async with mcp.session_manager.run():

        print("Twiggy MCP server started")

        yield

        print("Twiggy MCP server stopped")


app = FastAPI(
    title="Twiggy Commerce API",
    description="Commerce backend for Twiggy and Genie AI",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(MCPAuthMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(auth_router)
app.include_router(restaurant_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(genie_router)


@app.get("/")
def root():

    return {
        "message": "Welcome to Twiggy Commerce API"
    }


@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "service": "twiggy-backend"
    }


# Keep this mount after all REST API routes.

app.mount("/", mcp_app)
