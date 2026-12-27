# Twiggy Genie — AI-Powered Food Delivery Agent

Built for India AI Open 2026 — AI Engineer, Build Track, Round 2.

## Overview

Twiggy Genie is an AI-powered conversational food ordering assistant that helps users discover restaurants, find suitable dishes, manage their carts, place orders, and track deliveries using natural-language conversations.

The system integrates a commerce backend, an authenticated Model Context Protocol (MCP) server, and an interactive web application.

## Features

- User registration, authentication and dietary profiles
- Restaurant and dish discovery across six cities
- Catalogue containing 120 restaurants and 3,000 dishes
- Dietary and allergen safety validation
- Restaurant filtering by price, cuisine, spice level, rating and estimated delivery time
- Conversational cart management
- Order preview and explicit confirmation
- Additional confirmation for orders above ₹2,000
- Order tracking and cancellation
- Accelerated order lifecycle simulation
- Multi-turn conversational agent
- Streaming tool activity and visible execution traces
- Interactive cart sidebar
- Automated evaluation runner

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Database | PostgreSQL, Neon |
| ORM | SQLAlchemy |
| Authentication | JWT, Argon2 |
| AI Model | Groq — openai/gpt-oss-20b |
| Agent Integration | MCP Python SDK |
| Transport | Streamable HTTP |
| Event Streaming | Server-Sent Events |

## Architecture

```text
React Web Application
        |
        | REST API / SSE
        v
FastAPI Genie Agent
        |
        | Groq LLM Tool Calling
        v
Authenticated MCP Client
        |
        | Streamable HTTP
        v
Twiggy MCP Server
        |
        v
Commerce Services
        |
        v
Neon PostgreSQL
```

## MCP Tools

The MCP server exposes eight authenticated tools:

| Tool | Description |
|---|---|
| search_restaurants | Discover restaurants matching user constraints |
| get_menu | Retrieve suitable restaurant dishes |
| add_to_cart | Add, update, remove or clear cart items |
| view_cart | Retrieve the current user's cart |
| preview_order | Generate an order preview and confirmation ID |
| place_order | Place an explicitly confirmed order |
| track_order | Retrieve order status and remaining ETA |
| cancel_order | Cancel an eligible order |

## Local Setup

### Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `backend/.env` file:

```env
DATABASE_URL=your_postgresql_connection_string
JWT_SECRET_KEY=your_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
MCP_SERVER_URL=http://127.0.0.1:8000/mcp
```

Initialize and seed the database:

```bash
python -m scripts.init_db
python -m scripts.seed_db
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

MCP endpoint: http://127.0.0.1:8000/mcp

### Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Open http://localhost:5173.

## Example Conversations

- Find spicy vegetarian food under ₹300 that arrives within 30 minutes.
- Suggest food without peanuts.
- Show me the menu.
- Add this dish to my cart.
- Make it two please.
- Preview my order.
- Yes.
- Track my latest order.
- Cancel my latest order.

## Evaluation

The evaluation runner uses the supplied dataset of 40 sample intents and creates independent authenticated users for each test case.

Run the evaluation:

```bash
cd backend
python -m scripts.evaluate_agent --limit 25
```

Generated reports:

- `backend/evaluation/results.json`
- `backend/evaluation/summary.json`

The runner records task outcomes, observed constraint violations, tool calls, latency and token usage. Semantic expectations requiring human judgement are marked for review rather than automatically counted as successful.

## Safety and Security

- JWT-based authentication
- User-specific cart and order ownership
- Server-side dietary and allergen validation
- Expiring order confirmation IDs
- Additional confirmation for high-value orders
- Untrusted catalogue descriptions excluded from agent tool responses
- Environment variables used for sensitive credentials

## Current Limitations

- Response latency depends on LLM API rate limits and sequential tool execution.
- Streaming currently focuses on tool activity rather than token-level text generation.
- Order delivery uses an accelerated three-minute simulation.
- Conversation state is maintained in memory.
- Some semantic evaluation criteria require manual review.
- Additional natural-language constraint enforcement and production hardening remain future improvements.

## Future Improvements

- Optimized agent execution and context management
- Persistent conversation memory
- Token-level response streaming
- Automatic order-status updates
- Stronger natural-language constraint validation
- Expanded automated testing and production deployment

## Author

Developed as an individual hackathon project for India AI Open 2026.
