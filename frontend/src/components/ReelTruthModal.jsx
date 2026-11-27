import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
  X, Upload, Link, Play, AlertCircle, CheckCircle, XCircle,
  Clock, FileVideo, ExternalLink, ChevronDown, ChevronUp,
  Shield, Search, Zap, Download, RotateCcw, Eye, Info
} from 'lucide-react';
import {
  startReelTruthAnalysis,
  uploadReelTruthVideo,
  getReelTruthStatus,
} from '../services/api';

// ============================================================
// Helpers
// ============================================================

const PLATFORMS = {
  instagram: { label: 'Instagram', color: 'from-pink-500 to-purple-600', icon: '📸' },
  youtube: { label: 'YouTube', color: 'from-red-500 to-red-600', icon: '▶️' },
  facebook: { label: 'Facebook', color: 'from-blue-500 to-blue-700', icon: '📘' },
  twitter: { label: 'X / Twitter', color: 'from-neutral-700 to-neutral-900', icon: '𝕏' },
  uploaded: { label: 'Uploaded', color: 'from-emerald-500 to-teal-600', icon: '📁' },
  unknown: { label: 'Unknown', color: 'from-neutral-500 to-neutral-600', icon: '🌐' },
};

const BADGE_COLORS = {
  green: 'bg-green-500/20 text-green-400 border-green-500/40',
  red: 'bg-red-500/20 text-red-400 border-red-500/40',
  yellow: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/40',
  orange: 'bg-orange-500/20 text-orange-400 border-orange-500/40',
  blue: 'bg-blue-500/20 text-blue-400 border-blue-500/40',
  slate: 'bg-neutral-500/20 text-neutral-400 border-neutral-500/40',
};

function VerdictBadge({ verdict, badge }) {
  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full border text-xs font-semibold ${BADGE_COLORS[badge] || BADGE_COLORS.slate}`}>
      {verdict}
    </span>
  );
}

function TrustGauge({ score, label, note }) {
  const pct = score !== null && score !== undefined ? score : null;
  const color = pct === null ? '#6b7280' : pct >= 70 ? '#22c55e' : pct >= 40 ? '#f59e0b' : '#ef4444';

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width="80" height="80" viewBox="0 0 80 80">
        <circle cx="40" cy="40" r="32" fill="none" stroke="#374151" strokeWidth="8" />
        {pct !== null && (
          <circle
            cx="40" cy="40" r="32" fill="none"
            stroke={color} strokeWidth="8"
            strokeDasharray={`${(pct / 100) * 201} 201`}
            strokeLinecap="round"
            transform="rotate(-90 40 40)"
          />
        )}
        <text x="40" y="45" textAnchor="middle" fontSize="14" fontWeight="bold" fill={color}>
          {pct !== null ? pct : '—'}
        </text>
      </svg>
      <div className="text-xs font-semibold text-neutral-300 text-center">{label}</div>
      {note && <div className="text-[10px] text-neutral-500 text-center max-w-[90px]">{note}</div>}
    </div>
  );
}

function Collapsible({ title, icon, children, defaultOpen = false }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="border border-neutral-700/60 rounded-xl overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-4 py-3 bg-neutral-800/60 hover:bg-neutral-700/60 transition-colors text-left"
      >
        <span className="flex items-center gap-2 text-sm font-semibold text-neutral-200">
          {icon}{title}
        </span>
        {open ? <ChevronUp className="w-4 h-4 text-neutral-400" /> : <ChevronDown className="w-4 h-4 text-neutral-400" />}
      </button>
      {open && <div className="px-4 py-3 bg-neutral-900/40">{children}</div>}
    </div>
  );
}

// ============================================================
// Evidence Timeline
// ============================================================

function EvidenceTimeline({ timeline }) {
  if (!timeline || timeline.length === 0) {
    return (
      <div className="text-xs text-neutral-500 py-4 text-center">
        No timeline events available. Upload the video file for a detailed evidence timeline.
      </div>
    );
  }

  return (
    <div className="relative">
      <div className="overflow-x-auto">
        <div className="flex gap-3 pb-2" style={{ minWidth: `${timeline.length * 120}px` }}>
          {timeline.map((event, i) => (
            <div key={i} className="flex flex-col items-center gap-1 w-28 shrink-0">
              {/* Thumbnail */}
              <div className="relative w-24 h-14 rounded-lg overflow-hidden bg-neutral-800 border border-neutral-700">
                {event.frame_b64 ? (
                  <img
                    src={`data:image/jpeg;base64,${event.frame_b64}`}
                    alt={`Frame at ${event.timestamp_display}`}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <FileVideo className="w-5 h-5 text-neutral-600" />
                  </div>
                )}
                {event.is_scene_change && (
                  <div className="absolute top-0.5 right-0.5 bg-orange-500 rounded-full w-2 h-2" title="Scene change" />
                )}
              </div>
              {/* Timestamp */}
              <span className="text-[10px] font-mono text-neutral-400">{event.timestamp_display || `${event.timestamp}s`}</span>
              {/* Face indicator */}
              {event.faces > 0 && (
                <span className="text-[10px] text-blue-400">{event.faces} face{event.faces > 1 ? 's' : ''}</span>
              )}
              {/* OCR snippet */}
              {event.ocr_text && (
                <span className="text-[10px] text-neutral-500 text-center truncate w-full px-1" title={event.ocr_text}>
                  "{event.ocr_text.slice(0, 20)}"
                </span>
              )}
            </div>
          ))}
        </div>
      </div>
      {/* Timeline bar */}
      <div className="flex gap-3 mt-1" style={{ minWidth: `${timeline.length * 120}px` }}>
        {timeline.map((event, i) => (
          <div key={i} className="w-28 shrink-0 flex justify-center">
            <div className={`h-1 w-16 rounded-full ${event.is_scene_change ? 'bg-orange-500' : 'bg-emerald-500/50'}`} />
          </div>
        ))}
      </div>
    </div>
  );
}

// ============================================================
// Full Report View
// ============================================================

function ReportView({ report, onAnalyzeAnother }) {
  const pi = report.platform_info || {};
  const claims = report.claims || {};
  const verification = report.news_verification || {};
  const auth = report.media_authenticity || {};
  const trust = report.trust_map || {};
  const timeline = report.evidence_timeline || [];
  const thumbnails = report.thumbnails || [];
  const forensics = report.visual_forensics_summary || {};
  const content = report.content_extraction || {};
  const videoInfo = report.video_info || {};

  const platform = PLATFORMS[pi.platform] || PLATFORMS.unknown;

  return (
    <div className="flex flex-col gap-4">
      {/* Header */}
      <div className={`flex items-center gap-3 p-3 rounded-xl bg-gradient-to-r ${platform.color} bg-opacity-20`}>
        <span className="text-2xl">{platform.icon}</span>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className="text-sm font-bold text-white">{platform.label} Investigation</span>
            {pi.author && <span className="text-xs text-white/70">· {pi.author}</span>}
          </div>
          <div className="text-xs text-white/60 truncate">{pi.original_url || pi.source_name || 'Uploaded video'}</div>
        </div>
        <div className="text-xs text-white/50">{report.analysis_duration_seconds}s</div>
      </div>

      {/* Upload notice if required */}
      {pi.requires_upload && (
        <div className="flex items-start gap-2 p-3 bg-amber-500/10 border border-amber-500/30 rounded-xl text-xs text-amber-300">
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold">Video Not Downloaded: </span>
            {pi.download_note || 'Platform blocked video access. Analysis based on public metadata and thumbnail only.'}
            {' '}Upload the video file for full multi-frame forensics.
          </div>
        </div>
      )}

      {/* Summary Verdicts Row */}
      <div className="grid grid-cols-2 gap-3">
        <div className="p-3 bg-neutral-800/60 rounded-xl border border-neutral-700/60">
          <div className="text-[10px] font-semibold text-neutral-500 uppercase mb-1 flex items-center gap-1">
            <Search className="w-3 h-3" /> News Verification
          </div>
          <VerdictBadge verdict={verification.verdict || 'Unverified'} badge={verification.verdict_badge || 'slate'} />
        </div>
        <div className="p-3 bg-neutral-800/60 rounded-xl border border-neutral-700/60">
          <div className="text-[10px] font-semibold text-neutral-500 uppercase mb-1 flex items-center gap-1">
            <Shield className="w-3 h-3" /> Media Authenticity
          </div>
          <VerdictBadge verdict={auth.result || 'Inconclusive'} badge={auth.result_badge || 'slate'} />
        </div>
      </div>

      {/* Nova Trust Map */}
      <div className="p-4 bg-neutral-800/40 rounded-xl border border-neutral-700/60">
        <div className="text-xs font-bold text-neutral-300 mb-3 flex items-center gap-1.5">
          <Zap className="w-3.5 h-3.5 text-emerald-400" /> Nova Trust Map
        </div>
        <div className="flex justify-around">
          <TrustGauge
            score={trust.media_integrity?.score}
            label="Media Integrity"
            note={trust.media_integrity?.label}
          />
          <TrustGauge
            score={trust.claim_integrity?.score}
            label="Claim Integrity"
            note={trust.claim_integrity?.label}
          />
          <TrustGauge
            score={trust.source_integrity?.score}
            label="Source Integrity"
            note="Manual"
          />
        </div>
      </div>

      {/* Primary Claim */}
      <Collapsible title="Primary Claim Identified" icon="💬" defaultOpen>
        <div className="space-y-2">
          <div className="p-3 bg-neutral-900 rounded-lg border border-neutral-700/40 text-sm text-neutral-200 italic">
            "{claims.primary_claim || 'No specific factual claim identified.'}"
          </div>
          <div className="text-xs text-neutral-500">
            <span className="font-semibold text-neutral-400">Topic: </span>{claims.main_topic || 'Unknown'}
            {claims.extraction_method && <span className="ml-2">· {claims.extraction_method}</span>}
          </div>
          {claims.entities && typeof claims.entities === 'object' && Object.values(claims.entities).some(v => Array.isArray(v) && v.length > 0) && (
            <div className="text-xs text-neutral-500 flex flex-wrap gap-1 mt-1">
              {Object.entries(claims.entities).map(([type, items]) =>
                Array.isArray(items) && items.length > 0 ? items.map((item, idx) => (
                  <span key={`${type}-${idx}-${item}`} className="px-1.5 py-0.5 bg-neutral-800 rounded text-neutral-400">
                    {String(item)}
                  </span>
                )) : null
              )}
            </div>
          )}
        </div>
      </Collapsible>

      {/* News Verification */}
      <Collapsible title="News Verification Analysis" icon="🔍" defaultOpen>
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <VerdictBadge verdict={verification.verdict || 'Unverified'} badge={verification.verdict_badge || 'slate'} />
          </div>
          <p className="text-sm text-neutral-300">{verification.explanation || 'No explanation available.'}</p>

          {verification.supporting_evidence?.length > 0 && (
            <div>
              <div className="text-xs font-semibold text-green-400 mb-1">✅ Supporting Evidence:</div>
              {verification.supporting_evidence.map((e, i) => (
                <div key={i} className="text-xs text-neutral-400 pl-2 border-l-2 border-green-500/40 mb-1">{e}</div>
              ))}
            </div>
          )}
          {verification.contradicting_evidence?.length > 0 && (
            <div>
              <div className="text-xs font-semibold text-red-400 mb-1">❌ Contradicting Evidence:</div>
              {verification.contradicting_evidence.map((e, i) => (
                <div key={i} className="text-xs text-neutral-400 pl-2 border-l-2 border-red-500/40 mb-1">{e}</div>
              ))}
            </div>
          )}
          {verification.source_links?.length > 0 && (
            <div>
              <div className="text-xs font-semibold text-neutral-400 mb-1.5">🔗 Sources:</div>
              <div className="space-y-1.5">
                {verification.source_links.map((s, i) => (
                  <a
                    key={i}
                    href={s.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-start gap-2 text-xs text-blue-400 hover:text-blue-300 group"
                  >
                    <ExternalLink className="w-3 h-3 shrink-0 mt-0.5 group-hover:translate-x-0.5 transition-transform" />
                    <div>
                      <div className="font-medium">{s.title}</div>
                      {s.snippet && <div className="text-neutral-500 text-[10px] mt-0.5">{s.snippet.slice(0, 120)}</div>}
                    </div>
                  </a>
                ))}
              </div>
            </div>
          )}
        </div>
      </Collapsible>

      {/* Media Authenticity */}
      <Collapsible title="AI Media Authenticity Assessment" icon="🤖" defaultOpen>
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <VerdictBadge verdict={auth.result || 'Inconclusive'} badge={auth.result_badge || 'slate'} />
            {auth.frames_analyzed > 0 && (
              <span className="text-xs text-neutral-500">{auth.frames_analyzed} frames analyzed</span>
            )}
          </div>
          <p className="text-sm text-neutral-300">{auth.summary || ''}</p>

          {auth.signals_detected?.length > 0 && (
            <div>
              <div className="text-xs font-semibold text-yellow-400 mb-1">⚠️ Signals Detected:</div>
              {auth.signals_detected.map((s, i) => (
                <div key={i} className="text-xs text-neutral-400 pl-2 border-l-2 border-yellow-500/40 mb-1">{s}</div>
              ))}
            </div>
          )}

          {auth.consistency_score !== null && auth.consistency_score !== undefined && (
            <div className="text-xs text-neutral-500">
              Temporal consistency score: <span className="text-neutral-300 font-mono">{auth.consistency_score}/100</span>
              {auth.edits_detected > 0 && ` · ${auth.edits_detected} potential edit point(s)`}
            </div>
          )}

          {/* Limitations */}
          {auth.limitations?.length > 0 && (
            <div className="p-2 bg-neutral-800/40 rounded-lg border border-neutral-700/40 mt-1">
              <div className="text-[10px] font-semibold text-neutral-500 mb-1 flex items-center gap-1">
                <Info className="w-3 h-3" /> Analysis Limitations
              </div>
              {auth.limitations.slice(0, 3).map((l, i) => (
                <div key={i} className="text-[10px] text-neutral-500 mb-0.5">• {l}</div>
              ))}
            </div>
          )}
        </div>
      </Collapsible>

      {/* Evidence Timeline */}
      {timeline.length > 0 && (
        <Collapsible title={`Evidence Timeline (${timeline.length} events)`} icon="📊">
          <EvidenceTimeline timeline={timeline} />
        </Collapsible>
      )}

      {/* Extracted Content */}
      {(content.transcript || content.ocr_text) && (
        <Collapsible title="Extracted Content" icon="📝">
          <div className="space-y-2">
            {content.transcript && (
              <div>
                <div className="text-xs font-semibold text-neutral-400 mb-1">🎙️ Transcript ({content.transcript_method})</div>
                <div className="text-xs text-neutral-500 p-2 bg-neutral-900 rounded-lg max-h-24 overflow-y-auto">
                  {content.transcript}
                </div>
              </div>
            )}
            {content.ocr_text && (
              <div>
                <div className="text-xs font-semibold text-neutral-400 mb-1">📋 On-Screen Text (OCR)</div>
                <div className="text-xs text-neutral-500 p-2 bg-neutral-900 rounded-lg max-h-16 overflow-y-auto">
                  {content.ocr_text}
                </div>
              </div>
            )}
          </div>
        </Collapsible>
      )}

      {/* Thumbnail gallery */}
      {thumbnails.length > 0 && (
        <div>
          <div className="text-xs font-semibold text-neutral-400 mb-2 flex items-center gap-1">
            <Eye className="w-3 h-3" /> Frame Gallery ({thumbnails.length} frames)
          </div>
          <div className="flex gap-2 overflow-x-auto pb-1">
            {thumbnails.map((thumb, i) => (
              <div key={i} className="shrink-0 w-20 h-12 rounded-lg overflow-hidden bg-neutral-800 border border-neutral-700">
                <img
                  src={`data:image/jpeg;base64,${thumb.b64}`}
                  alt={`Frame ${i + 1}`}
                  className="w-full h-full object-cover"
                />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Safety Notice */}
      <div className="p-3 bg-neutral-800/40 rounded-xl border border-neutral-700/40">
        <p className="text-[10px] text-neutral-500 leading-relaxed">
          ⚠️ <strong>Safety Notice:</strong> NOVA AI ReelTruth provides evidence-based analysis using heuristic signals and live web search.
          No trained deepfake neural network was applied. Results are not legal proof.
          Always exercise critical judgment and verify claims via official government portals and reputable news organizations before sharing.
        </p>
      </div>

      {/* Action buttons */}
      <div className="flex items-center justify-between gap-2">
        <button
          onClick={onAnalyzeAnother}
          className="flex items-center gap-1.5 px-3 py-2 bg-neutral-700 hover:bg-neutral-600 text-neutral-200 text-xs rounded-lg transition-colors"
        >
          <RotateCcw className="w-3.5 h-3.5" /> Analyze Another
        </button>
        <button
          onClick={() => {
            const md = report.markdown || '';
            const blob = new Blob([md], { type: 'text/markdown' });
            const a = document.createElement('a');
            a.href = URL.createObjectURL(blob);
            a.download = `reeltruth-report-${Date.now()}.md`;
            a.click();
          }}
          className="flex items-center gap-1.5 px-3 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs rounded-lg transition-colors"
        >
          <Download className="w-3.5 h-3.5" /> Download Report
        </button>
      </div>
    </div>
  );
}

// ============================================================
// Progress Stages
// ============================================================

const STAGES = [
  { label: 'Detecting Platform', pct: 10 },
  { label: 'Fetching Metadata', pct: 20 },
  { label: 'Extracting Frames', pct: 35 },
  { label: 'Running Visual Forensics', pct: 55 },
  { label: 'Extracting Claims', pct: 75 },
  { label: 'Verifying with Web Search', pct: 90 },
  { label: 'Generating Report', pct: 98 },
];

function ProgressView({ stage, progress, elapsedSeconds = 0 }) {
  return (
    <div className="flex flex-col items-center justify-center gap-6 py-8">
      {/* Spinner */}
      <div className="relative w-16 h-16">
        <div className="absolute inset-0 rounded-full border-4 border-neutral-700" />
        <div
          className="absolute inset-0 rounded-full border-4 border-transparent border-t-emerald-500 animate-spin"
          style={{ animationDuration: '1s' }}
        />
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-xs font-bold text-emerald-400">{progress}%</span>
        </div>
      </div>
      <div className="text-center">
        <div className="text-sm font-semibold text-neutral-200 mb-1">
          Investigating… <span className="text-xs font-mono text-neutral-500">({elapsedSeconds}s)</span>
        </div>
        <div className="text-xs text-neutral-500">{stage || 'Processing'}</div>
      </div>
      {/* Stage steps */}
      <div className="w-full space-y-1.5">
        {STAGES.map((s) => {
          const done = progress >= s.pct;
          const active = progress < s.pct && progress >= (s.pct - 20);
          return (
            <div key={s.label} className={`flex items-center gap-2 text-xs transition-colors ${done ? 'text-emerald-400' : active ? 'text-neutral-200' : 'text-neutral-600'}`}>
              {done ? (
                <CheckCircle className="w-3.5 h-3.5 shrink-0" />
              ) : active ? (
                <div className="w-3.5 h-3.5 shrink-0 rounded-full border-2 border-neutral-400 border-t-transparent animate-spin" />
              ) : (
                <div className="w-3.5 h-3.5 shrink-0 rounded-full border border-neutral-700" />
              )}
              {s.label}
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ============================================================
// Main ReelTruth Modal
// ============================================================

export default function ReelTruthModal({ isOpen, onClose, isDark }) {
  const [tab, setTab] = useState('url'); // 'url' | 'upload'
  const [url, setUrl] = useState('');
  const [file, setFile] = useState(null);
  const [phase, setPhase] = useState('input'); // 'input' | 'progress' | 'report' | 'error'
  const [jobId, setJobId] = useState(null);
  const [progress, setProgress] = useState(0);
  const [stage, setStage] = useState('');
  const [report, setReport] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const fileRef = useRef(null);
  const pollRef = useRef(null);
  const timerRef = useRef(null);

  const reset = () => {
    setUrl('');
    setFile(null);
    setPhase('input');
    setJobId(null);
    setProgress(0);
    setStage('');
    setReport(null);
    setErrorMsg('');
    setElapsedSeconds(0);
    if (pollRef.current) clearInterval(pollRef.current);
    if (timerRef.current) clearInterval(timerRef.current);
  };

  useEffect(() => {
    if (!isOpen) {
      if (pollRef.current) clearInterval(pollRef.current);
      if (timerRef.current) clearInterval(timerRef.current);
    }
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [isOpen]);

  const startPolling = useCallback((jId) => {
    if (pollRef.current) clearInterval(pollRef.current);
    if (timerRef.current) clearInterval(timerRef.current);

    setElapsedSeconds(0);
    timerRef.current = setInterval(() => {
      setElapsedSeconds((s) => s + 1);
    }, 1000);

    const pollOnce = async () => {
      try {
        const status = await getReelTruthStatus(jId);
        setProgress(status.progress || 0);
        setStage(status.stage || '');

        if (status.status === 'complete') {
          clearInterval(pollRef.current);
          clearInterval(timerRef.current);
          setReport(status.report);
          setPhase('report');
        } else if (status.status === 'failed') {
          clearInterval(pollRef.current);
          clearInterval(timerRef.current);
          setErrorMsg(status.error || 'Investigation failed. Please try again.');
          setPhase('error');
        }
      } catch (e) {
        console.error('Polling error:', e);
      }
    };

    pollOnce();
    pollRef.current = setInterval(pollOnce, 1000);
  }, []);

  const handleAnalyzeUrl = async () => {
    if (!url.trim()) return;
    setPhase('progress');
    setProgress(5);
    setStage('Starting investigation…');
    try {
      const res = await startReelTruthAnalysis(url.trim());
      setJobId(res.job_id);
      startPolling(res.job_id);
    } catch (e) {
      setErrorMsg(e.message);
      setPhase('error');
    }
  };

  const handleAnalyzeVideo = async () => {
    if (!file) return;
    setPhase('progress');
    setProgress(5);
    setStage('Uploading video…');
    try {
      const res = await uploadReelTruthVideo(file, 'uploaded', '');
      setJobId(res.job_id);
      startPolling(res.job_id);
    } catch (e) {
      setErrorMsg(e.message);
      setPhase('error');
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-2 sm:p-4">
      {/* Backdrop */}
      <div className="absolute inset-0 bg-black/70 backdrop-blur-sm" onClick={onClose} />

      {/* Modal */}
      <div className="relative z-10 w-full max-w-lg bg-white dark:bg-[#1a1a1a] text-neutral-900 dark:text-neutral-100 rounded-2xl shadow-2xl border border-neutral-200 dark:border-neutral-700/60 flex flex-col max-h-[92dvh] sm:max-h-[90vh]">
        {/* Header */}
        <div className="flex items-center justify-between p-3.5 sm:p-4 border-b border-neutral-200 dark:border-neutral-800">
          <div className="flex items-center gap-2.5 sm:gap-3 min-w-0">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg shrink-0">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <div className="min-w-0">
              <div className="text-sm font-bold text-neutral-900 dark:text-white flex items-center gap-2">
                <span className="truncate">ReelTruth Intelligence</span>
                <span className="text-[10px] px-1.5 py-0.5 bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 rounded font-mono shrink-0">3.0</span>
              </div>
              <div className="text-[10px] text-neutral-500 truncate">AI Video Authenticity & News Verification</div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-neutral-500 hover:text-neutral-900 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 rounded-lg transition-colors shrink-0"
            aria-label="Close ReelTruth modal"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-3.5 sm:p-4">
          {phase === 'input' && (
            <div className="space-y-4">
              {/* Platform Icons */}
              <div className="flex flex-wrap items-center justify-center gap-1.5 sm:gap-2 text-[11px] sm:text-xs text-neutral-600 dark:text-neutral-400">
                {['📸 Instagram', '▶️ YouTube', '📘 Facebook', '𝕏 Twitter'].map((p) => (
                  <span key={p} className="px-2 py-1 bg-neutral-100 dark:bg-neutral-800 rounded-full">{p}</span>
                ))}
              </div>

              {/* Tabs */}
              <div className="flex bg-neutral-100 dark:bg-neutral-800/60 rounded-xl p-1 gap-1">
                {[
                  { id: 'url', label: '🔗 Paste URL', icon: Link },
                  { id: 'upload', label: '📁 Upload Video', icon: Upload },
                ].map(({ id, label }) => (
                  <button
                    key={id}
                    onClick={() => setTab(id)}
                    className={`flex-1 py-2 px-3 rounded-lg text-xs font-semibold transition-all ${
                      tab === id
                        ? 'bg-emerald-600 text-white shadow'
                        : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-neutral-200'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>

              {/* URL Tab */}
              {tab === 'url' && (
                <div className="space-y-3">
                  <div>
                    <label className="block text-xs font-semibold text-neutral-600 dark:text-neutral-400 mb-1.5">
                      Social Media Video URL
                    </label>
                    <input
                      type="url"
                      value={url}
                      onChange={(e) => setUrl(e.target.value)}
                      onKeyDown={(e) => e.key === 'Enter' && handleAnalyzeUrl()}
                      placeholder="https://www.instagram.com/reel/... or YouTube Shorts URL..."
                      className="w-full px-3 py-2.5 bg-neutral-50 dark:bg-neutral-900 border border-neutral-300 dark:border-neutral-700 rounded-xl text-sm text-neutral-900 dark:text-neutral-200 placeholder-neutral-400 dark:placeholder-neutral-600 focus:outline-none focus:border-emerald-500 transition-colors"
                    />
                  </div>
                  <div className="p-2.5 bg-blue-500/10 border border-blue-500/20 rounded-lg text-[10px] text-blue-700 dark:text-blue-300">
                    <span className="font-semibold">Note:</span> Social media platforms may block video downloads.
                    If the video cannot be retrieved, NOVA AI will analyze public metadata and ask you to upload the video.
                  </div>
                  <button
                    onClick={handleAnalyzeUrl}
                    disabled={!url.trim()}
                    className="w-full py-2.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 disabled:cursor-not-allowed text-white text-sm font-semibold rounded-xl transition-colors flex items-center justify-center gap-2"
                  >
                    <Play className="w-4 h-4" /> Investigate Video
                  </button>
                </div>
              )}

              {/* Upload Tab */}
              {tab === 'upload' && (
                <div className="space-y-3">
                  <div
                    onClick={() => fileRef.current?.click()}
                    className="border-2 border-dashed border-neutral-700 rounded-xl p-6 text-center cursor-pointer hover:border-emerald-500/60 hover:bg-emerald-500/5 transition-all"
                  >
                    {file ? (
                      <div className="space-y-1">
                        <FileVideo className="w-8 h-8 text-emerald-400 mx-auto" />
                        <div className="text-sm font-semibold text-neutral-200">{file.name}</div>
                        <div className="text-xs text-neutral-500">{(file.size / 1024 / 1024).toFixed(1)} MB</div>
                      </div>
                    ) : (
                      <div className="space-y-2">
                        <Upload className="w-8 h-8 text-neutral-500 mx-auto" />
                        <div className="text-sm text-neutral-400">Drop video here or click to browse</div>
                        <div className="text-xs text-neutral-600">MP4, MOV, WebM supported</div>
                      </div>
                    )}
                  </div>
                  <input
                    ref={fileRef}
                    type="file"
                    accept="video/mp4,video/quicktime,video/webm,video/avi,video/x-matroska"
                    className="hidden"
                    onChange={(e) => setFile(e.target.files?.[0] || null)}
                  />
                  {file && (
                    <button
                      onClick={handleAnalyzeVideo}
                      className="w-full py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-semibold rounded-xl transition-colors flex items-center justify-center gap-2"
                    >
                      <Play className="w-4 h-4" /> Investigate Video
                    </button>
                  )}
                </div>
              )}
            </div>
          )}

          {phase === 'progress' && (
            <ProgressView stage={stage} progress={progress} elapsedSeconds={elapsedSeconds} />
          )}

          {phase === 'report' && report && (
            <ReportView report={report} onAnalyzeAnother={reset} />
          )}

          {phase === 'error' && (
            <div className="flex flex-col items-center gap-4 py-6">
              <XCircle className="w-10 h-10 text-red-400" />
              <div className="text-center">
                <div className="text-sm font-semibold text-neutral-200 mb-1">Investigation Failed</div>
                <div className="text-xs text-neutral-500 max-w-xs">{errorMsg}</div>
              </div>
              <button
                onClick={reset}
                className="px-4 py-2 bg-neutral-700 hover:bg-neutral-600 text-neutral-200 text-xs rounded-lg transition-colors flex items-center gap-1.5"
              >
                <RotateCcw className="w-3.5 h-3.5" /> Try Again
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
