
const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function apiRequest(
  path,
  { method = "GET", token, body } = {}
) {
  const headers = {
    "Content-Type": "application/json",
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body !== undefined
      ? JSON.stringify(body)
      : undefined,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const detail = data?.detail;

    throw new Error(
      typeof detail === "string"
        ? detail
        : detail
          ? JSON.stringify(detail)
          : `Request failed (${response.status})`
    );
  }

  return data;
}


// Authentication APIs

export function signup(profile) {
  return apiRequest("/api/auth/signup", {
    method: "POST",
    body: profile,
  });
}

export function login(email, password) {
  return apiRequest("/api/auth/login", {
    method: "POST",
    body: { email, password },
  });
}

export function getProfile(token) {
  return apiRequest("/api/auth/me", { token });
}


// Cart API

export function getCart(token) {
  return apiRequest("/api/cart", { token });
}


// Order tracking API

export function getOrder(token, orderId) {
  return apiRequest(
    `/api/orders/${encodeURIComponent(orderId)}`,
    { token }
  );
}


// Evaluation API

export function createEvalToken(profile) {
  return apiRequest("/api/eval/token", {
    method: "POST",
    body: profile,
  });
}
