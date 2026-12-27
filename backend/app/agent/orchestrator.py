
import json

from app.agent.llm import generate_response

from app.agent.mcp_client import (
    connect_mcp,
    get_llm_tools,
    execute_tool
)

from app.agent.prompts import SYSTEM_PROMPT

from app.agent.guardrails import (
    MAX_AGENT_STEPS,
    is_explicit_confirmation,
    is_tool_allowed,
    get_safe_llm_tools
)

from app.agent.memory import (
    ConversationState,
    clear_pending_confirmation,
    get_recent_messages
)

from app.agent.events import (
    EventCallback,
    emit_event
)


def save_reply(state, reply, tool_trace):

    state.messages.append({
        "role": "assistant",
        "content": reply
    })

    return {
        "reply": reply,
        "tool_calls": tool_trace
    }


async def run_agent(
    user_message: str,
    token: str,
    state: ConversationState,
    on_event: EventCallback | None = None
):

    tool_trace = []
    
    await emit_event(
        on_event,
        "thinking",
        {"message": "Genie is processing your request"}
    )

    state.messages.append({
        "role": "user",
        "content": user_message
    })

    async with connect_mcp(token) as session:

        # STEP 1: Handle pending order confirmation

        if state.pending_confirmation_id:

            if is_explicit_confirmation(user_message):

                if (
                    state.requires_extra_confirmation
                    and not state.first_confirmation_received
                ):

                    state.first_confirmation_received = True

                    return save_reply(
                        state,
                        "Your order exceeds Rs. 2000. "
                        "Please confirm once again "
                        "to place this order.",
                        tool_trace
                    )

                arguments = {
                    "confirmation_id":
                        state.pending_confirmation_id,
                    "confirmed": True,
                    "extra_confirmed":
                        state.requires_extra_confirmation
                }

                result = await execute_tool(
                    session,
                    "place_order",
                    arguments
                )

                tool_trace.append({
                    "tool": "place_order",
                    "arguments": arguments,
                    "result": result
                })

                clear_pending_confirmation(state)

                if result["success"]:

                    order = result["data"]

                    reply = (
                        "Order placed successfully!\n"
                        f"Order ID: {order['order_id']}\n"
                        f"Total: Rs. {order['total_amount']}\n"
                        f"Status: {order['status']}\n"
                        f"ETA: {order['eta_minutes']} minutes"
                    )

                else:

                    reply = (
                        "I could not place your order. "
                        f"{result.get('error', '')} "
                        "Please request a new order preview."
                    )

                return save_reply(
                    state,
                    reply,
                    tool_trace
                )

            
            clear_pending_confirmation(state)

        all_tools = await get_llm_tools(session)

        tools = get_safe_llm_tools(all_tools)

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            *get_recent_messages(state, max_turns=4)
        ]

        for _ in range(MAX_AGENT_STEPS):
            response = await generate_response(
                messages,
                tools
            )

            message = response.choices[0].message

            

            if not message.tool_calls:

                reply = (
                    message.content
                    or "How else can I help you?"
                )

                return save_reply(
                    state,
                    reply,
                    tool_trace
                )

            

            assistant_message = {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments":
                                call.function.arguments
                        }
                    }
                    for call in message.tool_calls
                ]
            }

            messages.append(assistant_message)
            state.messages.append(assistant_message)
# STEP 5: Execute requested tools

            preview = None

            for call in message.tool_calls:

                tool_name = call.function.name

                try:

                    arguments = json.loads(
                        call.function.arguments
                    )

                    if (
                        not is_tool_allowed(tool_name)
                        or tool_name == "place_order"
                    ):

                        result = {
                            "success": False,
                            "error": "Tool execution blocked"
                        }

                    elif preview is not None:

                        result = {
                            "success": False,
                            "error": "Awaiting order confirmation"
                        }

                    else:

                        await emit_event(
                            on_event,
                            "tool_start",
                            {
                                "tool": tool_name,
                                "arguments": arguments
                            }
                        )

                        result = await execute_tool(
                            session,
                            tool_name,
                            arguments
                        )

                except Exception as exc:

                    arguments = {}

                    result = {
                        "success": False,
                        "error": type(exc).__name__
                    }

                tool_trace.append({
                    "tool": tool_name,
                    "arguments": arguments,
                    "result": result
                })

                await emit_event(
                    on_event,
                    "tool_result",
                    {
                        "tool": tool_name,
                        "arguments": arguments,
                        "result": result
                    }
                )


                # STEP 6: Capture successful order preview

                if (
                    tool_name == "preview_order"
                    and result["success"]
                ):

                    preview = result["data"]

                    state.pending_confirmation_id = (
                        preview["confirmation_id"]
                    )

                    state.requires_extra_confirmation = (
                        preview["requires_extra_confirmation"]
                    )

                    state.first_confirmation_received = False

                # STEP 7: Return tool result to LLM

                tool_message = {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(
                        result,
                        default=str
                    )
                }

                messages.append(tool_message)
                state.messages.append(tool_message)

            # Stop and wait for human approval

            if preview is not None:

                cart = preview["cart"]

                lines = ["Here is your order preview:"]

                for item in cart["items"]:

                    lines.append(
                        f"- {item['dish_name']} "
                        f"x {item['quantity']}: "
                        f"Rs. {item['subtotal']}"
                    )

                lines.extend([
                    f"Total: Rs. {cart['total_amount']}",
                    f"ETA: {cart['eta_minutes']} minutes",
                    "Would you like to confirm this order?"
                ])

                return save_reply(
                    state,
                    "\n".join(lines),
                    tool_trace
                )

        # STEP 8: Prevent infinite agent loops

        return save_reply(
            state,
            "I couldn't complete the request within "
            "the allowed steps. Please try again.",
            tool_trace
        )
