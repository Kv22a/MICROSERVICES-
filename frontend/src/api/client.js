const ENV_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8080";
const API_KEY = import.meta.env.VITE_API_KEY || "devkey";
const API_BASE = import.meta.env.DEV ? "/api" : ENV_BASE;

function joinUrl(base, path) {
  if (!path.startsWith("/")) {
    path = `/${path}`;
  }
  if (base.endsWith("/")) {
    base = base.slice(0, -1);
  }
  return `${base}${path}`;
}

export function getApiBase() {
  return API_BASE;
}

export async function apiRequest(path, { method = "GET", json, formData, headers } = {}) {
  const url = joinUrl(API_BASE, path);
  const requestHeaders = {
    "x-api-key": API_KEY,
    ...headers,
  };

  const options = {
    method,
    headers: requestHeaders,
  };

  if (json !== undefined) {
    options.body = JSON.stringify(json);
    requestHeaders["Content-Type"] = "application/json";
  }

  if (formData) {
    options.body = formData;
  }

  let response;
  try {
    response = await fetch(url, options);
  } catch (error) {
    return {
      ok: false,
      status: 0,
      data: null,
      error: {
        message: "Network error",
        details: error?.message || String(error),
      },
    };
  }

  const text = await response.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text ? { raw: text } : null;
  }

  if (!response.ok) {
    const errorPayload = data?.error || {
      code: response.status,
      message: data?.detail || response.statusText,
    };
    return {
      ok: false,
      status: response.status,
      data,
      error: errorPayload,
    };
  }

  return {
    ok: true,
    status: response.status,
    data,
    error: null,
  };
}
