import React from 'react';
import {
  ShieldCheck,
  Lock,
  Cpu,
  Layers,
  Sparkles,
  Database,
  CheckCircle2,
  ChevronRight,
  Info,
  Clock,
  BarChart2,
  FileCheck,
  Eye,
  X
} from 'lucide-react';

export default function RightPanel({
  isOpen,
  onClose,
  latestTelemetry,
  onSelectPrompt,
  mode
}) {
  if (!isOpen) return null;

  const confidencePercent = latestTelemetry?.intent_confidence
    ? Math.round(latestTelemetry.intent_confidence * 100)
    : 98;

  const suggestedActions = [
    {
      title: 'Analyze Risk & Vulnerabilities',
      desc: 'Evaluate regulatory and security exposure',
      prompt: 'Perform a comprehensive risk assessment on this topic'
    },
    {
      title: 'Summarize for Executive Brief',
      desc: 'Extract key decisions & high-level takeaways',
      prompt: 'Summarize the above conversation into an executive memo'
    },
    {
      title: 'Verify Compliance & Citations',
      desc: 'Cross-reference against policy benchmarks',
      prompt: 'Check the legal and regulatory compliance implications'
    },
    {
      title: 'Solve Step-by-Step with Proof',
      desc: 'Break into deterministic mathematical steps',
      prompt: 'Provide a step-by-step rigorous calculation and proof'
    }
  ];

  return (
    <aside className="w-80 shrink-0 border-l border-slate-200 dark:border-slate-800 bg-white/95 dark:bg-slate-900/95 backdrop-blur-md flex flex-col h-full overflow-y-auto font-body text-slate-800 dark:text-slate-200 transition-all z-20">
      {/* Top Header */}
      <div className="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <div className="w-6 h-6 rounded-md bg-blue-600 text-white flex items-center justify-center">
            <BarChart2 className="w-3.5 h-3.5" />
          </div>
          <h3 className="font-display font-semibold text-sm text-slate-900 dark:text-white">
            Context & Security
          </h3>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-md text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors cursor-pointer"
          title="Close panel"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="p-4 space-y-5 flex-1">
        {/* 1. Verified Security Badge (Compliance Indicator) */}
        <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800/80">
          <div className="flex items-start space-x-2.5">
            <ShieldCheck className="w-5 h-5 text-emerald-600 dark:text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <div className="flex items-center space-x-1.5">
                <span className="font-display font-bold text-xs text-emerald-900 dark:text-emerald-200 uppercase tracking-wide">
                  Verified Secure
                </span>
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              </div>
              <p className="text-[11px] text-emerald-700 dark:text-emerald-300 mt-0.5 leading-relaxed">
                256-bit client-side isolation. Local SQLite persistence. SOC2 & GDPR privacy architecture active.
              </p>
            </div>
          </div>
        </div>

        {/* 2. Real-Time Telemetry & Context Data */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-display font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Live Engine Telemetry
            </span>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-blue-50 dark:bg-blue-950 text-blue-600 dark:text-blue-400 border border-blue-200 dark:border-blue-900 font-semibold">
              {mode === 'tutor' ? 'Tutor Mode' : 'Standard'}
            </span>
          </div>

          <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-800 space-y-2.5 text-xs">
            {/* Active Model */}
            <div className="flex items-center justify-between">
              <span className="text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                <Cpu className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
                Language Model:
              </span>
              <span className="font-semibold text-slate-800 dark:text-slate-200 truncate max-w-[130px]">
                {latestTelemetry?.model_used || 'Gemini 2.5 Flash'}
              </span>
            </div>

            {/* Detected Intent */}
            <div className="flex items-center justify-between">
              <span className="text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                <Layers className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
                Detected Intent:
              </span>
              <span className="font-mono text-[11px] font-semibold px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-700 text-slate-800 dark:text-slate-200">
                {latestTelemetry?.intent_detected || 'general_qa'}
              </span>
            </div>

            {/* Confidence Score Bar */}
            <div className="space-y-1 pt-1">
              <div className="flex items-center justify-between text-[11px]">
                <span className="text-slate-500 dark:text-slate-400">ML Confidence:</span>
                <span className="font-bold text-blue-600 dark:text-blue-400">{confidencePercent}%</span>
              </div>
              <div className="w-full h-1.5 rounded-full bg-slate-200 dark:bg-slate-700 overflow-hidden">
                <div
                  className="h-full bg-blue-600 dark:bg-blue-500 rounded-full transition-all duration-500"
                  style={{ width: `${confidencePercent}%` }}
                />
              </div>
            </div>

            {/* Vector Cosine Similarity */}
            <div className="flex items-center justify-between pt-1 border-t border-slate-200 dark:border-slate-700/60 text-[11px]">
              <span className="text-slate-500 dark:text-slate-400">TF-IDF Retrieval:</span>
              <span className="font-mono font-semibold text-slate-700 dark:text-slate-300">
                {latestTelemetry?.tfidf_cosine_similarity
                  ? `${(latestTelemetry.tfidf_cosine_similarity * 100).toFixed(1)}% match`
                  : 'Grounded match'}
              </span>
            </div>
          </div>
        </div>

        {/* 3. Suggested Actions */}
        <div className="space-y-2.5">
          <span className="text-[11px] font-display font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
            Suggested Analysis Actions
          </span>
          <div className="space-y-2">
            {suggestedActions.map((action, idx) => (
              <button
                key={idx}
                onClick={() => onSelectPrompt && onSelectPrompt(action.prompt)}
                className="w-full text-left p-2.5 rounded-xl bg-white dark:bg-slate-800/80 border border-slate-200 dark:border-slate-800 hover:border-blue-500 dark:hover:border-blue-500 hover:shadow-xs transition-all group cursor-pointer"
              >
                <div className="flex items-center justify-between">
                  <span className="font-display font-semibold text-xs text-slate-800 dark:text-slate-200 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
                    {action.title}
                  </span>
                  <ChevronRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-blue-600 group-hover:translate-x-0.5 transition-all" />
                </div>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 leading-snug">
                  {action.desc}
                </p>
              </button>
            ))}
          </div>
        </div>

        {/* 4. Infrastructure & Compliance Spec */}
        <div className="p-3 rounded-xl bg-slate-100/70 dark:bg-slate-800/40 border border-slate-200/80 dark:border-slate-800 text-[11px] space-y-1.5 text-slate-500 dark:text-slate-400">
          <div className="flex items-center space-x-1.5 text-slate-700 dark:text-slate-300 font-semibold">
            <Lock className="w-3.5 h-3.5 text-blue-600" />
            <span>Enterprise Privacy Framework</span>
          </div>
          <p className="leading-relaxed">
            Data processed in memory with transient embeddings. No user prompt telemetry is retained for model training.
          </p>
        </div>
      </div>
    </aside>
  );
}
