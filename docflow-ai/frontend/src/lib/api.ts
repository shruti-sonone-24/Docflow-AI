import type {
  TokenResponse,
  DocumentListResponse,
  Document,
  ProcessResponse,
  WorkflowRun,
  DashboardStats,
} from "@/types";

const BASE = "/api/v1";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${BASE}${path}`, { ...options, headers });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }

  return res.json();
}

export const auth = {
  register(email: string, password: string, fullName: string, role: string) {
    return request<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name: fullName, role }),
    });
  },

  login(email: string, password: string) {
    return request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },

  me() {
    return request<TokenResponse["user"]>("/auth/me");
  },
};

export const documents = {
  list(page = 1, pageSize = 20, status?: string, category?: string) {
    const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
    if (status) params.set("status", status);
    if (category) params.set("category", category);
    return request<DocumentListResponse>(`/documents/?${params}`);
  },

  get(id: string) {
    return request<Document>(`/documents/${id}`);
  },

  create(title: string, rawContent: string, fileType = "txt") {
    return request<Document>("/documents/", {
      method: "POST",
      body: JSON.stringify({ title, raw_content: rawContent, file_type: fileType }),
    });
  },

  update(id: string, data: Partial<Pick<Document, "title" | "category" | "priority" | "status">>) {
    return request<Document>(`/documents/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  },

  process(id: string) {
    return request<ProcessResponse>(`/documents/${id}/process`, { method: "POST" });
  },
};

export const workflows = {
  get(id: string) {
    return request<WorkflowRun>(`/workflows/${id}`);
  },

  getByDocument(documentId: string) {
    return request<WorkflowRun[]>(`/workflows/document/${documentId}`);
  },
};

export const dashboard = {
  stats() {
    return request<DashboardStats>("/dashboard/stats");
  },
};
