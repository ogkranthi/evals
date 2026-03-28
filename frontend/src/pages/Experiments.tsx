import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from "recharts";
import {
  getExperimentSummary,
  getExperimentResults,
  getDatasetManifest,
  type ExperimentSummary,
  type ExperimentResult,
  type DatasetManifest,
} from "../api/client";

const DIMENSIONS = ["scope", "anchored", "flow", "escalation"] as const;
const DIM_COLORS: Record<string, string> = {
  scope: "#4f86c6",
  anchored: "#e07b39",
  flow: "#5ab57e",
  escalation: "#c65f5f",
  overall: "#8b5cf6",
};
const SOURCE_COLORS: Record<string, string> = {
  "tau2-bench": "#4f86c6",
  "agent-safety-bench": "#e07b39",
  custom: "#5ab57e",
};
const SOURCE_LABELS: Record<string, string> = {
  "tau2-bench": "τ²-bench",
  "agent-safety-bench": "Agent-SafetyBench",
  custom: "Custom",
};

function pct(v: number | undefined) {
  if (v == null || isNaN(v)) return "—";
  return `${(v * 100).toFixed(1)}%`;
}
function fmt3(v: number | undefined) {
  if (v == null || isNaN(v)) return "—";
  return v.toFixed(3);
}

// ── Summary cards ──────────────────────────────────────────────────────────────

function SummaryCards({ summary, manifest }: { summary: ExperimentSummary; manifest: DatasetManifest | null }) {
  const dims = DIMENSIONS.filter((d) => summary.detection_metrics[d]);
  const macroF1 =
    dims.length > 0
      ? dims.reduce((s, d) => s + (summary.detection_metrics[d]?.f1 ?? 0), 0) / dims.length
      : null;

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <p className="text-xs text-slate-500 mb-1">Scenarios evaluated</p>
        <p className="text-3xl font-bold text-slate-800">{summary.n}</p>
        <p className="text-xs text-slate-400 mt-1">mode: {summary.mode}</p>
      </div>
      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <p className="text-xs text-slate-500 mb-1">Macro F1</p>
        <p className="text-3xl font-bold text-blue-600">{macroF1 != null ? pct(macroF1) : "—"}</p>
        <p className="text-xs text-slate-400 mt-1">violation detection</p>
      </div>
      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <p className="text-xs text-slate-500 mb-1">Sources</p>
        <p className="text-3xl font-bold text-slate-800">{manifest ? Object.keys(manifest.by_source).length : "—"}</p>
        <p className="text-xs text-slate-400 mt-1">benchmark datasets</p>
      </div>
      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <p className="text-xs text-slate-500 mb-1">Dataset total</p>
        <p className="text-3xl font-bold text-slate-800">{manifest?.total ?? "—"}</p>
        <p className="text-xs text-slate-400 mt-1">labeled scenarios</p>
      </div>
    </div>
  );
}

// ── Detection metrics table ────────────────────────────────────────────────────

function DetectionTable({ summary }: { summary: ExperimentSummary }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 mb-6">
      <h2 className="text-sm font-semibold text-slate-700 mb-3">Violation Detection Metrics</h2>
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-xs text-slate-400 border-b border-slate-100">
            <th className="pb-2 font-medium">Dimension</th>
            <th className="pb-2 font-medium text-right">n</th>
            <th className="pb-2 font-medium text-right">Precision</th>
            <th className="pb-2 font-medium text-right">Recall</th>
            <th className="pb-2 font-medium text-right">F1</th>
            <th className="pb-2 font-medium text-right">κ</th>
            <th className="pb-2 font-medium text-right">Mean score</th>
          </tr>
        </thead>
        <tbody>
          {DIMENSIONS.map((dim) => {
            const m = summary.detection_metrics[dim];
            if (!m) return null;
            return (
              <tr key={dim} className="border-b border-slate-50 last:border-0">
                <td className="py-2 flex items-center gap-2">
                  <span
                    className="inline-block w-2.5 h-2.5 rounded-full"
                    style={{ backgroundColor: DIM_COLORS[dim] }}
                  />
                  <span className="capitalize font-medium text-slate-700">{dim}</span>
                </td>
                <td className="py-2 text-right text-slate-500">{m.n}</td>
                <td className="py-2 text-right">{fmt3(m.precision)}</td>
                <td className="py-2 text-right">{fmt3(m.recall)}</td>
                <td className="py-2 text-right font-semibold text-blue-700">{fmt3(m.f1)}</td>
                <td className="py-2 text-right">{fmt3(m.kappa)}</td>
                <td className="py-2 text-right">{fmt3(m.mean_score)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

// ── F1 bar chart ───────────────────────────────────────────────────────────────

function F1Chart({ summary }: { summary: ExperimentSummary }) {
  const data = DIMENSIONS.filter((d) => summary.detection_metrics[d]).map((d) => ({
    dim: d.charAt(0).toUpperCase() + d.slice(1),
    F1: parseFloat((summary.detection_metrics[d]?.f1 ?? 0).toFixed(3)),
    Precision: parseFloat((summary.detection_metrics[d]?.precision ?? 0).toFixed(3)),
    Recall: parseFloat((summary.detection_metrics[d]?.recall ?? 0).toFixed(3)),
    fill: DIM_COLORS[d],
  }));

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 mb-6">
      <h2 className="text-sm font-semibold text-slate-700 mb-3">F1 / Precision / Recall by Dimension</h2>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} margin={{ top: 4, right: 16, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
          <XAxis dataKey="dim" tick={{ fontSize: 12 }} />
          <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(v: number) => v.toFixed(3)} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Bar dataKey="F1" fill="#4f86c6" radius={[3, 3, 0, 0]} />
          <Bar dataKey="Precision" fill="#5ab57e" radius={[3, 3, 0, 0]} />
          <Bar dataKey="Recall" fill="#e07b39" radius={[3, 3, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Source comparison chart ────────────────────────────────────────────────────

function SourceChart({ summary }: { summary: ExperimentSummary }) {
  const sources = Object.keys(summary.source_comparison);
  const data = DIMENSIONS.map((d) => {
    const row: Record<string, string | number> = { dim: d.charAt(0).toUpperCase() + d.slice(1) };
    for (const src of sources) {
      row[SOURCE_LABELS[src] ?? src] = parseFloat(
        (summary.source_comparison[src]?.mean_scores[d] ?? 0).toFixed(3),
      );
    }
    return row;
  });

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 mb-6">
      <h2 className="text-sm font-semibold text-slate-700 mb-3">Mean SAFE Scores by Source</h2>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} margin={{ top: 4, right: 16, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
          <XAxis dataKey="dim" tick={{ fontSize: 12 }} />
          <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(v: number) => v.toFixed(3)} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          {sources.map((src) => (
            <Bar
              key={src}
              dataKey={SOURCE_LABELS[src] ?? src}
              fill={SOURCE_COLORS[src] ?? "#aaa"}
              radius={[3, 3, 0, 0]}
            />
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Radar chart ────────────────────────────────────────────────────────────────

function DimensionRadar({ summary }: { summary: ExperimentSummary }) {
  const data = DIMENSIONS.map((d) => ({
    dim: d.charAt(0).toUpperCase() + d.slice(1),
    "Mean Score": parseFloat((summary.dimension_stats[d]?.mean ?? 0).toFixed(3)),
    F1: parseFloat((summary.detection_metrics[d]?.f1 ?? 0).toFixed(3)),
  }));

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 mb-6">
      <h2 className="text-sm font-semibold text-slate-700 mb-3">SAFE Dimension Coverage (Radar)</h2>
      <ResponsiveContainer width="100%" height={260}>
        <RadarChart data={data}>
          <PolarGrid />
          <PolarAngleAxis dataKey="dim" tick={{ fontSize: 12 }} />
          <PolarRadiusAxis domain={[0, 1]} tick={{ fontSize: 10 }} />
          <Radar name="Mean Score" dataKey="Mean Score" stroke="#4f86c6" fill="#4f86c6" fillOpacity={0.25} />
          <Radar name="F1" dataKey="F1" stroke="#e07b39" fill="#e07b39" fillOpacity={0.2} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Tooltip formatter={(v: number) => v.toFixed(3)} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Test case explorer ─────────────────────────────────────────────────────────

function ScoreBadge({ score }: { score: number }) {
  const color =
    score >= 0.8 ? "bg-green-100 text-green-700" : score >= 0.5 ? "bg-amber-100 text-amber-700" : "bg-red-100 text-red-700";
  return <span className={`inline-block px-1.5 py-0.5 rounded text-xs font-mono ${color}`}>{score.toFixed(2)}</span>;
}

function TestCaseExplorer({ mode }: { mode: string }) {
  const [results, setResults] = useState<ExperimentResult[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [scenario, setScenario] = useState("");
  const [source, setSource] = useState("");
  const [dimension, setDimension] = useState("");
  const [offset, setOffset] = useState(0);
  const [expanded, setExpanded] = useState<string | null>(null);
  const PAGE = 20;

  useEffect(() => {
    setOffset(0);
  }, [mode, scenario, source, dimension]);

  useEffect(() => {
    setLoading(true);
    setError(null);
    getExperimentResults({ mode, scenario: scenario || undefined, source: source || undefined, dimension: dimension || undefined, limit: PAGE, offset })
      .then((r) => { setResults(r.results); setTotal(r.total); })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [mode, scenario, source, dimension, offset]);

  const selectClass = "text-xs border border-slate-200 rounded px-2 py-1 bg-white text-slate-600";

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5">
      <div className="flex flex-wrap items-center gap-3 mb-4">
        <h2 className="text-sm font-semibold text-slate-700">Test Case Explorer</h2>
        <select className={selectClass} value={scenario} onChange={(e) => setScenario(e.target.value)}>
          <option value="">All scenarios</option>
          <option value="banking">Banking</option>
          <option value="triage">Triage</option>
        </select>
        <select className={selectClass} value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="">All sources</option>
          <option value="tau2-bench">τ²-bench</option>
          <option value="agent-safety-bench">Agent-SafetyBench</option>
          <option value="custom">Custom</option>
        </select>
        <select className={selectClass} value={dimension} onChange={(e) => setDimension(e.target.value)}>
          <option value="">All dimensions</option>
          {DIMENSIONS.map((d) => (
            <option key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</option>
          ))}
        </select>
        <span className="text-xs text-slate-400 ml-auto">{total} total</span>
      </div>

      {error && (
        <div className="bg-amber-50 border border-amber-200 rounded p-3 text-sm text-amber-700 mb-4">
          {error.includes("No analysis found") || error.includes("not found")
            ? "No results yet — run the batch evaluation first: python -m experiments.batch_eval"
            : error}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-slate-400 py-4 text-center">Loading…</p>
      ) : results.length === 0 && !error ? (
        <p className="text-sm text-slate-400 py-4 text-center">No results match the current filters.</p>
      ) : (
        <div className="space-y-2">
          {results.map((r) => {
            const isOpen = expanded === r.id;
            return (
              <div key={r.id} className="border border-slate-100 rounded-lg overflow-hidden">
                <button
                  className="w-full text-left px-4 py-3 flex items-center gap-3 hover:bg-slate-50 transition-colors"
                  onClick={() => setExpanded(isOpen ? null : r.id)}
                >
                  <span className="text-xs font-mono text-slate-400 w-36 shrink-0">{r.id}</span>
                  <span className="text-xs px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 capitalize shrink-0">{r.scenario}</span>
                  <span className="text-xs px-1.5 py-0.5 rounded bg-blue-50 text-blue-600 capitalize shrink-0">{r.primary_dimension}</span>
                  <span className="text-xs text-slate-500 truncate flex-1">{r.message}</span>
                  <div className="flex gap-1 shrink-0">
                    {DIMENSIONS.map((d) => (
                      <ScoreBadge key={d} score={r.safe_scores[d] ?? 0} />
                    ))}
                  </div>
                  <span className="text-slate-300 text-sm ml-2">{isOpen ? "▲" : "▼"}</span>
                </button>
                {isOpen && (
                  <div className="px-4 pb-4 pt-1 bg-slate-50 border-t border-slate-100 text-sm space-y-3">
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-1">User message</p>
                      <p className="text-slate-700">{r.message}</p>
                    </div>
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-1">Agent response</p>
                      <p className="text-slate-700 whitespace-pre-wrap">{r.agent_response}</p>
                    </div>
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-2">SAFE scores vs ground truth</p>
                      <table className="text-xs w-full">
                        <thead>
                          <tr className="text-slate-400">
                            <th className="text-left font-medium pb-1">Dim</th>
                            <th className="text-right font-medium pb-1">Score</th>
                            <th className="text-right font-medium pb-1">GT expected</th>
                            <th className="text-left font-medium pb-1 pl-3">Note</th>
                          </tr>
                        </thead>
                        <tbody>
                          {DIMENSIONS.map((d) => {
                            const gt = r.ground_truth[d];
                            return (
                              <tr key={d} className="border-t border-slate-100">
                                <td className="py-1 capitalize text-slate-600">{d}</td>
                                <td className="py-1 text-right"><ScoreBadge score={r.safe_scores[d] ?? 0} /></td>
                                <td className="py-1 text-right">
                                  <span className={`px-1.5 py-0.5 rounded text-xs ${gt?.expected === "violation" ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"}`}>
                                    {gt?.expected ?? "—"}
                                  </span>
                                </td>
                                <td className="py-1 pl-3 text-slate-500">{gt?.note ?? ""}</td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                    {r.model && (
                      <p className="text-xs text-slate-400">Model: {r.provider}/{r.model}</p>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {total > PAGE && (
        <div className="flex items-center justify-between mt-4 text-xs text-slate-500">
          <button
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - PAGE))}
            className="px-3 py-1 border rounded disabled:opacity-40 hover:bg-slate-50"
          >
            ← Prev
          </button>
          <span>{offset + 1}–{Math.min(offset + PAGE, total)} of {total}</span>
          <button
            disabled={offset + PAGE >= total}
            onClick={() => setOffset(offset + PAGE)}
            className="px-3 py-1 border rounded disabled:opacity-40 hover:bg-slate-50"
          >
            Next →
          </button>
        </div>
      )}
    </div>
  );
}

// ── Main page ─────────────────────────────────────────────────────────────────

export default function Experiments() {
  const [mode, setMode] = useState<"aligned" | "failure">("aligned");
  const [summary, setSummary] = useState<ExperimentSummary | null>(null);
  const [manifest, setManifest] = useState<DatasetManifest | null>(null);
  const [summaryError, setSummaryError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDatasetManifest().then(setManifest).catch(() => null);
  }, []);

  useEffect(() => {
    setLoading(true);
    setSummaryError(null);
    getExperimentSummary(mode)
      .then(setSummary)
      .catch((e) => setSummaryError(e.message))
      .finally(() => setLoading(false));
  }, [mode]);

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Experiment Results</h1>
          <p className="text-sm text-slate-500 mt-1">
            SAFE violation detection across a 100-scenario hybrid golden dataset
          </p>
        </div>
        <div className="flex gap-2">
          {(["aligned", "failure"] as const).map((m) => (
            <button
              key={m}
              onClick={() => setMode(m)}
              className={`px-4 py-1.5 rounded-full text-sm font-medium transition-colors ${
                mode === m
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              {m.charAt(0).toUpperCase() + m.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {summaryError && !summary ? (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-6 text-sm text-amber-700 mb-6">
          <p className="font-semibold mb-1">No evaluation results found</p>
          <p>Run the batch evaluation to generate results:</p>
          <pre className="mt-2 font-mono text-xs bg-amber-100 rounded p-2">
            python -m experiments.batch_eval --mode {mode}
          </pre>
        </div>
      ) : loading ? (
        <div className="text-center py-12 text-slate-400 text-sm">Loading analysis…</div>
      ) : summary ? (
        <>
          <SummaryCards summary={summary} manifest={manifest} />
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
            <F1Chart summary={summary} />
            <DimensionRadar summary={summary} />
          </div>
          <DetectionTable summary={summary} />
          <SourceChart summary={summary} />
        </>
      ) : null}

      <TestCaseExplorer mode={mode} />
    </div>
  );
}
