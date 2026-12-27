const DEFAULT_BASE = import.meta.env.VITE_API_BASE_URL || "/api";
export const TOKEN_STORAGE_KEY = "accessmate_jwt_token";

export class ApiError extends Error {
  status: number;
  data: unknown;

  constructor(message: string, status: number, data?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.data = data;
  }
}

export function getStoredToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  try {
    if (token) {
      localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage quota errors
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  let response: Response;
  try {
    response = await fetch(`${DEFAULT_BASE}${path}`, {
      ...options,
      headers,
      credentials: "include",
    });
  } catch {
    throw new ApiError(
      "Cannot reach the ACCESSMATE AI server. Check your internet connection or verify the backend is running.",
      0
    );
  }

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    let data: unknown = undefined;
    try {
      data = await response.json();
      if (data && typeof data === "object" && "detail" in data) {
        const detail = (data as { detail: unknown }).detail;
        if (typeof detail === "string") {
          message = detail;
        } else if (detail && typeof detail === "object" && "message" in detail) {
          message = String((detail as { message: unknown }).message);
        }
      }
    } catch {
      if (response.status === 405 && !import.meta.env.VITE_API_BASE_URL) {
        message =
          "Backend API is not connected to this deployment yet. Set VITE_API_BASE_URL in Vercel Environment Variables to your live FastAPI backend URL (e.g. Render), then redeploy.";
      }
    }
    throw new ApiError(message, response.status, data);
  }

  const ct = response.headers.get("content-type") || "";
  if (ct.includes("application/json")) {
    return (await response.json()) as T;
  }
  return (await response.blob()) as unknown as T;
}

export const api = {
  get: <T>(path: string) => request<T>(path, { method: "GET" }),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, {
      method: "POST",
      body: body instanceof FormData ? body : JSON.stringify(body ?? {}),
    }),
  patch: <T>(path: string, body?: unknown) =>
    request<T>(path, {
      method: "PATCH",
      body: JSON.stringify(body ?? {}),
    }),
  delete: <T>(path: string) => request<T>(path, { method: "DELETE" }),
  downloadPdf: async (path: string, body: unknown): Promise<Blob> => {
    const token = getStoredToken();
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (token) headers.Authorization = `Bearer ${token}`;
    const res = await fetch(`${DEFAULT_BASE}${path}`, {
      method: "POST",
      headers,
      credentials: "include",
      body: JSON.stringify(body),
    });
    if (!res.ok) {
      let msg = "Could not generate PDF.";
      try {
        const err = await res.json();
        msg = typeof err.detail === "string" ? err.detail : err.detail?.message || msg;
      } catch {
        // ignore
      }
      throw new ApiError(msg, res.status);
    }
    return res.blob();
  },
};
