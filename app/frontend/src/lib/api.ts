const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface QueryRequest {
  question: string;
  source: string;
  conversation_id?: string;
}

export interface QueryResponse {
  answer: string;
  intent: string;
  chunks_used: number;
  conversation_id: string;
}

export interface IngestResponse {
  source: string;
  chunks: number;
  message: string;
}

export async function ingestFile(file: File): Promise<IngestResponse> {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API_BASE}/ingest`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Ingest failed");
  }

  return res.json();
}

export async function queryDocument(
  req: QueryRequest
): Promise<QueryResponse> {
  const res = await fetch(`${API_BASE}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Query failed");
  }

  return res.json();
}
