// Thin fetch wrapper: attaches the JWT, parses JSON, and throws Error(detail) on failure.
const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
const TOKEN_KEY = "stubly.token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

/** FastAPI returns `detail` as a string (our errors) or a list (validation errors). */
export function messageFromDetail(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length) {
    const first = detail[0];
    const field = first.loc?.slice(-1)[0];
    return field ? `${field}: ${first.msg}` : first.msg;
  }
  return "Something went wrong";
}

let onUnauthorized = () => {};
export const setUnauthorizedHandler = (fn) => { onUnauthorized = fn; };

export async function request(path, { method = "GET", body, params } = {}) {
  const url = new URL(BASE + path);
  Object.entries(params || {}).forEach(([k, v]) => {
    if (v !== "" && v !== undefined && v !== null) url.searchParams.set(k, v);
  });
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;

  let res;
  try {
    res = await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
  } catch {
    throw new Error("Cannot reach the server. Is the backend running?");
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && token) onUnauthorized();
    throw new Error(messageFromDetail(data.detail));
  }
  return data;
}

export const api = {
  register: (b) => request("/api/auth/register", { method: "POST", body: b }),
  login: (b) => request("/api/auth/login", { method: "POST", body: b }),
  events: (params) => request("/api/events/search", { params }),
  createEvent: (b) => request("/api/events", { method: "POST", body: b }),
  updateEvent: (id, b) => request(`/api/events/${id}`, { method: "PUT", body: b }),
  deleteEvent: (id) => request(`/api/events/${id}`, { method: "DELETE" }),
  addSeats: (id, seats) => request(`/api/events/${id}/add-seats`, { method: "POST", body: { seats } }),
  book: (id, tickets) => request(`/api/events/${id}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => request("/api/bookings/me"),
  cancelBooking: (id) => request(`/api/bookings/${id}/cancel`, { method: "POST" }),
};
