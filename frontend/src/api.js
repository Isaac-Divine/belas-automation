const API_BASE = "/api/v1";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}/${path}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const body = await response.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail ?? body);
    } catch {
      // Keep the HTTP status message when the response has no JSON body.
    }
    throw new Error(detail);
  }

  return response.status === 204 ? null : response.json();
}

export const list = (resource) => request(`${resource}?limit=100`);
export const create = (resource, data) =>
  request(resource, { method: "POST", body: JSON.stringify(data) });
export const remove = (resource, id) =>
  request(`${resource}/${id}`, { method: "DELETE" });
export const setStatus = (resource, id, status) =>
  request(`${resource}/${id}/status`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
