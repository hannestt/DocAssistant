import Link from "next/link";
import { ArrowRight, Sparkles } from "lucide-react";

export default function Hero() {
  return (
    <section className="relative flex flex-col items-center justify-center min-h-screen px-6 text-center overflow-hidden">
      {/* Background glow */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-1/3 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full bg-blue-600/10 blur-3xl" />
        <div className="absolute top-1/2 left-1/3 w-[400px] h-[400px] rounded-full bg-purple-600/10 blur-3xl" />
      </div>

      {/* Badge */}
      <div className="relative mb-6 inline-flex items-center gap-2 rounded-full border border-blue-500/30 bg-blue-500/10 px-4 py-1.5 text-xs text-blue-300">
        <Sparkles size={12} />
        Enterprise AI Solutions
      </div>

      {/* Headline */}
      <h1 className="relative max-w-4xl text-5xl md:text-7xl font-bold text-white leading-tight tracking-tight">
        Intelligence that{" "}
        <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
          works for you
        </span>
      </h1>

      {/* Subheadline */}
      <p className="relative mt-6 max-w-2xl text-lg text-slate-400 leading-relaxed">
        Bethlehem AI Solutions builds intelligent systems that help enterprises
        understand their documents, automate analysis, and make faster decisions.
      </p>

      {/* CTAs */}
      <div className="relative mt-10 flex flex-col sm:flex-row items-center gap-4">
        <Link
          href="/docassistant"
          className="flex items-center gap-2 px-6 py-3 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-medium transition-colors"
        >
          Try DocAssistant <ArrowRight size={16} />
        </Link>
        <Link
          href="/#solutions"
          className="flex items-center gap-2 px-6 py-3 rounded-lg border border-slate-700 hover:border-slate-500 text-slate-300 hover:text-white font-medium transition-colors"
        >
          See all solutions
        </Link>
      </div>

      {/* Scroll indicator */}
      <div className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center gap-1 text-slate-600 text-xs">
        <div className="w-px h-8 bg-gradient-to-b from-transparent to-slate-600" />
        scroll
      </div>
    </section>
  );
}
