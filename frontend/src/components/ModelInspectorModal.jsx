import React, { useState } from 'react';
import {
  X,
  Cpu,
  Zap,
  Layers,
  Search,
  CheckCircle2,
  Clock,
  Sparkles,
  BarChart3,
  BookOpen
} from 'lucide-react';
import { inspectIntent } from '../services/api';

export default function ModelInspectorModal({
  isOpen,
  onClose,
  latestTelemetry
}) {
  const [testQuery, setTestQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [inspectionResult, setInspectionResult] = useState(null);

  if (!isOpen) return null;

  const dataToDisplay = inspectionResult || latestTelemetry;

  const handleTestInspect = async (e) => {
    e.preventDefault();
    if (!testQuery.trim()) return;

    setLoading(true);
    try {
      const res = await inspectIntent(testQuery.trim());
      setInspectionResult(res);
    } catch (err) {
      alert(err.message || 'Inspection failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-2 sm:p-4 bg-black/60 backdrop-blur-xs">
      <div className="relative w-full max-w-2xl bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-2xl overflow-hidden flex flex-col max-h-[92dvh] sm:max-h-[90vh]">
        {/* Header */}
        <div className="flex items-center justify-between px-4 sm:px-5 py-3.5 sm:py-4 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/80">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white shadow-xs">
              <Cpu className="w-4 h-4" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-slate-800 dark:text-slate-100 flex items-center space-x-2">
                <span>AI & Machine Learning Pipeline Inspector</span>
                <span className="px-1.5 py-0.5 rounded text-[10px] font-semibold bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300">
                  Live
                </span>
              </h2>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Transparent view of NLP preprocessing, Intent ML classifier & TF-IDF Cosine Similarity
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-3.5 sm:p-5 space-y-4 sm:space-y-5 text-xs text-slate-700 dark:text-slate-300">
          {/* Interactive Live Query Tester */}
          <div className="p-3 sm:p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700/60">
            <span className="font-semibold text-slate-800 dark:text-slate-200 block mb-2">
              🧪 Test Live Pipeline with Any Query:
            </span>
            <form onSubmit={handleTestInspect} className="flex flex-col sm:flex-row gap-2">
              <input
                type="text"
                placeholder="e.g. explain binary search, write python code, namaste..."
                value={testQuery}
                onChange={(e) => setTestQuery(e.target.value)}
                className="flex-1 px-3 py-1.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-xs focus:outline-none focus:border-indigo-500"
              />
              <button
                type="submit"
                disabled={loading || !testQuery.trim()}
                className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-medium cursor-pointer transition-colors"
              >
                {loading ? 'Analyzing...' : 'Analyze ML'}
              </button>
            </form>
          </div>

          {dataToDisplay ? (
            <>
              {/* Step 1 & 2: NLP Preprocessing */}
              <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 space-y-2">
                <div className="flex items-center space-x-2 text-indigo-600 dark:text-indigo-400 font-semibold">
                  <Zap className="w-4 h-4" />
                  <span>1. NLP Text Preprocessing (Tokenization & Lemmatization)</span>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px]">
                  <div className="p-2 rounded-lg bg-slate-100 dark:bg-slate-800/50">
                    <span className="text-slate-500 block">Input Text:</span>
                    <span className="font-mono text-slate-900 dark:text-slate-100 font-medium">
                      "{testQuery || dataToDisplay.query || 'User Query'}"
                    </span>
                  </div>
                  <div className="p-2 rounded-lg bg-slate-100 dark:bg-slate-800/50">
                    <span className="text-slate-500 block">Normalized Tokens:</span>
                    <span className="font-mono text-emerald-600 dark:text-emerald-400 font-medium">
                      "{dataToDisplay.preprocessed_text || 'Preprocessed tokens'}"
                    </span>
                  </div>
                </div>
              </div>

              {/* Step 3: Machine Learning Intent Classification */}
              <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center space-x-2 text-purple-600 dark:text-purple-400 font-semibold">
                    <BarChart3 className="w-4 h-4" />
                    <span>2. Supervised Intent Classification (Scikit-Learn)</span>
                  </div>
                  <span className="px-2 py-0.5 rounded-full font-mono text-[11px] font-bold bg-purple-50 dark:bg-purple-950/70 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800">
                    Class: {dataToDisplay.predicted_intent || dataToDisplay.intent_detected} (
                    {Math.round(((dataToDisplay.confidence || dataToDisplay.intent_confidence) || 0) * 100)}% Conf)
                  </span>
                </div>

                {/* Top Intent Candidates Bar Visualizer */}
                {(dataToDisplay.top_matches || dataToDisplay.top_intents || []).length > 0 && (
                  <div className="space-y-1.5 pt-1">
                    <span className="text-[11px] text-slate-500">Top Predicted Classes & Calibrated Probabilities:</span>
                    {(dataToDisplay.top_matches || dataToDisplay.top_intents || []).map((match, idx) => (
                      <div key={idx} className="space-y-0.5">
                        <div className="flex justify-between text-[11px] font-mono">
                          <span>{match.tag}</span>
                          <span>{(match.confidence * 100).toFixed(1)}%</span>
                        </div>
                        <div className="w-full h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-purple-500 to-indigo-500 rounded-full"
                            style={{ width: `${Math.min(match.confidence * 100, 100)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Step 4 & 5: TF-IDF & Cosine Similarity Knowledge Retrieval */}
              <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center space-x-2 text-pink-600 dark:text-pink-400 font-semibold">
                    <Layers className="w-4 h-4" />
                    <span>3. TF-IDF Vectorization & Cosine Similarity Retrieval</span>
                  </div>
                  <span className="font-mono text-[11px] text-pink-600 dark:text-pink-400 font-semibold">
                    Sim Score: {dataToDisplay.tfidf_cosine_similarity || (dataToDisplay.retrieved_knowledge?.[0]?.score) || '0.0000'}
                  </span>
                </div>

                <div className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed">
                  Formula: <code className="font-mono text-indigo-600 dark:text-indigo-400">cos(θ) = (q · d) / (||q|| * ||d||)</code>. Computes the cosine angle between query TF-IDF vector and indexed knowledge entries.
                </div>

                {/* Retrieved Context Cards */}
                {(dataToDisplay.retrieved_knowledge || dataToDisplay.retrieved_context || []).length > 0 ? (
                  <div className="space-y-2 pt-1">
                    {(dataToDisplay.retrieved_knowledge || dataToDisplay.retrieved_context || []).map((item, idx) => (
                      <div key={idx} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700/60">
                        <div className="flex items-center justify-between font-semibold text-slate-800 dark:text-slate-200 mb-1">
                          <span>{item.topic || 'Context'}</span>
                          <span className="font-mono text-[10px] px-1.5 py-0.2 rounded bg-pink-100 dark:bg-pink-950 text-pink-700 dark:text-pink-300">
                            Relevance: {item.score}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-600 dark:text-slate-400 line-clamp-3">
                          {item.content}
                        </p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-2 text-center text-slate-400 text-[11px]">
                    No external knowledge base injection required for this intent.
                  </div>
                )}
              </div>

              {/* Telemetry info */}
              {dataToDisplay.execution_time_ms && (
                <div className="flex items-center justify-between text-[11px] text-slate-400 px-1">
                  <span className="flex items-center space-x-1">
                    <Clock className="w-3.5 h-3.5" />
                    <span>Total ML Pipeline Latency: <strong>{dataToDisplay.execution_time_ms} ms</strong></span>
                  </span>
                  <span>Model: <strong>{dataToDisplay.model_used}</strong></span>
                </div>
              )}
            </>
          ) : (
            <div className="text-center py-12 text-slate-400">
              <Sparkles className="w-8 h-8 mx-auto mb-2 text-indigo-400 animate-bounce" />
              <p>Send a message in the chat or type in the test box above to inspect the live ML pipeline!</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-5 py-3 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/80 flex items-center justify-between">
          <span className="text-[11px] text-slate-500">
            IntelliBot AI • Computer Science AI/ML Engine
          </span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-slate-800 dark:bg-slate-700 hover:bg-slate-700 text-white text-xs font-medium cursor-pointer"
          >
            Close Inspector
          </button>
        </div>
      </div>
    </div>
  );
}
