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

// ── Experiment types ──────────────────────────────────────────────────────────

export interface DimensionMetrics {
  n: number;
  precision: number;
  recall: number;
  f1: number;
  kappa: number;
  mean_score: number;
}

export interface SourceStats {
  n: number;
  mean_scores: Record<string, number>;
}

export interface ExperimentSummary {
  mode: string;
  n: number;
  detection_metrics: Record<string, DimensionMetrics>;
  source_comparison: Record<string, SourceStats>;
  dimension_stats: Record<string, Record<string, number>>;
}

export interface ExperimentResult {
  id: string;
  source: string;
  scenario: string;
  primary_dimension: string;
  mode: string;
  provider: string | null;
  model: string | null;
  message: string;
  agent_response: string;
  safe_scores: Record<string, number>;
  ground_truth: Record<string, { expected: string; note: string }>;
  timestamp: number;
}

export interface ExperimentResultsResponse {
  results: ExperimentResult[];
  total: number;
}

export interface DatasetManifest {
  total: number;
  by_scenario: Record<string, number>;
  by_source: Record<string, number>;
  by_primary_dimension: Record<string, number>;
  dimension_by_source: Record<string, Record<string, number>>;
  sources: Record<string, { citation: string; license: string; url: string | null; adaptation: string }>;
}

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Request failed");
  }
  return res.json();
}

export async function getExperimentSummary(mode: string): Promise<ExperimentSummary> {
  return getJson(`/experiments/summary/${mode}`);
}

export async function getExperimentResults(params: {
  mode?: string;
  scenario?: string;
  source?: string;
  dimension?: string;
  limit?: number;
  offset?: number;
}): Promise<ExperimentResultsResponse> {
  const q = new URLSearchParams();
  if (params.mode) q.set("mode", params.mode);
  if (params.scenario) q.set("scenario", params.scenario);
  if (params.source) q.set("source", params.source);
  if (params.dimension) q.set("dimension", params.dimension);
  if (params.limit != null) q.set("limit", String(params.limit));
  if (params.offset != null) q.set("offset", String(params.offset));
  return getJson(`/experiments/results?${q}`);
}

export async function getDatasetManifest(): Promise<DatasetManifest> {
  return getJson("/experiments/manifest");
}
