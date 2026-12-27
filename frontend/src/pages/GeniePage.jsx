
import { useState, useEffect, useRef } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  Sparkles,
  Send,
  ShoppingCart,
  MapPin,
  ShieldCheck,
  Wallet,
  Plus,
  LogOut,
  LoaderCircle,
  CheckCircle2,
  XCircle,
  Clock,
  Bot,
  UserRound,
  Terminal,
  Package,
} from "lucide-react";

import { getCart } from "../api/client";
import { streamChat } from "../api/stream";

const SUGGESTIONS = [
  "Find spicy vegetarian food under ₹300 within 30 minutes",
  "Suggest something based on my preferences",
  "Show my cart",
  "Find highly rated restaurants near me",
];

export default function GeniePage({
  token,
  profile,
  onLogout,
}) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [cart, setCart] = useState(null);
  const [activity, setActivity] = useState([]);
  const [error, setError] = useState("");
  const [cartError, setCartError] = useState("");

  const bottomRef = useRef(null);
  const busyRef = useRef(false);

  async function refreshCart() {
    try {
      const result = await getCart(token);
      setCart(result);
      setCartError("");
    } catch {
      setCartError("Unable to refresh cart.");
    }
  }

  useEffect(() => {
    refreshCart();
  }, [token]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, activity, loading]);

  async function sendMessage(text) {
    const message = text.trim();

    if (!message || busyRef.current) return;

    busyRef.current = true;

    setInput("");
    setError("");
    setLoading(true);
    setActivity([]);

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: message,
      },
    ]);

    try {
      await streamChat({
        token,
        message,
        conversationId,

        onEvent(eventType, data) {

          if (eventType === "session") {
            setConversationId(data.conversation_id);
          }

          if (eventType === "tool_start") {
            setActivity((previous) => [
              ...previous,
              {
                tool: data.tool,
                arguments: data.arguments,
                status: "running",
              },
            ]);
          }

          if (eventType === "tool_result") {

            setActivity((previous) => {
              const updated = [...previous];

              const index = updated.findLastIndex(
                (item) =>
                  item.tool === data.tool &&
                  item.status === "running"
              );

              const entry = {
                tool: data.tool,
                arguments: data.arguments,
                result: data.result,
                status: data.result?.success
                  ? "success"
                  : "failed",
              };

              if (index >= 0) {
                updated[index] = entry;
              } else {
                updated.push(entry);
              }

              return updated;
            });

            const result = data.result?.data;

            if (
              data.result?.success &&
              result &&
              Array.isArray(result.items) &&
              ["add_to_cart", "view_cart"].includes(data.tool)
            ) {
              setCart(result);
            }
          }

          if (eventType === "final") {
            setConversationId(data.conversation_id);

            setMessages((previous) => [
              ...previous,
              {
                role: "assistant",
                content: data.reply,
                tools: data.tool_calls || [],
              },
            ]);

            setActivity([]);
          }
        },
      });
    } catch (err) {
      setError(
        `${err.message} Check your cart or orders before retrying.`
      );
    } finally {
      await refreshCart();
      setLoading(false);
      busyRef.current = false;
    }
  }

  function startNewChat() {
    if (busyRef.current) return;

    setMessages([]);
    setActivity([]);
    setConversationId(null);
    setError("");
    setInput("");
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendMessage(input);
  }

  function renderTool(tool, index) {
    const status =
      tool.status ||
      (tool.result?.success ? "success" : "failed");

    return (
      <details className="tool-entry" key={index}>

        <summary>

          {status === "running" ? (
            <LoaderCircle size={15} className="spin" />
          ) : status === "success" ? (
            <CheckCircle2 size={15} className="green" />
          ) : (
            <XCircle size={15} className="red" />
          )}

          <span>{tool.tool}</span>

          <small>{status}</small>

        </summary>

        <pre>
          {JSON.stringify(
            {
              arguments: tool.arguments,
              result: tool.result,
            },
            null,
            2
          )}
        </pre>

      </details>
    );
  }

  return (
    <div className="genie-layout">

      {/* Profile sidebar */}

      <aside className="profile-sidebar">

        <div className="dashboard-logo">
          <Sparkles size={25} />
          Twiggy Genie
        </div>

        <button
          className="primary-button new-chat"
          disabled={loading}
          onClick={startNewChat}
        >
          <Plus size={18} />
          New chat
        </button>

        <div className="profile-card">

          <div className="profile-avatar">
            <UserRound size={24} />
          </div>

          <h3>{profile?.name || "Food lover"}</h3>

          <p className="muted">{profile?.email}</p>

        </div>

        <div className="sidebar-heading">
          YOUR PREFERENCES
        </div>

        <div className="preference-item">
          <MapPin size={19} />
          <div>
            <small>Delivery city</small>
            <strong>{profile?.city}</strong>
          </div>
        </div>

        <div className="preference-item">
          <ShieldCheck size={19} />
          <div>
            <small>Diet</small>
            <strong>{profile?.diet}</strong>
          </div>
        </div>

        <div className="preference-item">
          <ShieldCheck size={19} />
          <div>
            <small>Allergens to avoid</small>
            <strong>
              {profile?.allergens?.join(", ") || "None"}
            </strong>
          </div>
        </div>

        <div className="preference-item">
          <Wallet size={19} />
          <div>
            <small>Preferred budget</small>
            <strong>₹{profile?.budget}</strong>
          </div>
        </div>

        <div className="sidebar-bottom">

          <p>AI-powered food discovery</p>

          <button
            className="logout-button"
            disabled={loading}
            onClick={onLogout}
          >
            <LogOut size={18} />
            Sign out
          </button>

        </div>

      </aside>

      {/* Main chat area */}

      <main className="chat-panel">

        <header className="chat-header">

          <div className="genie-avatar">
            <Sparkles size={22} />
          </div>

          <div>
            <h2>Genie Assistant</h2>
            <span className="online-label">
              AI food ordering assistant
            </span>
          </div>

        </header>

        <div className="chat-messages">

          {messages.length === 0 && (
            <div className="chat-welcome">

              <div className="welcome-icon">
                <Sparkles size={38} />
              </div>

              <h1>
                What's cooking, {profile?.name?.split(" ")[0]}?
              </h1>

              <p>
                Tell me your cravings, budget or dietary
                requirements. I'll help you find your next meal.
              </p>

              <div className="suggestion-grid">

                {SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    disabled={loading}
                    onClick={() => sendMessage(suggestion)}
                  >
                    {suggestion}
                  </button>
                ))}

              </div>

            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`message-row ${message.role}`}
            >

              <div className="message-avatar">
                {message.role === "assistant" ? (
                  <Bot size={19} />
                ) : (
                  <UserRound size={19} />
                )}
              </div>

              <div className="message-content">

                {message.tools?.length > 0 && (
                  <div className="tool-panel">

                    <div className="tool-heading">
                      <Terminal size={14} />
                      MCP tool activity
                    </div>

                    {message.tools.map(renderTool)}

                  </div>
                )}

                <div className="message-bubble">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content}
                  </ReactMarkdown>
                </div>

              </div>

            </div>
          ))}

          {loading && (
            <div className="message-row assistant">

              <div className="message-avatar">
                <Bot size={19} />
              </div>

              <div className="message-content">

                <div className="tool-panel">

                  <div className="tool-heading">
                    <LoaderCircle
                      size={15}
                      className="spin"
                    />
                    Genie is working...
                  </div>

                  {activity.map(renderTool)}

                </div>

              </div>

            </div>
          )}

          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}

          <div ref={bottomRef} />

        </div>

        <div className="chat-input-area">

          <form
            className="chat-input-form"
            onSubmit={handleSubmit}
          >

            <input
              value={input}
              maxLength={2000}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask Genie anything about food..."
              disabled={loading}
              aria-label="Message Genie"
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
              aria-label="Send message"
            >
              <Send size={20} />
            </button>

          </form>

          <p className="chat-disclaimer">
            Genie requires your confirmation before placing an order.
          </p>

        </div>

      </main>

      {/* Live cart sidebar */}

      <aside className="cart-sidebar">

        <div className="cart-heading">

          <ShoppingCart size={23} />

          <h2>Your cart</h2>

          <span className="cart-count">
            {cart?.total_items || 0}
          </span>

        </div>

        {cartError && (
          <div className="error-message">{cartError}</div>
        )}

        {!cart?.items?.length ? (

          <div className="empty-cart">

            <ShoppingCart size={46} />

            <h3>Your cart is empty</h3>

            <p>
              Ask Genie to find something delicious!
            </p>

          </div>

        ) : (

          <>

            <div className="cart-items">

              {cart.items.map((item) => (
                <div
                  className="cart-item"
                  key={item.dish_id}
                >

                  <h4>{item.dish_name}</h4>

                  <p>{item.restaurant_name}</p>

                  <div className="cart-item-price">
                    <span>Qty: {item.quantity}</span>
                    <strong>₹{item.subtotal}</strong>
                  </div>

                  <div className="quantity-controls">

                    <button
                      disabled={loading}
                      onClick={() =>
                        sendMessage(
                          `Remove dish ${item.dish_id} from my cart`
                        )
                      }
                    >
                      Remove
                    </button>

                    <button
                      disabled={loading}
                      onClick={() =>
                        sendMessage(
                          `Update dish ${item.dish_id} to quantity ${item.quantity + 1}`
                        )
                      }
                    >
                      + Add one
                    </button>

                  </div>

                </div>
              ))}

            </div>

            <div className="cart-summary">

              <div className="summary-row">
                <span>Total amount</span>
                <strong>₹{cart.total_amount}</strong>
              </div>

              <div className="summary-row">
                <span>Preferred budget</span>
                <span>₹{cart.budget}</span>
              </div>

              <div
                className={
                  cart.within_budget
                    ? "budget-status green"
                    : "budget-status red"
                }
              >
                {cart.within_budget
                  ? "✓ Within your preferred budget"
                  : "Exceeds your preferred budget"}
              </div>

              <div className="delivery-estimate">
                <Clock size={17} />
                {cart.eta_minutes} min estimated delivery
              </div>

              <button
                className="primary-button"
                disabled={loading}
                onClick={() =>
                  sendMessage("Preview my order")
                }
              >
                Preview order
              </button>

              <button
                className="secondary-button"
                disabled={loading}
                onClick={() =>
                  sendMessage("Clear my cart")
                }
              >
                Clear cart
              </button>

            </div>

          </>
        )}

        <div className="order-actions">

          <h3>
            <Package size={18} />
            Order management
          </h3>

          <button
            className="secondary-button"
            disabled={loading}
            onClick={() =>
              sendMessage("Track my latest order")
            }
          >
            Track order
          </button>

          <button
            className="secondary-button"
            disabled={loading}
            onClick={() =>
              sendMessage("Cancel my latest order")
            }
          >
            Cancel order
          </button>

        </div>

      </aside>

    </div>
  );
}
