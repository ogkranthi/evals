import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Database, PlayCircle, CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { getConfig, listEvaluations, listIndustries } from "../api/client";
import type { ConfigStatus, EvaluationSummary, IndustryTemplate } from "../types";
import StatusBadge from "../components/StatusBadge";

export default function Dashboard() {
  const [config, setConfig] = useState<ConfigStatus | null>(null);
  const [evals, setEvals] = useState<EvaluationSummary[]>([]);
  const [industries, setIndustries] = useState<IndustryTemplate[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getConfig(), listEvaluations(), listIndustries()])
      .then(([c, e, i]) => { setConfig(c); setEvals(e); setIndustries(i); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;

  const tiers = config ? [
    { name: "Tier 1 - Local NLP", ok: config.tier1_local },
    { name: "Tier 2 - AI Assisted", ok: config.tier2_ai_assisted },
    { name: "Tier 3 - Safety", ok: config.tier3_safety },
    { name: "Tier 4 - Cloud", ok: config.tier4_cloud },
  ] : [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">AI Evaluation Platform</h1>
        <p className="text-gray-500 mt-1">Evaluate AI systems across industries with Microsoft Foundry</p>
      </div>

      {/* Quick Actions */}
      <div className="flex gap-4">
        <Link to="/datasets" className="flex items-center gap-2 bg-white border border-gray-200 rounded-lg px-4 py-3 shadow-sm hover:border-indigo-300 transition-colors">
          <Database size={18} className="text-indigo-600" /> Upload Dataset
        </Link>
        <Link to="/evaluations/new" className="flex items-center gap-2 bg-indigo-600 text-white rounded-lg px-4 py-3 shadow-sm hover:bg-indigo-700 transition-colors">
          <PlayCircle size={18} /> New Evaluation
        </Link>
      </div>

      {/* Tier Status */}
      <div>
        <h2 className="text-lg font-semibold mb-3">Configuration Status</h2>
        <div className="grid grid-cols-4 gap-4">
          {tiers.map(t => (
            <div key={t.name} className="bg-white rounded-lg border border-gray-200 shadow-sm p-4 flex items-center gap-3">
              {t.ok ? <CheckCircle2 size={20} className="text-green-500" /> : <XCircle size={20} className="text-gray-300" />}
              <div>
                <p className="text-sm font-medium">{t.name}</p>
                <p className="text-xs text-gray-400">{t.ok ? "Configured" : "Not configured"}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Evaluations */}
      <div>
        <h2 className="text-lg font-semibold mb-3">Recent Evaluations</h2>
        {evals.length === 0 ? (
          <p className="text-gray-400 text-sm">No evaluations yet. <Link to="/evaluations/new" className="text-indigo-600 hover:underline">Run your first one.</Link></p>
        ) : (
          <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-gray-500 text-left">
                <tr>
                  <th className="px-4 py-3 font-medium">Name</th>
                  <th className="px-4 py-3 font-medium">Dataset</th>
                  <th className="px-4 py-3 font-medium">Industry</th>
                  <th className="px-4 py-3 font-medium">Status</th>
                  <th className="px-4 py-3 font-medium">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {evals.slice(0, 5).map(e => (
                  <tr key={e.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3"><Link to={`/evaluations/${e.id}`} className="text-indigo-600 hover:underline">{e.name}</Link></td>
                    <td className="px-4 py-3 text-gray-600">{e.dataset_name}</td>
                    <td className="px-4 py-3 text-gray-600 capitalize">{e.industry}</td>
                    <td className="px-4 py-3"><StatusBadge status={e.status} /></td>
                    <td className="px-4 py-3 text-gray-400">{new Date(e.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Industry Templates */}
      <div>
        <h2 className="text-lg font-semibold mb-3">Industry Templates</h2>
        <div className="grid grid-cols-3 gap-4">
          {industries.map(ind => (
            <Link key={ind.id} to={`/evaluations/new?industry=${ind.id}`} className="bg-white rounded-lg border border-gray-200 shadow-sm p-5 hover:border-indigo-300 transition-colors">
              <h3 className="font-semibold">{ind.name}</h3>
              <p className="text-sm text-gray-500 mt-1 line-clamp-2">{ind.description}</p>
              <p className="text-xs text-indigo-600 mt-2">{ind.recommended_evaluators.length} recommended evaluators</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
