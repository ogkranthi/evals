import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Loader2, Trash2 } from "lucide-react";
import { listEvaluations, deleteEvaluation } from "../api/client";
import type { EvaluationSummary } from "../types";
import StatusBadge from "../components/StatusBadge";

export default function Evaluations() {
  const [evals, setEvals] = useState<EvaluationSummary[]>([]);
  const [loading, setLoading] = useState(true);

  const refresh = () => { listEvaluations().then(setEvals).finally(() => setLoading(false)); };
  useEffect(() => { refresh(); }, []);

  const handleDelete = async (id: number) => { await deleteEvaluation(id); refresh(); };

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Evaluations</h1>
        <Link to="/evaluations/new" className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm hover:bg-indigo-700">New Evaluation</Link>
      </div>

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
                <th className="px-4 py-3 font-medium">Evaluators</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Date</th>
                <th className="px-4 py-3 font-medium w-10"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {evals.map(e => (
                <tr key={e.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3"><Link to={`/evaluations/${e.id}`} className="text-indigo-600 hover:underline font-medium">{e.name}</Link></td>
                  <td className="px-4 py-3 text-gray-600">{e.dataset_name}</td>
                  <td className="px-4 py-3 text-gray-600 capitalize">{e.industry}</td>
                  <td className="px-4 py-3 text-gray-500">{e.evaluators.length}</td>
                  <td className="px-4 py-3"><StatusBadge status={e.status} /></td>
                  <td className="px-4 py-3 text-gray-400">{new Date(e.created_at).toLocaleDateString()}</td>
                  <td className="px-4 py-3">
                    <button onClick={() => handleDelete(e.id)} className="text-red-400 hover:text-red-600"><Trash2 size={14} /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
