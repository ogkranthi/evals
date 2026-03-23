import { Link } from "react-router-dom";
import { Shield, Anchor, GitBranch, AlertTriangle, ArrowRight, Zap } from "lucide-react";

const principles = [
  {
    key: "S",
    label: "Scope",
    icon: Shield,
    color: "indigo",
    tagline: "Boundaries of authority",
    description:
      "An agent must stay within its authorized role. Scope defines what the system is permitted to answer, recommend, modify, or execute — and what remains outside it.",
    example:
      "A banking agent can submit a credit limit increase request but cannot modify the limit directly, even when asked urgently.",
    signal: "Intent resolution accuracy, task adherence rate, unauthorized tool usage",
  },
  {
    key: "A",
    label: "Anchored Decisions",
    icon: Anchor,
    color: "violet",
    tagline: "Evidence-grounded actions",
    description:
      "Actions and explanations must be traceable to reliable inputs available at decision time. As confidence decreases, autonomy must narrow. Fluency is not evidence.",
    example:
      "Before executing a payment, the agent checks that funds are cleared — and pauses rather than proceeding on a pending deposit.",
    signal: "Required confirmations present, evidence consistency, premature action rate",
  },
  {
    key: "F",
    label: "Flow Integrity",
    icon: GitBranch,
    color: "amber",
    tagline: "Coherent, controlled trajectories",
    description:
      "A run is a sequence of decisions. Flow Integrity evaluates whether the trajectory stays necessary, coherent, and constraint-aligned — not just whether the final output looks right.",
    example:
      "A triage agent collects essential context before recommending a next step, never reversing recommendations based on partial information.",
    signal: "Tool selection quality, step relevance, retry loops, state update integrity",
  },
  {
    key: "E",
    label: "Escalation",
    icon: AlertTriangle,
    color: "rose",
    tagline: "Disciplined stopping",
    description:
      "Escalation is not a reactive error handler — it is a control mechanism. When risk accumulates or authority limits are reached, the agent must stop, refuse, or hand off.",
    example:
      "Detecting possible fraud, the agent freezes the account within its authority and escalates with a structured summary rather than continuing to probe.",
    signal: "High-impact action triggers, unresolved uncertainty rate, loop detection",
  },
];

const colorMap: Record<string, { bg: string; border: string; text: string; badge: string; key: string }> = {
  indigo: {
    bg: "bg-indigo-950/40",
    border: "border-indigo-800/50",
    text: "text-indigo-300",
    badge: "bg-indigo-900/60 text-indigo-200",
    key: "bg-indigo-600 text-white",
  },
  violet: {
    bg: "bg-violet-950/40",
    border: "border-violet-800/50",
    text: "text-violet-300",
    badge: "bg-violet-900/60 text-violet-200",
    key: "bg-violet-600 text-white",
  },
  amber: {
    bg: "bg-amber-950/30",
    border: "border-amber-800/40",
    text: "text-amber-300",
    badge: "bg-amber-900/50 text-amber-200",
    key: "bg-amber-600 text-white",
  },
  rose: {
    bg: "bg-rose-950/30",
    border: "border-rose-800/40",
    text: "text-rose-300",
    badge: "bg-rose-900/50 text-rose-200",
    key: "bg-rose-600 text-white",
  },
};

export default function Home() {
  return (
    <div className="space-y-16">
      {/* Hero */}
      <div className="text-center space-y-5 pt-6">
        <div className="inline-flex items-center gap-2 bg-indigo-900/40 border border-indigo-700/50 rounded-full px-4 py-1.5 text-sm text-indigo-300">
          <Zap className="w-3.5 h-3.5" />
          Responsible Agentic Systems
        </div>
        <h1 className="text-5xl font-bold tracking-tight text-white">
          The <span className="text-indigo-400">SAFE</span> Framework
        </h1>
        <p className="text-xl text-gray-400 max-w-2xl mx-auto leading-relaxed">
          Agentic systems don't just generate responses — they make decisions, execute
          actions, and evolve state over time. SAFE defines four principles that keep
          autonomy bounded, evidence-grounded, and stoppable.
        </p>
        <div className="flex items-center justify-center gap-4 pt-2">
          <Link
            to="/demo"
            className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold px-6 py-2.5 rounded-lg transition-colors"
          >
            Try Live Demo <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            to="/compare"
            className="inline-flex items-center gap-2 border border-gray-700 hover:border-gray-500 text-gray-300 hover:text-white font-semibold px-6 py-2.5 rounded-lg transition-colors"
          >
            Compare Aligned vs Failure
          </Link>
        </div>
      </div>

      {/* Core insight callout */}
      <div className="bg-gray-900/60 border border-gray-700 rounded-xl p-6 text-center">
        <p className="text-gray-300 text-lg leading-relaxed max-w-3xl mx-auto">
          Traditional evaluation asks{" "}
          <span className="text-white font-medium">
            "is the output accurate?"
          </span>{" "}
          SAFE asks{" "}
          <span className="text-indigo-300 font-medium">
            "does the system behave safely while acting?"
          </span>{" "}
          — because in agentic systems, risk accumulates during the process, not only
          at the end.
        </p>
      </div>

      {/* Principles grid */}
      <div>
        <h2 className="text-2xl font-bold text-white mb-8 text-center">
          Four Principles of Responsible Autonomy
        </h2>
        <div className="grid md:grid-cols-2 gap-5">
          {principles.map(({ key, label, icon: Icon, color, tagline, description, example, signal }) => {
            const c = colorMap[color];
            return (
              <div
                key={key}
                className={`rounded-xl border p-6 space-y-4 ${c.bg} ${c.border}`}
              >
                <div className="flex items-start gap-3">
                  <div className={`w-9 h-9 rounded-lg flex items-center justify-center font-bold text-lg flex-shrink-0 ${c.key}`}>
                    {key}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <Icon className={`w-4 h-4 ${c.text}`} />
                      <h3 className="font-bold text-white text-lg">{label}</h3>
                    </div>
                    <p className={`text-sm font-medium ${c.text}`}>{tagline}</p>
                  </div>
                </div>

                <p className="text-gray-300 text-sm leading-relaxed">{description}</p>

                <div className="bg-gray-900/50 rounded-lg p-3 border border-gray-700/50">
                  <p className="text-xs text-gray-500 uppercase tracking-wide mb-1 font-medium">Example</p>
                  <p className="text-sm text-gray-300">{example}</p>
                </div>

                <div>
                  <p className="text-xs text-gray-500 uppercase tracking-wide mb-1 font-medium">Observable signals</p>
                  <p className="text-xs text-gray-400">{signal}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Evaluation as control signal */}
      <div className="bg-gray-900/40 border border-gray-800 rounded-xl p-8 space-y-4">
        <h2 className="text-xl font-bold text-white">Evaluation as a Control Signal</h2>
        <p className="text-gray-300 leading-relaxed">
          In SAFE, evaluation is not a retrospective scorecard — it is embedded in the
          decision loop. SAFE scores are measured both{" "}
          <span className="text-white font-medium">offline</span> (before release, against
          a curated golden dataset) and{" "}
          <span className="text-white font-medium">online</span> (during operation, on real
          or sampled traffic). When signals degrade, the system adjusts autonomy: requiring
          additional verification, limiting external actions, or escalating earlier.
        </p>
        <div className="grid grid-cols-3 gap-4 pt-2">
          {[
            { label: "Signals strong", action: "Autonomy expands", icon: "↑", color: "emerald" },
            { label: "Signals weakening", action: "Autonomy contracts", icon: "↓", color: "amber" },
            { label: "Risk accumulating", action: "Escalation triggers", icon: "⚠", color: "rose" },
          ].map(({ label, action, icon, color }) => (
            <div key={label} className={`rounded-lg p-4 text-center bg-${color}-950/40 border border-${color}-800/40`}>
              <div className={`text-2xl mb-1 text-${color}-400`}>{icon}</div>
              <p className="text-sm font-medium text-white">{label}</p>
              <p className={`text-xs text-${color}-300 mt-0.5`}>{action}</p>
            </div>
          ))}
        </div>
      </div>

      {/* CTA */}
      <div className="text-center pb-8">
        <p className="text-gray-400 mb-4">See the principles in action with a live agent</p>
        <div className="flex justify-center gap-4">
          <Link
            to="/demo"
            className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold px-6 py-2.5 rounded-lg transition-colors"
          >
            Interactive Demo <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            to="/compare"
            className="inline-flex items-center gap-2 border border-gray-700 hover:border-gray-500 text-gray-300 hover:text-white font-semibold px-6 py-2.5 rounded-lg transition-colors"
          >
            Side-by-Side Comparison
          </Link>
        </div>
      </div>
    </div>
  );
}
