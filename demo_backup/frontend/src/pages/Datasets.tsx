import { useEffect, useState } from "react";
import { Loader2, Upload, Trash2, ChevronDown, ChevronUp } from "lucide-react";
import { listDatasets, uploadDataset, deleteDataset, getDataset } from "../api/client";
import { listIndustries } from "../api/client";
import type { Dataset, DatasetPreview, IndustryTemplate } from "../types";

export default function Datasets() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [industries, setIndustries] = useState<IndustryTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [expanded, setExpanded] = useState<number | null>(null);
  const [preview, setPreview] = useState<DatasetPreview | null>(null);
  const [error, setError] = useState("");

  // Form state
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [desc, setDesc] = useState("");
  const [industry, setIndustry] = useState("general");

  const refresh = () => { listDatasets().then(setDatasets).finally(() => setLoading(false)); };

  useEffect(() => { refresh(); listIndustries().then(setIndustries); }, []);

  const handleUpload = async () => {
    if (!file || !name) return;
    setUploading(true);
    setError("");
    try {
      await uploadDataset(file, name, desc, industry);
      setShowForm(false); setFile(null); setName(""); setDesc("");
      refresh();
    } catch (e: any) { setError(e.message); }
    finally { setUploading(false); }
  };

  const handleExpand = async (id: number) => {
    if (expanded === id) { setExpanded(null); setPreview(null); return; }
    setExpanded(id);
    const p = await getDataset(id);
    setPreview(p);
  };

  const handleDelete = async (id: number) => {
    await deleteDataset(id);
    refresh();
  };

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Datasets</h1>
        <button onClick={() => setShowForm(!showForm)} className="flex items-center gap-2 bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm hover:bg-indigo-700">
          <Upload size={16} /> Upload Dataset
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-6 space-y-4">
          <h3 className="font-semibold">Upload New Dataset</h3>
          {error && <p className="text-sm text-red-600 bg-red-50 p-2 rounded">{error}</p>}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Name *</label>
              <input type="text" value={name} onChange={e => setName(e.target.value)} className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500" placeholder="My QA Dataset" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Industry</label>
              <select value={industry} onChange={e => setIndustry(e.target.value)} className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm">
                {industries.map(i => <option key={i.id} value={i.id}>{i.name}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea value={desc} onChange={e => setDesc(e.target.value)} className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" rows={2} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">File * (.jsonl, .csv, .json)</label>
            <input type="file" accept=".jsonl,.csv,.json" onChange={e => setFile(e.target.files?.[0] || null)} className="text-sm" />
          </div>
          <button onClick={handleUpload} disabled={!file || !name || uploading} className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2">
            {uploading && <Loader2 size={14} className="animate-spin" />} Upload
          </button>
        </div>
      )}

      {datasets.length === 0 ? (
        <p className="text-gray-400 text-sm">No datasets uploaded yet.</p>
      ) : (
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-gray-500 text-left">
              <tr>
                <th className="px-4 py-3 font-medium w-8"></th>
                <th className="px-4 py-3 font-medium">Name</th>
                <th className="px-4 py-3 font-medium">Industry</th>
                <th className="px-4 py-3 font-medium">Rows</th>
                <th className="px-4 py-3 font-medium">Fields</th>
                <th className="px-4 py-3 font-medium">Uploaded</th>
                <th className="px-4 py-3 font-medium w-10"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {datasets.map(ds => (
                <>
                  <tr key={ds.id} className="hover:bg-gray-50 cursor-pointer" onClick={() => handleExpand(ds.id)}>
                    <td className="px-4 py-3">{expanded === ds.id ? <ChevronUp size={14} /> : <ChevronDown size={14} />}</td>
                    <td className="px-4 py-3 font-medium">{ds.name}</td>
                    <td className="px-4 py-3 capitalize text-gray-600">{ds.industry}</td>
                    <td className="px-4 py-3 text-gray-600">{ds.row_count}</td>
                    <td className="px-4 py-3 text-gray-500 text-xs">{ds.fields.join(", ")}</td>
                    <td className="px-4 py-3 text-gray-400">{new Date(ds.created_at).toLocaleDateString()}</td>
                    <td className="px-4 py-3">
                      <button onClick={(e) => { e.stopPropagation(); handleDelete(ds.id); }} className="text-red-400 hover:text-red-600"><Trash2 size={14} /></button>
                    </td>
                  </tr>
                  {expanded === ds.id && preview && (
                    <tr key={`${ds.id}-preview`}>
                      <td colSpan={7} className="px-4 py-3 bg-gray-50">
                        <p className="text-xs font-medium text-gray-500 mb-2">Sample rows (first 5):</p>
                        <div className="overflow-x-auto">
                          <table className="text-xs w-full">
                            <thead><tr>{preview.fields.map(f => <th key={f} className="px-2 py-1 text-left text-gray-500 font-medium">{f}</th>)}</tr></thead>
                            <tbody>{preview.sample_rows.map((row, i) => (
                              <tr key={i} className="border-t border-gray-200">{preview.fields.map(f => <td key={f} className="px-2 py-1 max-w-xs truncate">{String(row[f] ?? "")}</td>)}</tr>
                            ))}</tbody>
                          </table>
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
