# System Architecture

## Architecture Diagram

```text
React Frontend
      |
   REST / SSE
      |
FastAPI Genie Agent <--> Groq LLM
      |
Authenticated MCP Client
      |
Streamable HTTP
      |
MCP Server (8 tools)
      |
Commerce Services
      |
Neon PostgreSQL
```

## Data Model

- User: authentication, location, diet, allergens and budget.
- Restaurant: location, cuisine, rating and availability.
- Dish: restaurant reference, price, allergens and dietary metadata.
- CartItem: user, dish and quantity.
- OrderConfirmation: user, cart hash, expiry and confirmation state.
- Order: user, restaurant, total, status and ETA.
- OrderItem: purchased dish and price snapshot.

## Design Trade-offs

- Deterministic safety checks complement LLM-based reasoning.
- In-memory conversation state simplifies the prototype but limits scalability.
- Sequential tool calls improve execution control but increase latency.
- Accelerated order simulation enables rapid demonstration.
- SSE streams tool activity; token-level streaming remains future work.

## AI Usage

ChatGPT assisted with implementation, debugging, architecture and documentation. Groq provides runtime LLM reasoning and tool selection.

## Evaluation

25 intents executed: 1 verified pass, 5 failures, 19 requiring review and zero execution errors. Average latency: 23.21 seconds. Evaluation coverage remains limited.
