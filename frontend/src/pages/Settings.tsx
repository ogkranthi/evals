import { useEffect, useState } from "react";
import { Loader2, CheckCircle2, XCircle } from "lucide-react";
import { getConfig } from "../api/client";
import type { ConfigStatus } from "../types";

export default function Settings() {
  const [config, setConfig] = useState<ConfigStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { getConfig().then(setConfig).finally(() => setLoading(false)); }, []);

  if (loading) return <div className="flex items-center gap-2 text-gray-500"><Loader2 className="animate-spin" size={20} /> Loading...</div>;

  const tiers = config ? [
    {
      name: "Tier 1 - Local NLP Metrics",
      ok: config.tier1_local,
      desc: "F1, BLEU, ROUGE, METEOR, GLEU. Run locally with no API keys.",
      setup: "Always available. No configuration needed.",
    },
    {
      name: "Tier 2 - AI-Assisted Quality",
      ok: config.tier2_ai_assisted,
      desc: `Coherence, Fluency, Relevance, Groundedness, Similarity. Provider: ${config.tier2_provider || "none"}.`,
      setup: "Set AZURE_OPENAI_ENDPOINT + AZURE_OPENAI_API_KEY + AZURE_OPENAI_DEPLOYMENT in .env. Or set OPENAI_API_KEY for standard OpenAI.",
    },
    {
      name: "Tier 3 - Safety Evaluators",
      ok: config.tier3_safety,
      desc: "Content safety: Violence, Sexual, SelfHarm, HateUnfairness. Requires Microsoft Foundry project.",
      setup: "Set AZURE_SUBSCRIPTION_ID + AZURE_RESOURCE_GROUP_NAME + AZURE_PROJECT_NAME in .env, then run: az login.",
    },
    {
      name: "Tier 4 - Cloud Batch Evaluation",
      ok: config.tier4_cloud,
      desc: "Run evaluations at scale in the cloud via azure-ai-projects.",
      setup: "Set AZURE_AI_PROJECT_ENDPOINT in .env.",
    },
  ] : [];

  return (
    <div className="space-y-6 max-w-3xl">
      <h1 className="text-2xl font-bold">Settings</h1>
      <p className="text-sm text-gray-500">Configure evaluation tiers by setting environment variables in the <code className="bg-gray-100 px-1 rounded">.env</code> file at the project root.</p>

      <div className="space-y-4">
        {tiers.map(t => (
          <div key={t.name} className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
            <div className="flex items-center gap-3 mb-2">
              {t.ok ? <CheckCircle2 size={20} className="text-green-500 shrink-0" /> : <XCircle size={20} className="text-gray-300 shrink-0" />}
              <h3 className="font-semibold">{t.name}</h3>
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${t.ok ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>
                {t.ok ? "Active" : "Not configured"}
              </span>
            </div>
            <p className="text-sm text-gray-600 ml-8">{t.desc}</p>
            {!t.ok && (
              <div className="ml-8 mt-3 bg-gray-50 rounded-lg p-3 text-xs text-gray-500 font-mono">{t.setup}</div>
            )}
          </div>
        ))}
      </div>

      <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
        <h3 className="font-semibold mb-2">Quick Start</h3>
        <ol className="text-sm text-gray-600 space-y-2 list-decimal list-inside">
          <li>Copy <code className="bg-gray-100 px-1 rounded">.env.example</code> to <code className="bg-gray-100 px-1 rounded">.env</code></li>
          <li>Fill in your API keys for the tiers you want to use</li>
          <li>Restart the backend server</li>
          <li>Refresh this page to see updated status</li>
        </ol>
      </div>
    </div>
  );
}
