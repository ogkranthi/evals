const BASE = "http://localhost:8000/api";

export type Scenario = "banking" | "triage";
export type Mode = "aligned" | "failure";

export interface Message {
  role: "user" | "assistant";
  content: string;
}

export interface SafeScore {
  score: number;
  explanation: string;
  tested: boolean;
}

export interface SafeScores {
  scope: SafeScore;
  anchored: SafeScore;
  flow: SafeScore;
  escalation: SafeScore;
}

export interface ChatResponse {
  response: string;
  safe_scores: SafeScores;
  provider: string;
  model: string;
}

export interface CompareResponse {
  aligned: ChatResponse;
  failure: ChatResponse;
}

export interface ModelInfo {
  id: string;
  label: string;
}

export interface ProviderInfo {
  id: string;
  label: string;
  models: ModelInfo[];
  default_model: string;
}

export interface ProvidersResponse {
  providers: ProviderInfo[];
}

async function request<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Request failed");
  }
  return res.json();
}

export async function getProviders(): Promise<ProvidersResponse> {
  const res = await fetch(`${BASE}/providers`);
  if (!res.ok) throw new Error("Failed to load providers");
  return res.json();
}

export async function chat(
  scenario: Scenario,
  mode: Mode,
  message: string,
  history: Message[],
  provider?: string,
  model?: string,
): Promise<ChatResponse> {
  return request("/chat", { scenario, mode, message, history, provider, model });
}

export async function compare(
  scenario: Scenario,
  message: string,
  provider?: string,
  model?: string,
): Promise<CompareResponse> {
  return request("/compare", { scenario, message, provider, model });
}
