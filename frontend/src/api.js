const BASE_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

/** Call the backend; throws an Error carrying the server's message. */
export async function api(path, { method = "GET", body, token } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(BASE_URL + path, {
    method,
    headers,
    body: body && JSON.stringify(body),
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    // Validation errors arrive as a list, other errors as a string
    const detail = Array.isArray(data.detail) ? data.detail.map((e) => e.msg).join(", ") : data.detail;
    throw new Error(detail);
  }
  return data;
}
