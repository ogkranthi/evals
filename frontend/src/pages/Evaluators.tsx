import { useEffect, useState } from "react";
import { Loader2, Trash2, Pencil, Plus, X, Save } from "lucide-react";
import { listBuiltInEvaluators, listCustomEvaluators, deleteCustomEvaluator, createCustomEvaluator, updateCustomEvaluator, listIndustries } from "../api/client";
import type { BuiltInEvaluator, CustomEvaluator, IndustryTemplate } from "../types";

type Tab = "generic" | "industry" | "create";

interface EditorState {
  id?: number;
  name: string;
  display_name: string;
  description: string;
  industry: string;
  system_prompt: string;
}

const EMPTY_EDITOR: EditorState = { name: "", display_name: "", description: "", industry: "general", system_prompt: "" };

const RUBRIC_TEMPLATE = `You are an evaluator for [DOMAIN]. Rate the response on a scale of 1-5:

1 = [describe worst case]
2 = [describe poor case]
3 = [describe acceptable case]
4 = [describe good case]
5 = [describe excellent case]

Return ONLY a JSON object: {"score": <1-5>, "reason": "<brief explanation>"}`;

export default function Evaluators() {
  const [allEvaluators, setAllEvaluators] = useState<BuiltInEvaluator[]>([]);
  const [custom, setCustom] = useState<CustomEvaluator[]>([]);
  const [industries, setIndustries] = useState<IndustryTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<Tab>("generic");
  const [editor, setEditor] = useState<EditorState | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const refresh = () => {
    Promise.all([listBuiltInEvaluators(), listCustomEvaluators(), listIndustries()])
      .then(([b, c, i]) => { setAllEvaluators(b); setCustom(c); setIndustries(i); })
      .finally(() => setLoading(false));
  };

  useEffect(() => { refresh(); }, []);

  const handleDelete = async (id: number) => {
    await deleteCustomEvaluator(id);
    refresh();
  };

  const handleEdit = (ev: CustomEvaluator) => {
    setEditor({
      id: ev.id,
      name: ev.name,
      display_name: ev.display_name,
      description: ev.description,
      industry: ev.industry,
      system_prompt: (ev.definition as any)?.system_prompt || "",
    });
    setTab("create");
  };

  const handleNew = () => {
    setEditor({ ...EMPTY_EDITOR });
    setTab("create");
  };

  const handleSave = async () => {
    if (!editor || !editor.name || !editor.display_name || !editor.system_prompt) {
      setError("Name, display name, and rubric prompt are required.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      const body = {
        name: editor.name,
        display_name: editor.display_name,
        description: editor.description,
        industry: editor.industry,
        eval_type: "prompt" as const,
        definition: { system_prompt: editor.system_prompt },
      };
      if (editor.id) {
        await updateCustomEvaluator(editor.id, body);
      } else {
        await createCustomEvaluator(body);
      }
      setEditor(null);
      setTab("industry");
      refresh();
    } catch (e: any) { setError(e.message); }
    finally { setSaving(false); }
  };

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;

  const genericEvals = allEvaluators.filter(e => !e.category.startsWith("Industry:") && e.category !== "Custom");
  const industryEvals = allEvaluators.filter(e => e.category.startsWith("Industry:") || e.category === "Custom");

  const groupBy = (evs: BuiltInEvaluator[]) =>
    evs.reduce<Record<string, BuiltInEvaluator[]>>((acc, ev) => {
      (acc[ev.category] = acc[ev.category] || []).push(ev);
      return acc;
    }, {});

  const tierColor: Record<number, string> = {
    1: "bg-green-100 text-green-700",
    2: "bg-blue-100 text-blue-700",
    3: "bg-purple-100 text-purple-700",
  };

  const tabs: { key: Tab; label: string; count?: number }[] = [
    { key: "generic", label: "Generic", count: genericEvals.length },
    { key: "industry", label: "Industry & Custom", count: custom.length },
    { key: "create", label: editor?.id ? "Edit Evaluator" : "Create Evaluator" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Evaluators</h1>
          <p className="text-sm text-gray-500 mt-1">{genericEvals.length} generic + {custom.length} industry/custom evaluators</p>
        </div>
        <button onClick={handleNew} className="flex items-center gap-2 bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm hover:bg-indigo-700">
          <Plus size={16} /> Create Evaluator
        </button>
      </div>

      <div className="flex gap-2 border-b border-gray-200">
        {tabs.map(t => (
          <button key={t.key} onClick={() => setTab(t.key)} className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${tab === t.key ? "border-indigo-600 text-indigo-600" : "border-transparent text-gray-500 hover:text-gray-700"}`}>
            {t.label}{t.count !== undefined ? ` (${t.count})` : ""}
          </button>
        ))}
      </div>

      {/* Generic evaluators */}
      {tab === "generic" && (
        <div className="space-y-6">
          {Object.entries(groupBy(genericEvals)).map(([category, evs]) => (
            <div key={category}>
              <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">{category}</h3>
              <div className="grid grid-cols-2 gap-3">
                {evs.map(ev => (
                  <div key={ev.name} className="bg-white rounded-lg border border-gray-200 shadow-sm p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <p className="font-medium text-sm">{ev.display_name}</p>
                      <span className={`text-xs px-1.5 py-0.5 rounded font-medium ${tierColor[ev.tier] || "bg-gray-100 text-gray-700"}`}>Tier {ev.tier}</span>
                    </div>
                    <p className="text-xs text-gray-500 mb-2">{ev.description}</p>
                    <div className="flex items-center gap-4 text-xs text-gray-400">
                      <span>Fields: {ev.required_fields.join(", ")}</span>
                      <span>Range: {ev.score_range}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Industry & Custom evaluators (editable) */}
      {tab === "industry" && (
        <div className="space-y-4">
          <p className="text-sm text-gray-500">These evaluators use LLM-as-judge with editable rubric prompts. Click the pencil icon to edit a rubric.</p>
          {custom.length === 0 ? (
            <p className="text-gray-400 text-sm py-8 text-center">No custom evaluators yet. <button onClick={handleNew} className="text-indigo-600 hover:underline">Create one.</button></p>
          ) : (
            (() => {
              const grouped = custom.reduce<Record<string, CustomEvaluator[]>>((acc, ev) => {
                const label = ev.industry === "general" ? "Custom" : ev.industry.replace("_", " ").replace(/\b\w/g, c => c.toUpperCase());
                (acc[label] = acc[label] || []).push(ev);
                return acc;
              }, {});
              return Object.entries(grouped).map(([group, evs]) => (
                <div key={group}>
                  <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">{group}</h3>
                  <div className="space-y-2">
                    {evs.map(ev => (
                      <div key={ev.id} className="bg-white rounded-lg border border-gray-200 shadow-sm p-4">
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <p className="font-medium text-sm">{ev.display_name}</p>
                              <span className="text-xs px-1.5 py-0.5 rounded font-medium bg-blue-100 text-blue-700">Prompt-based</span>
                            </div>
                            <p className="text-xs text-gray-500 mt-1">{ev.description}</p>
                            <details className="mt-2">
                              <summary className="text-xs text-indigo-600 cursor-pointer hover:underline">View rubric prompt</summary>
                              <pre className="mt-2 text-xs bg-gray-50 rounded p-3 whitespace-pre-wrap text-gray-600 max-h-48 overflow-auto">
                                {(ev.definition as any)?.system_prompt || "No rubric defined"}
                              </pre>
                            </details>
                          </div>
                          <div className="flex items-center gap-2 ml-4">
                            <button onClick={() => handleEdit(ev)} className="text-gray-400 hover:text-indigo-600 p-1"><Pencil size={14} /></button>
                            <button onClick={() => handleDelete(ev.id)} className="text-gray-400 hover:text-red-600 p-1"><Trash2 size={14} /></button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ));
            })()
          )}
        </div>
      )}

      {/* Create / Edit form */}
      {tab === "create" && (
        <div className="max-w-2xl space-y-4">
          <h3 className="font-semibold">{editor?.id ? "Edit Evaluator" : "Create New Evaluator"}</h3>
          {error && <p className="text-sm text-red-600 bg-red-50 p-2 rounded">{error}</p>}

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Evaluator ID *</label>
              <input type="text" value={editor?.name || ""} onChange={e => setEditor(prev => prev ? { ...prev, name: e.target.value } : null)}
                placeholder="e.g., healthcare:dosage_check" className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
              <p className="text-xs text-gray-400 mt-1">Use industry:name format for industry evaluators</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Display Name *</label>
              <input type="text" value={editor?.display_name || ""} onChange={e => setEditor(prev => prev ? { ...prev, display_name: e.target.value } : null)}
                placeholder="e.g., Dosage Accuracy Check" className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Industry</label>
              <select value={editor?.industry || "general"} onChange={e => setEditor(prev => prev ? { ...prev, industry: e.target.value } : null)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm">
                <option value="general">General / Custom</option>
                {industries.map(i => <option key={i.id} value={i.id}>{i.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
              <input type="text" value={editor?.description || ""} onChange={e => setEditor(prev => prev ? { ...prev, description: e.target.value } : null)}
                placeholder="What does this evaluator measure?" className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
            </div>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="block text-sm font-medium text-gray-700">Rubric Prompt *</label>
              {!editor?.system_prompt && (
                <button onClick={() => setEditor(prev => prev ? { ...prev, system_prompt: RUBRIC_TEMPLATE } : null)}
                  className="text-xs text-indigo-600 hover:underline">Load template</button>
              )}
            </div>
            <textarea value={editor?.system_prompt || ""} onChange={e => setEditor(prev => prev ? { ...prev, system_prompt: e.target.value } : null)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm font-mono" rows={14}
              placeholder="Enter the system prompt that will be sent to the LLM judge..." />
            <p className="text-xs text-gray-400 mt-1">The LLM will receive this as a system message, with the query + response as the user message. It should return JSON: {`{"score": 1-5, "reason": "..."}`}</p>
          </div>

          <div className="flex items-center gap-3">
            <button onClick={handleSave} disabled={saving}
              className="flex items-center gap-2 bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm hover:bg-indigo-700 disabled:opacity-50">
              {saving ? <Loader2 size={14} className="animate-spin" /> : <Save size={14} />}
              {editor?.id ? "Save Changes" : "Create Evaluator"}
            </button>
            <button onClick={() => { setEditor(null); setTab("industry"); }} className="flex items-center gap-2 text-gray-500 hover:text-gray-700 text-sm">
              <X size={14} /> Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
