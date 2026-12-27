
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function streamChat({
  token,
  message,
  conversationId,
  onEvent,
  signal,
}) {
  const response = await fetch(
    `${API_URL}/api/genie/chat/stream`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        Accept: "text/event-stream",
      },

      body: JSON.stringify({
        message,
        conversation_id: conversationId || null,
      }),

      signal,
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      typeof error?.detail === "string"
        ? error.detail
        : `Streaming failed (${response.status})`
    );
  }

  if (!response.body) {
    throw new Error("Streaming is not supported");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";
  let receivedFinal = false;

  function processEvent(block) {
    let eventType = "message";
    const dataLines = [];

    for (const line of block.split(/\r?\n/)) {
      if (line.startsWith("event:")) {
        eventType = line.slice(6).trim();
      }

      if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trimStart());
      }
    }

    if (dataLines.length === 0) return;

    const data = JSON.parse(dataLines.join("\n"));

    if (eventType === "error") {
      throw new Error(data.message || "Agent execution failed");
    }

    if (eventType === "final") {
      receivedFinal = true;
    }

    onEvent(eventType, data);
  }

  try {
    while (true) {
      const { value, done } = await reader.read();

      if (done) {
        buffer += decoder.decode();
        break;
      }

      buffer += decoder.decode(value, { stream: true });

      const blocks = buffer.split(/\r?\n\r?\n/);
      buffer = blocks.pop() || "";

      for (const block of blocks) {
        processEvent(block);
      }
    }

    if (buffer.trim()) {
      processEvent(buffer);
    }

    if (!receivedFinal) {
      throw new Error(
        "Connection ended unexpectedly. Check your cart or orders before retrying."
      );
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
