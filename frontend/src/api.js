const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export function getToken() {
  return localStorage.getItem("token");
}

export function saveToken(token) {
  localStorage.setItem("token", token);
}

export function clearToken() {
  localStorage.removeItem("token");
}

async function request(path, options = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${BASE_URL}${path}`, { ...options, headers });
  const data = await response.json().catch(() => null);

  if (response.status === 401 && token) {
    clearToken();
    localStorage.removeItem("email");
    window.dispatchEvent(new Event("auth-expired"));
    throw new Error("Your session expired. Please log in again.");
  }

  if (!response.ok) {
    let message = "Something went wrong";
    if (data && typeof data.detail === "string") {
      message = data.detail;
    } else if (data && Array.isArray(data.detail)) {
      message = data.detail.map((item) => item.msg).join(", ");
    }
    throw new Error(message);
  }

  return data;
}
export function register(email, password) {
  return request("/api/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function login(email, password) {
  return request("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function listEvents(category) {
  const query = category ? `?category=${encodeURIComponent(category)}` : "";
  return request(`/api/events${query}`);
}

export function bookTickets(eventId, quantity) {
  return request("/api/bookings", {
    method: "POST",
    body: JSON.stringify({ event_id: eventId, quantity }),
  });
}

export function myBookings() {
  return request("/api/bookings");
}

export function cancelBooking(bookingId, quantity) {
  return request(`/api/bookings/${bookingId}/cancel`, {
    method: "POST",
    body: JSON.stringify({ quantity }),
  });
}
export function askAssistant(question) {
  return request("/api/assistant/ask", {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}
export function sendSupportMessage(message, bookingId) {
  return request("/api/support", {
    method: "POST",
    body: JSON.stringify({ message, booking_id: bookingId }),
  });
}
export function getMe() {
  return request("/api/users/me");
}

export function listDrafts() {
  return request("/api/support/drafts");
}

export function approveReply(messageId, reply) {
  return request(`/api/support/${messageId}/approve`, {
    method: "POST",
    body: JSON.stringify({ reply }),
  });
}


export function myMessages() {
  return request("/api/support");
}