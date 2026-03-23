import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { Loader2, PlayCircle } from "lucide-react";
import { listDatasets, listBuiltInEvaluators, listIndustries, createEvaluation, getConfig } from "../api/client";
import type { Dataset, BuiltInEvaluator, IndustryTemplate, ConfigStatus } from "../types";

export default function NewEvaluation() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [evaluators, setEvaluators] = useState<BuiltInEvaluator[]>([]);
  const [industries, setIndustries] = useState<IndustryTemplate[]>([]);
  const [config, setConfig] = useState<ConfigStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const [industry, setIndustry] = useState(params.get("industry") || "general");
  const [datasetId, setDatasetId] = useState<number | "">("");
  const [selected, setSelected] = useState<string[]>([]);
  const [name, setName] = useState("");

  useEffect(() => {
    Promise.all([listDatasets(), listBuiltInEvaluators(), listIndustries(), getConfig()])
      .then(([d, e, i, c]) => { setDatasets(d); setEvaluators(e); setIndustries(i); setConfig(c); })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    const tmpl = industries.find(i => i.id === industry);
    if (tmpl) setSelected(tmpl.recommended_evaluators.filter(e => evaluators.some(ev => ev.name === e)));
  }, [industry, industries, evaluators]);

  const tierAvailable = (tier: number) => {
    if (!config) return false;
    if (tier === 1) return true;
    if (tier === 2) return config.tier2_ai_assisted;
    if (tier === 3) return config.tier3_safety;
    return false;
  };

  const toggleEval = (name: string) => {
    setSelected(prev => prev.includes(name) ? prev.filter(n => n !== name) : [...prev, name]);
  };

  const handleSubmit = async () => {
    if (!datasetId || !name || selected.length === 0) return;
    setSubmitting(true);
    setError("");
    try {
      const ev = await createEvaluation({ name, dataset_id: datasetId as number, industry, evaluators: selected });
      navigate(`/evaluations/${ev.id}`);
    } catch (e: any) { setError(e.message); setSubmitting(false); }
  };

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;

  const grouped = evaluators.reduce<Record<string, BuiltInEvaluator[]>>((acc, ev) => {
    (acc[ev.category] = acc[ev.category] || []).push(ev);
    return acc;
  }, {});

  return (
    <div className="space-y-8 max-w-3xl">
      <h1 className="text-2xl font-bold">New Evaluation</h1>
      {error && <p className="text-sm text-red-600 bg-red-50 p-3 rounded-lg">{error}</p>}

      {/* Step 1: Industry */}
      <div>
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">1. Select Industry</h2>
        <div className="grid grid-cols-3 gap-3">
          {industries.map(ind => (
            <button key={ind.id} onClick={() => setIndustry(ind.id)}
              className={`text-left p-4 rounded-lg border text-sm transition-colors ${industry === ind.id ? "border-indigo-500 bg-indigo-50 ring-1 ring-indigo-500" : "border-gray-200 bg-white hover:border-gray-300"}`}>
              <p className="font-medium">{ind.name}</p>
              <p className="text-xs text-gray-500 mt-1 line-clamp-1">{ind.description}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Step 2: Dataset */}
      <div>
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">2. Select Dataset</h2>
        {datasets.length === 0 ? (
          <p className="text-sm text-gray-400">No datasets uploaded. <a href="/datasets" className="text-indigo-600 hover:underline">Upload one first.</a></p>
        ) : (
          <select value={datasetId} onChange={e => setDatasetId(Number(e.target.value))} className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm">
            <option value="">Choose a dataset...</option>
            {datasets.map(d => <option key={d.id} value={d.id}>{d.name} ({d.row_count} rows, {d.fields.join(", ")})</option>)}
          </select>
        )}
      </div>

      {/* Step 3: Evaluators */}
      <div>
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">3. Select Evaluators</h2>
        <div className="space-y-4">
          {Object.entries(grouped).map(([category, evs]) => (
            <div key={category}>
              <p className="text-sm font-medium text-gray-700 mb-2">{category}</p>
              <div className="grid grid-cols-2 gap-2">
                {evs.map(ev => {
                  const available = tierAvailable(ev.tier);
                  return (
                    <label key={ev.name} className={`flex items-start gap-2 p-3 rounded-lg border text-sm ${!available ? "opacity-40 cursor-not-allowed bg-gray-50" : "bg-white cursor-pointer hover:border-gray-300"} ${selected.includes(ev.name) ? "border-indigo-500 bg-indigo-50" : "border-gray-200"}`}>
                      <input type="checkbox" checked={selected.includes(ev.name)} onChange={() => available && toggleEval(ev.name)} disabled={!available} className="mt-0.5" />
                      <div>
                        <p className="font-medium">{ev.display_name} <span className="text-xs text-gray-400">Tier {ev.tier}</span></p>
                        <p className="text-xs text-gray-500">{ev.description}</p>
                      </div>
                    </label>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Step 4: Name & Submit */}
      <div className="space-y-4">
        <div>
          <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">4. Name & Run</h2>
          <input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="e.g., Healthcare QA Eval - March 2026" className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
        </div>
        <button onClick={handleSubmit} disabled={!datasetId || !name || selected.length === 0 || submitting}
          className="flex items-center gap-2 bg-indigo-600 text-white rounded-lg px-6 py-3 font-medium hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed">
          {submitting ? <Loader2 size={18} className="animate-spin" /> : <PlayCircle size={18} />}
          {submitting ? "Starting..." : "Run Evaluation"}
        </button>
      </div>
    </div>
  );
}
