export interface Dataset {
  id: number;
  name: string;
  description: string;
  industry: string;
  file_name: string;
  row_count: number;
  fields: string[];
  created_at: string;
}

export interface DatasetPreview extends Dataset {
  sample_rows: Record<string, unknown>[];
}

export interface BuiltInEvaluator {
  name: string;
  display_name: string;
  category: string;
  tier: number;
  description: string;
  required_fields: string[];
  score_range: string;
}

export interface CustomEvaluator {
  id: number;
  name: string;
  display_name: string;
  description: string;
  industry: string;
  eval_type: string;
  definition: Record<string, unknown>;
  created_at: string;
}

export interface EvaluationSummary {
  id: number;
  name: string;
  dataset_name: string;
  industry: string;
  status: "pending" | "running" | "completed" | "failed";
  evaluators: string[];
  metrics: Record<string, number | string>;
  created_at: string;
  completed_at: string | null;
}

export interface EvaluationDetail extends EvaluationSummary {
  dataset_id: number;
  config: Record<string, unknown>;
  row_results: Record<string, unknown>[];
  error_message: string;
}

export interface IndustryTemplate {
  id: string;
  name: string;
  description: string;
  icon: string;
  recommended_evaluators: string[];
  sample_fields: string[];
  sample_criteria: string[];
}

export interface ConfigStatus {
  tier1_local: boolean;
  tier2_ai_assisted: boolean;
  tier2_provider: string | null;
  tier3_safety: boolean;
  tier4_cloud: boolean;
}
