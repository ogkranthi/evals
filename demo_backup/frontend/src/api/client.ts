import type { ConfigStatus, Dataset, DatasetPreview, BuiltInEvaluator, CustomEvaluator, EvaluationSummary, EvaluationDetail, IndustryTemplate } from "../types";

const BASE = "http://localhost:8000/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, init);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || res.statusText);
  }
  return res.json();
}

export const getConfig = () => request<ConfigStatus>("/config");
export const listDatasets = () => request<Dataset[]>("/datasets");
export const getDataset = (id: number) => request<DatasetPreview>(`/datasets/${id}`);
export const deleteDataset = (id: number) => request<{ message: string }>(`/datasets/${id}`, { method: "DELETE" });

export async function uploadDataset(file: File, name: string, description: string, industry: string) {
  const form = new FormData();
  form.append("file", file);
  form.append("name", name);
  form.append("description", description);
  form.append("industry", industry);
  const res = await fetch(`${BASE}/datasets`, { method: "POST", body: form });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || res.statusText);
  return res.json() as Promise<Dataset>;
}

export const listBuiltInEvaluators = () => request<BuiltInEvaluator[]>("/evaluators/built-in");
export const listCustomEvaluators = () => request<CustomEvaluator[]>("/evaluators/custom");
export const deleteCustomEvaluator = (id: number) => request<{ message: string }>(`/evaluators/custom/${id}`, { method: "DELETE" });

export async function createCustomEvaluator(body: { name: string; display_name: string; description: string; industry: string; eval_type: string; definition: Record<string, unknown> }) {
  return request<CustomEvaluator>("/evaluators/custom", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export async function updateCustomEvaluator(id: number, body: { name: string; display_name: string; description: string; industry: string; eval_type: string; definition: Record<string, unknown> }) {
  return request<CustomEvaluator>(`/evaluators/custom/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
export const listEvaluations = () => request<EvaluationSummary[]>("/evaluations");
export const getEvaluation = (id: number) => request<EvaluationDetail>(`/evaluations/${id}`);
export const deleteEvaluation = (id: number) => request<{ message: string }>(`/evaluations/${id}`, { method: "DELETE" });

export async function createEvaluation(body: { name: string; dataset_id: number; industry: string; evaluators: string[] }) {
  return request<EvaluationSummary>("/evaluations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export const listIndustries = () => request<IndustryTemplate[]>("/industries");
