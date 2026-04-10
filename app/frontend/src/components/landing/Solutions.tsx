import Link from "next/link";
import { FileSearch, BarChart3, BrainCircuit, ArrowRight } from "lucide-react";

const solutions = [
  {
    icon: FileSearch,
    name: "DocAssistant",
    tagline: "Converse with your documents",
    description:
      "Upload PDFs, Word docs, spreadsheets, or CSVs and ask questions in plain English. Powered by semantic search and a multi-agent reasoning pipeline.",
    href: "/docassistant",
    available: true,
    accent: "from-blue-500 to-cyan-400",
    border: "border-blue-500/20 hover:border-blue-500/50",
  },
  {
    icon: BarChart3,
    name: "DataPulse",
    tagline: "Automated analytics reporting",
    description:
      "Connect your data sources and receive AI-generated insights, anomaly alerts, and narrative reports — on your schedule.",
    href: "#",
    available: false,
    accent: "from-purple-500 to-pink-400",
    border: "border-purple-500/20 hover:border-purple-500/30",
  },
  {
    icon: BrainCircuit,
    name: "FlowAgent",
    tagline: "Custom AI workflow automation",
    description:
      "Design multi-step AI workflows without code. Chain models, tools, and APIs to automate complex business processes.",
    href: "#",
    available: false,
    accent: "from-emerald-500 to-teal-400",
    border: "border-emerald-500/20 hover:border-emerald-500/30",
  },
];

export default function Solutions() {
  return (
    <section id="solutions" className="py-24 px-6">
      <div className="mx-auto max-w-7xl">
        {/* Header */}
        <div className="text-center mb-16">
          <p className="text-sm text-blue-400 font-medium mb-3 uppercase tracking-widest">
            Our Solutions
          </p>
          <h2 className="text-4xl md:text-5xl font-bold text-white">
            Built for real workflows
          </h2>
          <p className="mt-4 text-slate-400 max-w-xl mx-auto">
            Each product is designed around a specific enterprise challenge —
            starting with how your teams work with information.
          </p>
        </div>

        {/* Cards */}
        <div className="grid md:grid-cols-3 gap-6">
          {solutions.map((s) => {
            const Icon = s.icon;
            return (
              <div
                key={s.name}
                className={`relative rounded-2xl border bg-slate-900/50 p-8 flex flex-col gap-4 transition-colors ${s.border}`}
              >
                {/* Icon */}
                <div
                  className={`w-12 h-12 rounded-xl bg-gradient-to-br ${s.accent} p-0.5`}
                >
                  <div className="w-full h-full rounded-[10px] bg-slate-900 flex items-center justify-center">
                    <Icon size={20} className="text-white" />
                  </div>
                </div>

                {/* Text */}
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="text-white font-semibold text-lg">{s.name}</h3>
                    {!s.available && (
                      <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700">
                        Coming soon
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-slate-400 font-medium mb-2">
                    {s.tagline}
                  </p>
                  <p className="text-sm text-slate-500 leading-relaxed">
                    {s.description}
                  </p>
                </div>

                {/* CTA */}
                {s.available ? (
                  <Link
                    href={s.href}
                    className="mt-auto flex items-center gap-1 text-sm text-blue-400 hover:text-blue-300 font-medium transition-colors"
                  >
                    Try it now <ArrowRight size={14} />
                  </Link>
                ) : (
                  <span className="mt-auto text-sm text-slate-600">
                    In development
                  </span>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
