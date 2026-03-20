import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { Loader2, ArrowLeft, RefreshCw } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { getEvaluation } from "../api/client";
import type { EvaluationDetail } from "../types";
import StatusBadge from "../components/StatusBadge";
import MetricCard from "../components/MetricCard";

export default function EvaluationResults() {
  const { id } = useParams();
  const [data, setData] = useState<EvaluationDetail | null>(null);
  const [loading, setLoading] = useState(true);

  const load = () => {
    if (!id) return;
    getEvaluation(Number(id)).then(setData).finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, [id]);

  // Auto-refresh if running
  useEffect(() => {
    if (!data || data.status !== "running") return;
    const interval = setInterval(load, 3000);
    return () => clearInterval(interval);
  }, [data?.status]);

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;
  if (!data) return <p className="text-red-500">Evaluation not found.</p>;

  const numericMetrics = Object.entries(data.metrics).filter(([, v]) => typeof v === "number") as [string, number][];
  const chartData = numericMetrics.map(([key, value]) => ({ name: key.replace(/\./g, "\n"), value: Math.round(value * 1000) / 1000 }));

  // Get score columns from row results
  const rows = data.row_results || [];
  const outputCols = rows.length > 0 ? Object.keys(rows[0]).filter(k => k.startsWith("outputs.")) : [];
  const inputQuery = rows.length > 0 && "inputs.query" in rows[0] ? "inputs.query" : null;

  return (
    <div className="space-y-8">
      <div className="flex items-center gap-4">
        <Link to="/evaluations" className="text-gray-400 hover:text-gray-600"><ArrowLeft size={20} /></Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold">{data.name}</h1>
          <p className="text-sm text-gray-500 mt-1">Dataset: {data.dataset_name} | Industry: <span className="capitalize">{data.industry}</span> | Evaluators: {data.evaluators.join(", ")}</p>
        </div>
        <StatusBadge status={data.status} />
        {data.status === "running" && <Loader2 className="animate-spin text-blue-500" size={20} />}
        <button onClick={load} className="text-gray-400 hover:text-gray-600"><RefreshCw size={16} /></button>
      </div>

      {data.status === "failed" && data.error_message && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-sm text-red-700">{data.error_message}</div>
      )}

      {data.status === "running" && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-700 flex items-center gap-2">
          <Loader2 className="animate-spin" size={16} /> Evaluation is running. Results will appear automatically.
        </div>
      )}

      {numericMetrics.length > 0 && (
        <>
          {/* Metric Cards */}
          <div>
            <h2 className="text-lg font-semibold mb-3">Aggregate Metrics</h2>
            <div className="grid grid-cols-4 gap-4">
              {numericMetrics.map(([key, value]) => (
                <MetricCard key={key} title={key} value={value} />
              ))}
            </div>
          </div>

          {/* Chart */}
          <div>
            <h2 className="text-lg font-semibold mb-3">Score Overview</h2>
            <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-6" style={{ height: 350 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ bottom: 60 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" angle={-30} textAnchor="end" fontSize={11} interval={0} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="value" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}

      {/* Row Results */}
      {rows.length > 0 && (
        <div>
          <h2 className="text-lg font-semibold mb-3">Row-Level Results ({rows.length} rows)</h2>
          <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-x-auto">
            <table className="text-xs w-full">
              <thead className="bg-gray-50 text-gray-500">
                <tr>
                  <th className="px-3 py-2 text-left font-medium">#</th>
                  {inputQuery && <th className="px-3 py-2 text-left font-medium max-w-xs">Query</th>}
                  {outputCols.map(c => <th key={c} className="px-3 py-2 text-left font-medium">{c.replace("outputs.", "")}</th>)}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {rows.map((row, i) => (
                  <tr key={i} className="hover:bg-gray-50">
                    <td className="px-3 py-2 text-gray-400">{i}</td>
                    {inputQuery && <td className="px-3 py-2 max-w-xs truncate">{String(row[inputQuery] ?? "")}</td>}
                    {outputCols.map(c => {
                      const val = row[c];
                      return <td key={c} className="px-3 py-2">{typeof val === "number" ? val.toFixed(4) : String(val ?? "")}</td>;
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
