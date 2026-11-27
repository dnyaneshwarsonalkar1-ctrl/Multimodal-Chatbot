import React, { useState, useRef } from 'react';
import {
  X,
  Link as LinkIcon,
  Upload,
  Video,
  ShieldCheck,
  AlertTriangle,
  AlertOctagon,
  CheckCircle2,
  HelpCircle,
  Cpu,
  ExternalLink,
  Download,
  MessageSquarePlus,
  RefreshCw,
  Sparkles,
  Info,
  Layers,
  FileCheck2,
  FileText
} from 'lucide-react';
import { analyzeReelUrl, analyzeReelVideo } from '../services/api';

export default function InstagramReelModal({
  isOpen,
  onClose,
  selectedModel = 'gemini-3.5-flash-lite',
  onInsertIntoChat
}) {
  const [activeTab, setActiveTab] = useState('url'); // 'url' | 'upload'
  const [reelUrl, setReelUrl] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState(0);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState('');
  const fileInputRef = useRef(null);

  if (!isOpen) return null;

  const stepsList = [
    'Validating input media & extracting keyframes...',
    'Transcribing dialogue & reading on-screen text...',
    'Searching reliable news & government gazettes...',
    'Evaluating AI-generated artifacts & facial seams...',
    'Compiling final 4-section verification report...'
  ];

  const handleFileSelect = (file) => {
    if (!file) return;
    const validExts = ['video/mp4', 'video/quicktime', 'video/webm', 'video/x-msvideo'];
    if (!validExts.includes(file.type) && !file.name.match(/\.(mp4|mov|webm|avi|m4v)$/i)) {
      setErrorMessage('Please select a valid video file (.mp4, .mov, or .webm).');
      return;
    }
    setErrorMessage('');
    setSelectedFile(file);
    const url = URL.createObjectURL(file);
    setFilePreview(url);
  };

  const handleStartAnalysis = async () => {
    setErrorMessage('');
    setIsAnalyzing(true);
    setAnalysisStep(0);
    setAnalysisResult(null);

    // Progress animation ticker
    const interval = setInterval(() => {
      setAnalysisStep((prev) => (prev < 4 ? prev + 1 : prev));
    }, 1800);

    try {
      let res;
      if (activeTab === 'url') {
        if (!reelUrl.trim()) {
          throw new Error('Please enter an Instagram Reel link.');
        }
        res = await analyzeReelUrl(reelUrl.trim(), selectedModel);
      } else {
        if (!selectedFile) {
          throw new Error('Please select or drop a Reel video file.');
        }
        res = await analyzeReelVideo(selectedFile, selectedModel);
      }

      clearInterval(interval);
      setAnalysisStep(4);
      setAnalysisResult(res);
    } catch (err) {
      clearInterval(interval);
      setErrorMessage(err.message || 'Analysis encountered an error.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleReset = () => {
    setAnalysisResult(null);
    setErrorMessage('');
    setReelUrl('');
    setSelectedFile(null);
    if (filePreview) {
      URL.revokeObjectURL(filePreview);
      setFilePreview(null);
    }
  };

  const handleDownloadReport = () => {
    if (!analysisResult?.report_markdown) return;
    const blob = new Blob([analysisResult.report_markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `NOVA_Reel_Analysis_${Date.now()}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleInsertChat = () => {
    if (analysisResult?.report_markdown && onInsertIntoChat) {
      const sourceLabel = activeTab === 'url' ? reelUrl : (selectedFile?.name || 'Uploaded Reel Video');
      onInsertIntoChat(analysisResult.report_markdown, sourceLabel);
      onClose();
    }
  };

  // Verdict style helpers
  const getVerdictBadge = (verdict) => {
    switch (verdict) {
      case 'Supported':
        return {
          bg: 'bg-emerald-500/15 border-emerald-500/40 text-emerald-600 dark:text-emerald-400',
          icon: CheckCircle2,
          label: 'Supported'
        };
      case 'Contradicted':
        return {
          bg: 'bg-rose-500/15 border-rose-500/40 text-rose-600 dark:text-rose-400',
          icon: AlertOctagon,
          label: 'Contradicted (Fake / Debunked)'
        };
      case 'Misleading':
        return {
          bg: 'bg-amber-500/15 border-amber-500/40 text-amber-600 dark:text-amber-400',
          icon: AlertTriangle,
          label: 'Misleading (Altered Context)'
        };
      default:
        return {
          bg: 'bg-neutral-500/15 border-neutral-500/40 text-neutral-600 dark:text-neutral-400',
          icon: HelpCircle,
          label: 'Unverified (Insufficient Proof)'
        };
    }
  };

  const getAiBadge = (result) => {
    switch (result) {
      case 'Likely AI-generated':
        return {
          bg: 'bg-rose-500/15 border-rose-500/40 text-rose-600 dark:text-rose-400',
          icon: Cpu,
          label: 'Likely AI-Generated'
        };
      case 'Possible manipulation':
        return {
          bg: 'bg-amber-500/15 border-amber-500/40 text-amber-600 dark:text-amber-400',
          icon: Layers,
          label: 'Possible Manipulation / Splicing'
        };
      case 'No clear AI indicators':
        return {
          bg: 'bg-emerald-500/15 border-emerald-500/40 text-emerald-600 dark:text-emerald-400',
          icon: ShieldCheck,
          label: 'No Clear AI Indicators (Authentic Motion)'
        };
      default:
        return {
          bg: 'bg-neutral-500/15 border-neutral-500/40 text-neutral-600 dark:text-neutral-400',
          icon: HelpCircle,
          label: 'Inconclusive'
        };
    }
  };

  const report = analysisResult?.report_data;
  const news = report?.news_verification;
  const ai = report?.ai_media_detection;
  const info = report?.reel_info;
  const overall = report?.overall_assessment;

  const verdictBadge = news ? getVerdictBadge(news.verdict) : null;
  const aiBadge = ai ? getAiBadge(ai.result) : null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-4 bg-black/60 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="relative w-full max-w-2xl max-h-[92vh] flex flex-col bg-white dark:bg-[#1e1e1e] border border-neutral-200 dark:border-neutral-800 rounded-3xl shadow-2xl overflow-hidden font-body">

        {/* Modal Header with Instagram Gradient Badge */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-neutral-200 dark:border-neutral-800 bg-neutral-50/70 dark:bg-[#252525]">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-[#f09433] via-[#dc2743] to-[#bc1888] flex items-center justify-center shadow-md shadow-pink-500/20 text-white">
              <svg className="w-5 h-5 fill-current" viewBox="0 0 24 24">
                <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
              </svg>
            </div>
            <div>
              <h2 className="text-base font-semibold text-neutral-900 dark:text-neutral-100 flex items-center space-x-2">
                <span>Instagram Reel Analyzer</span>
                <span className="px-2 py-0.5 text-[10px] font-semibold bg-pink-500/10 text-pink-600 dark:text-pink-400 rounded-full border border-pink-500/20">
                  AI Forensics
                </span>
              </h2>
              <p className="text-xs text-neutral-500 dark:text-neutral-400">
                Fake news fact-checker & deepfake media detector
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-xl hover:bg-neutral-200 dark:hover:bg-neutral-800 text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-200 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5">

          {/* If analysis result is ready: Show Result View */}
          {analysisResult ? (
            <div className="space-y-4 animate-in fade-in duration-300">

              {/* Status Notice if URL mode restricted video download */}
              {analysisResult.requires_video_upload_for_deepfake && (
                <div className="flex items-start space-x-3 p-3.5 rounded-2xl bg-amber-500/10 border border-amber-500/25 text-amber-800 dark:text-amber-300 text-xs">
                  <Info className="w-4 h-4 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold">Instagram Access Notice: </span>
                    Instagram protects raw video streams behind bot authentication. Public caption claims were verified below. For video deepfake detection, upload the downloaded Reel or screen recording.
                  </div>
                </div>
              )}

              {/* Dual Verdict Badges Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {/* News Verdict Card */}
                {verdictBadge && (
                  <div className={`p-4 rounded-2xl border flex items-center space-x-3 ${verdictBadge.bg}`}>
                    <verdictBadge.icon className="w-7 h-7 shrink-0" />
                    <div>
                      <div className="text-[11px] uppercase tracking-wider font-semibold opacity-80">
                        News Verification
                      </div>
                      <div className="text-base font-bold">
                        {news?.verdict || 'Unverified'}
                      </div>
                    </div>
                  </div>
                )}

                {/* AI Deepfake Card */}
                {aiBadge && (
                  <div className={`p-4 rounded-2xl border flex items-center space-x-3 ${aiBadge.bg}`}>
                    <aiBadge.icon className="w-7 h-7 shrink-0" />
                    <div>
                      <div className="text-[11px] uppercase tracking-wider font-semibold opacity-80">
                        AI Media Forensics
                      </div>
                      <div className="text-base font-bold">
                        {ai?.result || 'Inconclusive'}
                      </div>
                    </div>
                  </div>
                )}
              </div>

              {/* Extracted Keyframe Previews (if available) */}
              {analysisResult.thumbnails && analysisResult.thumbnails.length > 0 && (
                <div>
                  <div className="text-xs font-semibold text-neutral-600 dark:text-neutral-300 mb-1.5 flex items-center space-x-1">
                    <Video className="w-3.5 h-3.5 text-pink-500" />
                    <span>Analyzed Keyframes ({analysisResult.thumbnails.length})</span>
                  </div>
                  <div className="flex space-x-2 overflow-x-auto pb-1">
                    {analysisResult.thumbnails.map((thumb, idx) => (
                      <img
                        key={idx}
                        src={thumb}
                        alt={`Reel keyframe ${idx + 1}`}
                        className="w-24 h-32 object-cover rounded-xl border border-neutral-200 dark:border-neutral-700 shadow-sm"
                      />
                    ))}
                  </div>
                </div>
              )}

              {/* Section 1: Reel Information */}
              <div className="p-4 rounded-2xl bg-neutral-50 dark:bg-[#252525] border border-neutral-200 dark:border-neutral-800 space-y-2">
                <div className="flex items-center justify-between text-xs font-semibold text-neutral-700 dark:text-neutral-200 border-b border-neutral-200 dark:border-neutral-800 pb-2">
                  <span>1. Reel Information</span>
                  <span className="text-[11px] font-normal text-neutral-500">
                    {info?.duration_seconds ? (typeof info.duration_seconds === 'number' ? `${info.duration_seconds}s` : info.duration_seconds) : ''} • {info?.aspect_ratio || '9:16'}
                  </span>
                </div>
                <div className="text-xs space-y-1">
                  <div>
                    <span className="text-neutral-400">Main Topic: </span>
                    <span className="font-semibold text-neutral-800 dark:text-neutral-200">{info?.main_topic}</span>
                  </div>
                  {info?.transcript && (
                    <div className="pt-1">
                      <span className="text-neutral-400">Extracted Transcript / Content:</span>
                      <p className="mt-1 p-2.5 rounded-xl bg-white dark:bg-[#1a1a1a] text-neutral-600 dark:text-neutral-300 italic text-[11px] leading-relaxed border border-neutral-100 dark:border-neutral-800 max-h-28 overflow-y-auto">
                        "{info.transcript}"
                      </p>
                    </div>
                  )}
                </div>
              </div>

              {/* Section 2: News Verification Details */}
              <div className="p-4 rounded-2xl bg-neutral-50 dark:bg-[#252525] border border-neutral-200 dark:border-neutral-800 space-y-2.5">
                <div className="flex items-center justify-between text-xs font-semibold text-neutral-700 dark:text-neutral-200 border-b border-neutral-200 dark:border-neutral-800 pb-2">
                  <span>2. News Verification Analysis</span>
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${verdictBadge?.bg}`}>
                    {news?.verdict}
                  </span>
                </div>
                <div className="text-xs space-y-2">
                  <div>
                    <span className="text-neutral-400">Primary Claim: </span>
                    <span className="font-medium text-neutral-800 dark:text-neutral-200">"{news?.main_claim}"</span>
                  </div>
                  <div>
                    <span className="text-neutral-400">Explanation: </span>
                    <span className="text-neutral-700 dark:text-neutral-300">{news?.explanation}</span>
                  </div>

                  {/* Supporting Evidence */}
                  {news?.supporting_evidence && news.supporting_evidence.length > 0 && (
                    <div>
                      <div className="text-[11px] font-semibold text-emerald-600 dark:text-emerald-400">
                        Supporting Evidence:
                      </div>
                      <ul className="list-disc list-inside text-[11px] text-neutral-600 dark:text-neutral-300 space-y-0.5 mt-0.5">
                        {news.supporting_evidence.map((s, i) => <li key={i}>{s}</li>)}
                      </ul>
                    </div>
                  )}

                  {/* Contradicting Evidence */}
                  {news?.contradicting_evidence && news.contradicting_evidence.length > 0 && (
                    <div>
                      <div className="text-[11px] font-semibold text-rose-600 dark:text-rose-400">
                        Contradicting Evidence:
                      </div>
                      <ul className="list-disc list-inside text-[11px] text-neutral-600 dark:text-neutral-300 space-y-0.5 mt-0.5">
                        {news.contradicting_evidence.map((c, i) => <li key={i}>{c}</li>)}
                      </ul>
                    </div>
                  )}

                  {/* Source Links */}
                  {news?.source_links && news.source_links.length > 0 && (
                    <div className="pt-1">
                      <div className="text-[11px] font-semibold text-neutral-500 mb-1">
                        Verified Sources & Citations:
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {news.source_links.map((src, i) => (
                          <a
                            key={i}
                            href={src.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-xl bg-blue-500/10 hover:bg-blue-500/20 text-blue-600 dark:text-blue-400 text-[11px] font-medium border border-blue-500/20 transition-colors"
                          >
                            <span>{src.title || 'Source Reference'}</span>
                            <ExternalLink className="w-3 h-3 ml-0.5" />
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Section 3: AI Media & Deepfake Detection Details */}
              <div className="p-4 rounded-2xl bg-neutral-50 dark:bg-[#252525] border border-neutral-200 dark:border-neutral-800 space-y-2">
                <div className="flex items-center justify-between text-xs font-semibold text-neutral-700 dark:text-neutral-200 border-b border-neutral-200 dark:border-neutral-800 pb-2">
                  <span>3. AI Media & Deepfake Forensics</span>
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${aiBadge?.bg}`}>
                    {ai?.result}
                  </span>
                </div>
                <div className="text-xs space-y-1.5 text-neutral-700 dark:text-neutral-300">
                  <div>
                    <span className="text-neutral-400 font-normal">Visual Analysis: </span>
                    <span>{ai?.visual_analysis}</span>
                  </div>
                  <div>
                    <span className="text-neutral-400 font-normal">Audio Analysis: </span>
                    <span>{ai?.audio_analysis}</span>
                  </div>
                  <div className="text-[11px] text-neutral-400 italic pt-1">
                    Limitations: {ai?.technical_limitations}
                  </div>
                </div>
              </div>

              {/* Section 4: Overall Assessment */}
              <div className="p-4 rounded-2xl bg-neutral-50 dark:bg-[#252525] border border-neutral-200 dark:border-neutral-800 space-y-2">
                <div className="text-xs font-semibold text-neutral-700 dark:text-neutral-200 border-b border-neutral-200 dark:border-neutral-800 pb-2 flex justify-between">
                  <span>4. Overall Assessment & Sharing Guidance</span>
                  <span className="text-neutral-400 text-[11px] font-normal">
                    Evidence Strength: <strong>{overall?.evidence_strength || 'Moderate'}</strong>
                  </span>
                </div>
                <p className="text-xs text-neutral-700 dark:text-neutral-300 leading-relaxed">
                  {overall?.summary}
                </p>
                {overall?.sharing_checklist && (
                  <div className="pt-1 space-y-1">
                    <div className="text-[11px] font-semibold text-neutral-500">
                      Before sharing this Reel, verify:
                    </div>
                    {overall.sharing_checklist.map((chk, i) => (
                      <div key={i} className="flex items-center space-x-2 text-[11px] text-neutral-600 dark:text-neutral-400">
                        <FileCheck2 className="w-3.5 h-3.5 text-pink-500 shrink-0" />
                        <span>{chk}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

            </div>
          ) : isAnalyzing ? (
            /* Loading & Multi-step Progress Animation */
            <div className="py-12 flex flex-col items-center justify-center space-y-6 text-center animate-in fade-in duration-300">
              <div className="relative">
                <div className="w-20 h-20 rounded-3xl bg-gradient-to-tr from-[#f09433] via-[#dc2743] to-[#bc1888] animate-pulse flex items-center justify-center shadow-xl shadow-pink-500/30 text-white">
                  <Sparkles className="w-9 h-9 animate-spin" />
                </div>
                <div className="absolute -bottom-2 -right-2 w-7 h-7 rounded-full bg-emerald-500 border-2 border-white dark:border-[#1e1e1e] flex items-center justify-center text-white">
                  <ShieldCheck className="w-4 h-4" />
                </div>
              </div>

              <div className="space-y-2 max-w-sm">
                <h3 className="text-base font-bold text-neutral-900 dark:text-neutral-100">
                  Forensic Media Analysis in Progress...
                </h3>
                <p className="text-xs text-neutral-500 dark:text-neutral-400">
                  {stepsList[analysisStep]}
                </p>
              </div>

              {/* Progress Steps Indicators */}
              <div className="w-full max-w-xs space-y-2 text-left text-xs">
                {stepsList.map((st, idx) => (
                  <div
                    key={idx}
                    className={`flex items-center space-x-2.5 transition-colors ${
                      idx < analysisStep
                        ? 'text-emerald-600 dark:text-emerald-400'
                        : idx === analysisStep
                        ? 'text-pink-600 dark:text-pink-400 font-semibold'
                        : 'text-neutral-400 dark:text-neutral-600'
                    }`}
                  >
                    <div
                      className={`w-4 h-4 rounded-full flex items-center justify-center text-[10px] ${
                        idx < analysisStep
                          ? 'bg-emerald-500 text-white'
                          : idx === analysisStep
                          ? 'bg-pink-500 text-white animate-pulse'
                          : 'bg-neutral-200 dark:bg-neutral-800'
                      }`}
                    >
                      {idx < analysisStep ? '✓' : idx + 1}
                    </div>
                    <span className="text-[11px] truncate">{st}</span>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            /* Input Setup View */
            <div className="space-y-4">
              {/* Tabs Switcher: URL vs Upload */}
              <div className="flex p-1 rounded-2xl bg-neutral-100 dark:bg-[#252525] border border-neutral-200 dark:border-neutral-800">
                <button
                  type="button"
                  onClick={() => { setActiveTab('url'); setErrorMessage(''); }}
                  className={`flex-1 flex items-center justify-center space-x-2 py-2 rounded-xl text-xs font-semibold transition-all cursor-pointer ${
                    activeTab === 'url'
                      ? 'bg-white dark:bg-[#1e1e1e] text-neutral-900 dark:text-neutral-100 shadow-sm'
                      : 'text-neutral-500 hover:text-neutral-800 dark:hover:text-neutral-200'
                  }`}
                >
                  <LinkIcon className="w-3.5 h-3.5 text-pink-500" />
                  <span>Paste Instagram Link</span>
                </button>
                <button
                  type="button"
                  onClick={() => { setActiveTab('upload'); setErrorMessage(''); }}
                  className={`flex-1 flex items-center justify-center space-x-2 py-2 rounded-xl text-xs font-semibold transition-all cursor-pointer ${
                    activeTab === 'upload'
                      ? 'bg-white dark:bg-[#1e1e1e] text-neutral-900 dark:text-neutral-100 shadow-sm'
                      : 'text-neutral-500 hover:text-neutral-800 dark:hover:text-neutral-200'
                  }`}
                >
                  <Upload className="w-3.5 h-3.5 text-pink-500" />
                  <span>Upload Reel / Video</span>
                </button>
              </div>

              {/* Tab 1: URL Input */}
              {activeTab === 'url' && (
                <div className="space-y-3">
                  <label className="block text-xs font-medium text-neutral-700 dark:text-neutral-300">
                    Instagram Reel URL
                  </label>
                  <div className="relative">
                    <input
                      type="url"
                      value={reelUrl}
                      onChange={(e) => setReelUrl(e.target.value)}
                      placeholder="https://www.instagram.com/reel/C8xyz... or /p/..."
                      className="w-full pl-3.5 pr-20 py-2.5 rounded-2xl border border-neutral-200 dark:border-neutral-700 bg-neutral-50 dark:bg-[#252525] text-xs text-neutral-900 dark:text-neutral-100 focus:outline-none focus:ring-2 focus:ring-pink-500/30 focus:border-pink-500"
                    />
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          const text = await navigator.clipboard.readText();
                          if (text) setReelUrl(text);
                        } catch (e) {}
                      }}
                      className="absolute right-2 top-1.5 px-2.5 py-1 text-[11px] font-semibold bg-neutral-200 dark:bg-neutral-700 hover:bg-neutral-300 dark:hover:bg-neutral-600 rounded-xl text-neutral-700 dark:text-neutral-200 transition-colors"
                    >
                      Paste
                    </button>
                  </div>
                  <p className="text-[11px] text-neutral-400">
                    Supports public Instagram Reels, videos, and post links. Factual claims in the Reel will be cross-checked with verified news sources.
                  </p>
                </div>
              )}

              {/* Tab 2: Video Upload Dropzone */}
              {activeTab === 'upload' && (
                <div className="space-y-3">
                  <div
                    onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
                    onDragLeave={() => setIsDragging(false)}
                    onDrop={(e) => {
                      e.preventDefault();
                      setIsDragging(false);
                      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
                        handleFileSelect(e.dataTransfer.files[0]);
                      }
                    }}
                    onClick={() => fileInputRef.current?.click()}
                    className={`relative p-6 rounded-2xl border-2 border-dashed transition-all cursor-pointer flex flex-col items-center justify-center text-center space-y-2 ${
                      isDragging
                        ? 'border-pink-500 bg-pink-50/10 ring-2 ring-pink-500/20'
                        : selectedFile
                        ? 'border-emerald-500/50 bg-emerald-500/5'
                        : 'border-neutral-200 dark:border-neutral-700 hover:border-pink-500/50 bg-neutral-50/50 dark:bg-[#252525]/50'
                    }`}
                  >
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".mp4,.mov,.webm,.avi,.m4v,video/*"
                      onChange={(e) => {
                        if (e.target.files && e.target.files[0]) {
                          handleFileSelect(e.target.files[0]);
                        }
                      }}
                      className="hidden"
                    />

                    {selectedFile ? (
                      <div className="space-y-1">
                        <CheckCircle2 className="w-8 h-8 text-emerald-500 mx-auto" />
                        <div className="text-xs font-semibold text-neutral-900 dark:text-neutral-100">
                          {selectedFile.name}
                        </div>
                        <div className="text-[10px] text-neutral-400">
                          {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB • Click to choose different video
                        </div>
                      </div>
                    ) : (
                      <>
                        <div className="w-10 h-10 rounded-2xl bg-pink-500/10 text-pink-500 flex items-center justify-center">
                          <Upload className="w-5 h-5" />
                        </div>
                        <div className="text-xs font-semibold text-neutral-800 dark:text-neutral-200">
                          Drop Reel video file here, or browse
                        </div>
                        <div className="text-[10px] text-neutral-400">
                          Supports MP4, MOV, WebM (Recorded or downloaded Reels up to 60MB)
                        </div>
                      </>
                    )}
                  </div>

                  {filePreview && (
                    <div className="rounded-2xl overflow-hidden border border-neutral-200 dark:border-neutral-800 max-h-40 flex justify-center bg-black">
                      <video src={filePreview} controls className="max-h-40" />
                    </div>
                  )}
                </div>
              )}

              {/* Informational Guidelines Card */}
              <div className="p-3.5 rounded-2xl bg-neutral-50 dark:bg-[#252525] border border-neutral-200 dark:border-neutral-800 space-y-1.5 text-xs text-neutral-500 dark:text-neutral-400">
                <div className="font-semibold text-neutral-700 dark:text-neutral-300 flex items-center space-x-1.5">
                  <ShieldCheck className="w-4 h-4 text-emerald-500" />
                  <span>Evidence-Based Fact Checking & Safety</span>
                </div>
                <p className="text-[11px] leading-relaxed">
                  NOVA AI cross-checks viral claims against official government gazettes, news bureaus, and fact-checking institutions. Video frames are inspected for generative artifacts without assuming visual flaws equal forgery.
                </p>
              </div>

              {/* Error Message */}
              {errorMessage && (
                <div className="p-3 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-600 dark:text-rose-400 text-xs flex items-center space-x-2">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{errorMessage}</span>
                </div>
              )}
            </div>
          )}

        </div>

        {/* Modal Footer Controls */}
        <div className="px-5 py-3.5 border-t border-neutral-200 dark:border-neutral-800 bg-neutral-50/70 dark:bg-[#252525] flex items-center justify-between">
          {analysisResult ? (
            <div className="flex items-center space-x-2 w-full justify-between">
              <button
                type="button"
                onClick={handleReset}
                className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-600 dark:text-neutral-300 text-xs font-medium transition-colors"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                <span>Analyze Another</span>
              </button>

              <div className="flex items-center space-x-2">
                <button
                  type="button"
                  onClick={handleDownloadReport}
                  className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-600 dark:text-neutral-300 text-xs font-medium transition-colors"
                  title="Download Markdown Report"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>Download</span>
                </button>

                <button
                  type="button"
                  onClick={handleInsertChat}
                  className="flex items-center space-x-1.5 px-4 py-1.5 rounded-xl bg-gradient-to-tr from-[#f09433] via-[#dc2743] to-[#bc1888] hover:opacity-95 text-white text-xs font-semibold shadow-md shadow-pink-500/20 transition-all cursor-pointer"
                >
                  <MessageSquarePlus className="w-3.5 h-3.5" />
                  <span>Insert in Chat</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-between w-full">
              <span className="text-[11px] text-neutral-400">
                Model: <strong>{selectedModel}</strong>
              </span>

              <div className="flex items-center space-x-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-3 py-1.5 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-600 dark:text-neutral-300 text-xs font-medium transition-colors"
                >
                  Cancel
                </button>

                <button
                  type="button"
                  onClick={handleStartAnalysis}
                  disabled={isAnalyzing || (activeTab === 'url' ? !reelUrl.trim() : !selectedFile)}
                  className={`flex items-center space-x-1.5 px-4 py-1.5 rounded-xl text-xs font-semibold text-white shadow-md transition-all ${
                    isAnalyzing || (activeTab === 'url' ? !reelUrl.trim() : !selectedFile)
                      ? 'bg-neutral-300 dark:bg-neutral-700 opacity-60 cursor-not-allowed'
                      : 'bg-gradient-to-tr from-[#f09433] via-[#dc2743] to-[#bc1888] hover:opacity-95 shadow-pink-500/20 cursor-pointer'
                  }`}
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>{isAnalyzing ? 'Analyzing...' : 'Analyze Reel'}</span>
                </button>
              </div>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
