const API = "";

async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`);
  return body;
}

export const api = {
  health: () => request("/api/health"),
  converse: (payload) => request("/api/converse", { method: "POST", body: JSON.stringify(payload) }),
  getList: (sessionId) => request(`/api/list/${encodeURIComponent(sessionId)}`),
  updateItem: (sessionId, operation, item) => request(`/api/list/${encodeURIComponent(sessionId)}/items`, {
    method: "POST", body: JSON.stringify({ operation, item }),
  }),
  compare: (sessionId, preference = "cheapest") => request(`/api/compare/${encodeURIComponent(sessionId)}?preference=${preference}`, { method: "POST" }),
};
