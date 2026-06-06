// Thin wrapper around fetch for the MentorMatch API.
// Attaches the JWT, parses JSON, and turns errors into thrown Error objects
// with a friendly message.

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const TOKEN_KEY = "mentormatch_token";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

async function request(method, path, { body, auth = true } = {}) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  let resp;
  try {
    resp = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error(
      "Can't reach the server. Make sure the backend is running on port 8000."
    );
  }

  let data = null;
  const text = await resp.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!resp.ok) {
    const detail =
      (data && data.detail) ||
      (Array.isArray(data?.detail) && data.detail[0]?.msg) ||
      `Request failed (${resp.status})`;
    const message = typeof detail === "string" ? detail : "Request failed";
    throw new Error(message);
  }
  return data;
}

export const api = {
  // Auth
  register: (payload) =>
    request("POST", "/auth/register", { body: payload, auth: false }),
  login: (email, password) =>
    request("POST", "/auth/login", {
      body: { email, password },
      auth: false,
    }),

  // Profile
  me: () => request("GET", "/me"),
  updateMe: (payload) => request("PUT", "/me", { body: payload }),
  mentor: (id) => request("GET", `/mentors/${id}`, { auth: false }),

  // Matching / requests
  suggestions: () => request("GET", "/students/me/suggestions"),
  createRequest: (mentorId) =>
    request("POST", "/requests", { body: { mentor_id: mentorId } }),
  myRequests: () => request("GET", "/requests"),
  acceptRequest: (id) => request("POST", `/requests/${id}/accept`),
  declineRequest: (id) => request("POST", `/requests/${id}/decline`),

  // Dashboard
  dashboard: () => request("GET", "/dashboard/stats", { auth: false }),
};
