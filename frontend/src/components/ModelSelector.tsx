import { useEffect, useState } from "react";
import { ChevronDown, Cpu } from "lucide-react";
import { getProviders, type ProviderInfo } from "../api/client";

export interface ModelSelection {
  provider: string;
  model: string;
}

interface Props {
  value: ModelSelection | null;
  onChange: (sel: ModelSelection) => void;
  disabled?: boolean;
}

const PROVIDER_COLORS: Record<string, string> = {
  anthropic:     "text-orange-300 border-orange-700/60 bg-orange-950/30",
  openai:        "text-emerald-300 border-emerald-700/60 bg-emerald-950/30",
  azure_openai:  "text-blue-300 border-blue-700/60 bg-blue-950/30",
  azure_foundry: "text-cyan-300 border-cyan-700/60 bg-cyan-950/30",
};

const PROVIDER_BADGE: Record<string, string> = {
  anthropic:     "bg-orange-900/50 text-orange-200",
  openai:        "bg-emerald-900/50 text-emerald-200",
  azure_openai:  "bg-blue-900/50 text-blue-200",
  azure_foundry: "bg-cyan-900/50 text-cyan-200",
};

export default function ModelSelector({ value, onChange, disabled }: Props) {
  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    getProviders()
      .then((res) => {
        setProviders(res.providers);
        if (res.providers.length > 0 && !value) {
          const first = res.providers[0];
          onChange({ provider: first.id, model: first.default_model });
        }
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center gap-2 text-xs text-gray-500 px-3 py-2 bg-gray-900 border border-gray-700 rounded-lg">
        <Cpu className="w-3.5 h-3.5 animate-pulse" />
        Loading providers…
      </div>
    );
  }

  if (providers.length === 0) {
    return (
      <div className="text-xs text-red-400 px-3 py-2 bg-red-950/40 border border-red-800 rounded-lg">
        No providers configured — check your .env
      </div>
    );
  }

  const activeProvider = providers.find((p) => p.id === value?.provider) ?? providers[0];
  const colorClass = PROVIDER_COLORS[activeProvider.id] ?? "text-gray-300 border-gray-700 bg-gray-900";
  const badgeClass = PROVIDER_BADGE[activeProvider.id] ?? "bg-gray-800 text-gray-300";

  return (
    <div className="relative">
      <button
        disabled={disabled}
        onClick={() => setOpen((o) => !o)}
        className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border text-sm font-medium transition-colors disabled:opacity-50 ${colorClass}`}
      >
        <Cpu className="w-3.5 h-3.5" />
        <span className={`text-xs px-1.5 py-0.5 rounded font-semibold ${badgeClass}`}>
          {activeProvider.label}
        </span>
        <span className="text-gray-300">
          {value?.model ?? activeProvider.default_model}
        </span>
        <ChevronDown className={`w-3.5 h-3.5 transition-transform ${open ? "rotate-180" : ""}`} />
      </button>

      {open && (
        <div className="absolute left-0 top-full mt-1 z-50 bg-gray-900 border border-gray-700 rounded-xl shadow-xl overflow-hidden min-w-[260px]">
          {providers.map((p) => (
            <div key={p.id}>
              <div className={`px-3 py-1.5 text-xs font-semibold uppercase tracking-wide ${PROVIDER_BADGE[p.id] ?? "bg-gray-800 text-gray-400"}`}>
                {p.label}
              </div>
              {p.models.map((m) => {
                const isActive = value?.provider === p.id && value?.model === m.id;
                return (
                  <button
                    key={m.id}
                    onClick={() => { onChange({ provider: p.id, model: m.id }); setOpen(false); }}
                    className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                      isActive
                        ? "bg-indigo-700 text-white"
                        : "text-gray-300 hover:bg-gray-800 hover:text-white"
                    }`}
                  >
                    {m.label}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      )}

      {open && (
        <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} />
      )}
    </div>
  );
}
