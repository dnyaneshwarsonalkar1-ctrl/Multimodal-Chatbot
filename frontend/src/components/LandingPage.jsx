import React from 'react';
import {
  Zap,
  ArrowRight,
  Check,
  X,
  Sparkles,
  Eye,
  Brain,
  Search,
  Languages,
  Mic,
  FileText,
  Star,
  ShieldCheck,
  Cpu,
  Layers,
  Terminal,
  ExternalLink,
  Code2,
  Globe,
  Share2,
  MessageSquare
} from 'lucide-react';

export default function LandingPage({ onLaunchApp }) {
  const brands = [
    'ACME CORP',
    'GLOBEX INDUSTRIES',
    'SOYLENT RESEARCH',
    'INITECH SYSTEMS',
    'MASSIVE DYNAMIC',
    'WAYNE ENTERPRISES',
    'STARK ROBOTICS',
    'CYBERDYNE AI',
    'TYRELL BIOMED'
  ];

  return (
    <div className="min-h-screen bg-[#ffe17c] text-black font-satoshi selection:bg-black selection:text-[#ffe17c]">
      {/* 1. FIXED NAVIGATION */}
      <header className="fixed top-0 left-0 right-0 h-20 bg-[#ffe17c] border-b-2 border-black z-50 flex items-center justify-between px-4 md:px-8">
        {/* Left: Brand Logo */}
        <div className="flex items-center gap-3 cursor-pointer" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}>
          <div className="w-10 h-10 bg-black flex items-center justify-center border-2 border-black neo-shadow-4 rounded-lg">
            <Zap className="w-6 h-6 text-[#ffe17c] fill-[#ffe17c]" />
          </div>
          <span className="font-cabinet font-extrabold text-2xl tracking-tighter text-black uppercase">
            IntelliBot<span className="text-black">.AI</span>
          </span>
        </div>

        {/* Center: Horizontal Navigation Links */}
        <nav className="hidden lg:flex items-center gap-8 font-satoshi font-bold text-sm tracking-wide">
          <a href="#features" className="hover:underline underline-offset-4 decoration-2">FEATURES</a>
          <a href="#comparison" className="hover:underline underline-offset-4 decoration-2">WHY INTELLIBOT</a>
          <a href="#how-it-works" className="hover:underline underline-offset-4 decoration-2">HOW IT WORKS</a>
          <a href="#personas" className="hover:underline underline-offset-4 decoration-2">USE CASES</a>
          <a href="#reviews" className="hover:underline underline-offset-4 decoration-2">TESTIMONIALS</a>
        </nav>

        {/* Right: CTA Buttons */}
        <div className="flex items-center gap-3">
          <button
            onClick={onLaunchApp}
            className="neo-push-btn text-sm py-2 px-4 md:px-6 uppercase tracking-wider"
          >
            Launch Chatbot
            <ArrowRight className="w-4 h-4 ml-2" />
          </button>
        </div>
      </header>

      {/* 2. HERO SECTION */}
      <section className="pt-28 pb-20 md:pt-36 md:pb-28 px-4 md:px-8 border-b-2 border-black neo-dot-bg">
        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          {/* Left Column (Content & CTAs) */}
          <div className="lg:col-span-7 flex flex-col items-start gap-6">
            {/* Pill Badge */}
            <div className="inline-flex items-center gap-2 bg-white px-4 py-1.5 rounded-full border-2 border-black neo-shadow-4 text-xs md:text-sm font-bold uppercase tracking-wider">
              <span className="w-2.5 h-2.5 rounded-full bg-[#171e19] animate-ping" />
              <span>NEW: AI MULTIMODAL ASSISTANT 2.0</span>
            </div>

            {/* Giant Cabinet Grotesk Heading with Text Stroke Keyword */}
            <h1 className="font-cabinet text-5xl sm:text-6xl md:text-7xl lg:text-8xl font-black leading-[0.92] tracking-tighter text-black">
              THE UNFAIR <br />
              <span className="neo-text-stroke">ADVANTAGE</span> FOR <br />
              INTELLIGENT AI.
            </h1>

            {/* Subtitle */}
            <p className="text-lg md:text-xl text-black/90 font-medium max-w-xl leading-relaxed">
              Supercharged multimodal AI with Google Gemini 2.5 Flash, real Scikit-Learn intent classification, TF-IDF cosine retrieval, 6-language translation, and computer vision.
            </p>

            {/* CTA Group */}
            <div className="flex flex-wrap items-center gap-4 pt-2">
              <button
                onClick={onLaunchApp}
                className="neo-push-btn text-base md:text-lg py-3.5 px-8"
              >
                <span>Start Free Trial</span>
                <ArrowRight className="w-5 h-5 ml-2.5" />
              </button>

              <a
                href="#features"
                className="neo-push-btn-secondary text-base md:text-lg py-3.5 px-6"
              >
                Explore Features
              </a>
            </div>

            {/* Micro-proof Trust Points */}
            <div className="flex flex-wrap items-center gap-6 pt-4 text-xs md:text-sm font-bold text-black/80">
              <div className="flex items-center gap-2">
                <Check className="w-4 h-4 text-black stroke-[3]" />
                <span>100% Free Tier API</span>
              </div>
              <div className="flex items-center gap-2">
                <Check className="w-4 h-4 text-black stroke-[3]" />
                <span>Real ML & NLP Models</span>
              </div>
              <div className="flex items-center gap-2">
                <Check className="w-4 h-4 text-black stroke-[3]" />
                <span>Zero Latency Fallback</span>
              </div>
            </div>
          </div>

          {/* Right Column (Browser Mockup Dashboard) */}
          <div className="lg:col-span-5">
            <div className="bg-white border-2 border-black rounded-2xl neo-shadow-12 overflow-hidden">
              {/* Browser Header Bar */}
              <div className="bg-black text-white px-4 py-3 flex items-center justify-between border-b-2 border-black">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full bg-[#ff5f57] border border-black inline-block" />
                  <span className="w-3 h-3 rounded-full bg-[#febc2e] border border-black inline-block" />
                  <span className="w-3 h-3 rounded-full bg-[#28c840] border border-black inline-block" />
                </div>
                <div className="bg-[#171e19] text-[#b7c6c2] text-xs font-mono px-3 py-1 rounded border border-neutral-700 max-w-[200px] truncate">
                  https://intelli.bot/v2/live
                </div>
                <div className="w-3" />
              </div>

              {/* Mockup Internal Content */}
              <div className="p-5 bg-neutral-100 flex flex-col gap-4">
                {/* Stats row with Sage and Charcoal cards */}
                <div className="grid grid-cols-2 gap-3">
                  <div className="bg-[#b7c6c2] border-2 border-black p-3 rounded-xl neo-shadow-4">
                    <div className="text-[11px] font-bold uppercase tracking-wider text-black/80">Vision Accuracy</div>
                    <div className="font-cabinet font-extrabold text-2xl text-black">99.4%</div>
                    <div className="text-[10px] font-bold text-black/70">Multimodal Gemini 2.5</div>
                  </div>
                  <div className="bg-[#171e19] text-white border-2 border-black p-3 rounded-xl neo-shadow-4">
                    <div className="text-[11px] font-bold uppercase tracking-wider text-[#b7c6c2]">ML Classifier</div>
                    <div className="font-cabinet font-extrabold text-2xl text-[#ffe17c]">98.55%</div>
                    <div className="text-[10px] font-mono text-[#b7c6c2]">Logistic Regression</div>
                  </div>
                </div>

                {/* Simulated Conversation Feed */}
                <div className="bg-white border-2 border-black p-4 rounded-xl neo-shadow-4 flex flex-col gap-3">
                  {/* User message with image badge */}
                  <div className="flex items-start gap-2.5">
                    <div className="w-7 h-7 rounded-lg bg-black text-white flex items-center justify-center text-xs font-bold shrink-0">
                      U
                    </div>
                    <div className="bg-neutral-100 border border-black p-2.5 rounded-lg text-xs font-medium w-full">
                      <div className="flex items-center gap-1.5 text-[10px] font-bold text-[#171e19] bg-[#ffe17c] px-2 py-0.5 rounded border border-black mb-1 w-max">
                        <Eye className="w-3 h-3" /> plant_leaf_rust.jpg
                      </div>
                      What plant disease is visible and how do I treat it?
                    </div>
                  </div>

                  {/* AI Response Bubble */}
                  <div className="flex items-start gap-2.5">
                    <div className="w-7 h-7 rounded-lg bg-[#ffe17c] text-black border border-black flex items-center justify-center text-xs font-bold shrink-0">
                      <Zap className="w-4 h-4 fill-black" />
                    </div>
                    <div className="bg-[#b7c6c2]/40 border border-black p-2.5 rounded-lg text-xs leading-relaxed font-medium text-black">
                      <p className="font-bold text-[11px] text-[#171e19] mb-1">🌿 Diagnosis: Cedar-Apple Rust (Gymnosporangium)</p>
                      <p className="text-[11px] text-neutral-800">
                        Yellow-orange aecial pustules detected on the adaxial surface. Recommended: Apply sulfur or copper-based organic fungicide immediately.
                      </p>
                    </div>
                  </div>
                </div>

                {/* Interactive Launch Button within Mockup */}
                <button
                  onClick={onLaunchApp}
                  className="w-full bg-[#ffe17c] text-black border-2 border-black font-cabinet font-extrabold text-sm py-2.5 rounded-xl neo-shadow-4 hover:translate-x-0.5 hover:translate-y-0.5 transition-transform flex items-center justify-center gap-2"
                >
                  <Sparkles className="w-4 h-4" />
                  Test Live in IntelliBot Workspace
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. SOCIAL PROOF MARQUEE */}
      <section className="bg-[#171e19] border-b-2 border-black py-4 overflow-hidden select-none">
        <div className="animate-neo-marquee flex items-center gap-12 font-cabinet font-extrabold text-xl md:text-2xl tracking-wider text-[#b7c6c2] opacity-60">
          {brands.concat(brands).map((brand, idx) => (
            <div key={idx} className="flex items-center gap-8 shrink-0">
              <span>{brand}</span>
              <span className="w-2.5 h-2.5 bg-[#ffe17c] rounded-full inline-block" />
            </div>
          ))}
        </div>
      </section>

      {/* 4. PROBLEM VS SOLUTION */}
      <section id="comparison" className="bg-white py-24 px-4 md:px-8 border-b-2 border-black">
        <div className="max-w-7xl mx-auto">
          {/* Section Header */}
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="bg-[#ffe17c] text-black border-2 border-black px-3 py-1 text-xs font-bold uppercase rounded-full neo-shadow-4">
              Direct Comparison
            </span>
            <h2 className="font-cabinet text-4xl md:text-5xl font-black text-black mt-4 tracking-tighter">
              WHY TRADITIONAL CHATBOTS FAIL
            </h2>
            <p className="text-neutral-700 text-base md:text-lg mt-3">
              Most chatbots are either brittle rule-engines or expensive generic wrappers with zero domain intelligence.
            </p>
          </div>

          {/* Cards Side-by-Side */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-stretch">
            {/* Card A: Problem */}
            <div className="bg-[#f4f4f5] border-2 border-dashed border-neutral-400 opacity-80 rounded-3xl p-8 md:p-10 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between pb-6 border-b border-neutral-300">
                  <h3 className="font-cabinet font-extrabold text-2xl text-neutral-800">
                    The Problem: Outdated Bots
                  </h3>
                  <div className="w-9 h-9 rounded-full bg-red-100 border border-red-400 flex items-center justify-center text-red-600">
                    <X className="w-5 h-5 stroke-[2.5]" />
                  </div>
                </div>

                <ul className="mt-8 space-y-4 text-sm md:text-base font-medium text-neutral-700">
                  <li className="flex items-start gap-3">
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                    <span>Hardcoded static responses that fail on unseen user phrasing.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                    <span>Zero image vision: cannot read diagrams, math problems, or screenshots.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                    <span>No conversational context memory across follow-up turns.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                    <span>Restricted to English only; fails regional multilingual inquiries.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                    <span>Locked behind expensive enterprise pricing and rate limits.</span>
                  </li>
                </ul>
              </div>

              <div className="mt-8 pt-4 border-t border-neutral-200 text-xs font-mono text-neutral-500 uppercase">
                Legacy Stack • Static Rules • High Drop-Off
              </div>
            </div>

            {/* Card B: Solution */}
            <div className="bg-[#ffe17c] border-2 border-black rounded-3xl p-8 md:p-10 neo-shadow-8 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between pb-6 border-b-2 border-black">
                  <h3 className="font-cabinet font-extrabold text-2xl text-black">
                    The Solution: IntelliBot AI
                  </h3>
                  <div className="w-9 h-9 rounded-full bg-black flex items-center justify-center text-[#ffe17c] border border-black">
                    <Check className="w-5 h-5 stroke-[3]" />
                  </div>
                </div>

                <ul className="mt-8 space-y-4 text-sm md:text-base font-bold text-black">
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-black stroke-[3] shrink-0 mt-0.5" />
                    <span>Real ML Supervised Intent Classification (98.55% accuracy via Scikit-Learn).</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-black stroke-[3] shrink-0 mt-0.5" />
                    <span>Multimodal Vision: Reads handwritten formulas, diagrams, screenshots, leaves.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-black stroke-[3] shrink-0 mt-0.5" />
                    <span>Full Cross-turn Context Memory with automatic previous image reference.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-black stroke-[3] shrink-0 mt-0.5" />
                    <span>Native 6-Language Support: English, Kannada, Hindi, Telugu, Tamil, Malayalam.</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-black stroke-[3] shrink-0 mt-0.5" />
                    <span>Free Google Gemini 2.5 Flash + Zero-Key Offline Reasoning Engine.</span>
                  </li>
                </ul>
              </div>

              <div className="mt-8 pt-4 border-t-2 border-black text-xs font-mono font-bold uppercase tracking-wider text-black flex items-center justify-between">
                <span>Production Ready • Real ML Algorithms</span>
                <span className="bg-black text-white px-2 py-0.5 rounded text-[11px]">ACTIVE</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 5. FEATURE GRID */}
      <section id="features" className="bg-[#ffe17c] border-y-2 border-black py-24 px-4 md:px-8 neo-dot-bg">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="bg-white text-black border-2 border-black px-3 py-1 text-xs font-bold uppercase rounded-full neo-shadow-4">
              Architecture & Features
            </span>
            <h2 className="font-cabinet text-4xl md:text-5xl font-black text-black mt-4 tracking-tighter">
              BUILT FOR PRODUCTION PERFORMANCE
            </h2>
            <p className="text-black/85 text-base md:text-lg mt-3">
              Every component adheres to rigorous Machine Learning benchmarks and strict Neo-Brutalist engineering.
            </p>
          </div>

          {/* 3-Column Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="bg-white border-2 border-black p-8 rounded-xl neo-shadow-4 group hover:-translate-y-1 transition-all">
              <div className="w-16 h-16 bg-[#b7c6c2] border-2 border-black rounded-lg flex items-center justify-center mb-6 group-hover:bg-[#ffe17c] transition-colors neo-shadow-4">
                <Eye className="w-8 h-8 text-black" />
              </div>
              <h3 className="font-cabinet font-extrabold text-2xl text-black mb-3">
                Multimodal Image Vision
              </h3>
              <p className="text-neutral-700 text-sm leading-relaxed">
                Accepts JPG, PNG, and WEBP. Reads handwritten formulas, botanical diseases, UI screenshots, and diagrams with high-precision visual reasoning.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="bg-white border-2 border-black p-8 rounded-xl neo-shadow-4 group hover:-translate-y-1 transition-all">
              <div className="w-16 h-16 bg-[#b7c6c2] border-2 border-black rounded-lg flex items-center justify-center mb-6 group-hover:bg-[#ffe17c] transition-colors neo-shadow-4">
                <Brain className="w-8 h-8 text-black" />
              </div>
              <h3 className="font-cabinet font-extrabold text-2xl text-black mb-3">
                Scikit-Learn ML Classifier
              </h3>
              <p className="text-neutral-700 text-sm leading-relaxed">
                Supervised Logistic Regression pipeline with TF-IDF vectorization trained across 13 intent classes, providing transparent telemetry and confidence scoring.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="bg-white border-2 border-black p-8 rounded-xl neo-shadow-4 group hover:-translate-y-1 transition-all">
              <div className="w-16 h-16 bg-[#b7c6c2] border-2 border-black rounded-lg flex items-center justify-center mb-6 group-hover:bg-[#ffe17c] transition-colors neo-shadow-4">
                <Search className="w-8 h-8 text-black" />
              </div>
              <h3 className="font-cabinet font-extrabold text-2xl text-black mb-3">
                TF-IDF Cosine Search
              </h3>
              <p className="text-neutral-700 text-sm leading-relaxed">
                High-speed vector retrieval engine matching user queries to indexed academic domains and document chunks with exact cosine similarity thresholds.
              </p>
            </div>

            {/* Feature 4 */}
            <div className="bg-white border-2 border-black p-8 rounded-xl neo-shadow-4 group hover:-translate-y-1 transition-all">
              <div className="w-16 h-16 bg-[#b7c6c2] border-2 border-black rounded-lg flex items-center justify-center mb-6 group-hover:bg-[#ffe17c] transition-colors neo-shadow-4">
                <Languages className="w-8 h-8 text-black" />
              </div>
              <h3 className="font-cabinet font-extrabold text-2xl text-black mb-3">
                6-Language Multilingual
              </h3>
              <p className="text-neutral-700 text-sm leading-relaxed">
                Instant bi-directional comprehension and response generation for English, Kannada (ಕನ್ನಡ), Hindi (हिंदी), Telugu (తెలుగు), Tamil (தமிழ்), and Malayalam (മലയാളം).
              </p>
            </div>

            {/* Feature 5 */}
            <div className="bg-white border-2 border-black p-8 rounded-xl neo-shadow-4 group hover:-translate-y-1 transition-all">
              <div className="w-16 h-16 bg-[#b7c6c2] border-2 border-black rounded-lg flex items-center justify-center mb-6 group-hover:bg-[#ffe17c] transition-colors neo-shadow-4">
                <Mic className="w-8 h-8 text-black" />
              </div>
              <h3 className="font-cabinet font-extrabold text-2xl text-black mb-3">
                Speech Input & Audio TTS
              </h3>
              <p className="text-neutral-700 text-sm leading-relaxed">
                Seamless Web Speech STT for hands-free voice questioning combined with intelligent speech synthesis to read answers aloud in the target language.
              </p>
            </div>

            {/* Feature 6 */}
            <div className="bg-white border-2 border-black p-8 rounded-xl neo-shadow-4 group hover:-translate-y-1 transition-all">
              <div className="w-16 h-16 bg-[#b7c6c2] border-2 border-black rounded-lg flex items-center justify-center mb-6 group-hover:bg-[#ffe17c] transition-colors neo-shadow-4">
                <FileText className="w-8 h-8 text-black" />
              </div>
              <h3 className="font-cabinet font-extrabold text-2xl text-black mb-3">
                Document Chunk Indexing
              </h3>
              <p className="text-neutral-700 text-sm leading-relaxed">
                Integrated PyMuPDF document parser extracting, chunking, and embedding PDFs, TXT, and Markdown files for grounded question answering.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* 6. HOW IT WORKS */}
      <section id="how-it-works" className="bg-[#171e19] text-white py-24 px-4 md:px-8 border-b-2 border-black">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center max-w-2xl mx-auto mb-20">
            <span className="bg-[#ffe17c] text-black border-2 border-black px-3 py-1 text-xs font-bold uppercase rounded-full">
              Pipeline Architecture
            </span>
            <h2 className="font-cabinet text-4xl md:text-5xl font-black text-white mt-4 tracking-tighter">
              HOW INTELLIBOT PROCESSES QUERIES
            </h2>
            <p className="text-[#b7c6c2] text-base md:text-lg mt-3">
              A 10-step deterministic and generative AI pipeline running in milliseconds.
            </p>
          </div>

          {/* 3-Step Horizontal Flow with 24x24 Circles & Line */}
          <div className="relative">
            {/* Connecting Dark Gray Line */}
            <div className="hidden md:block absolute top-12 left-[15%] right-[15%] h-1 bg-[#272727] z-0" />

            <div className="grid grid-cols-1 md:grid-cols-3 gap-12 relative z-10">
              {/* Step 1 */}
              <div className="flex flex-col items-center text-center">
                <div className="w-24 h-24 rounded-full bg-[#171e19] border-4 border-[#b7c6c2] flex items-center justify-center font-cabinet font-black text-3xl text-[#b7c6c2] mb-6 shadow-[0_0_20px_rgba(183,198,194,0.3)]">
                  01
                </div>
                <h3 className="font-cabinet font-extrabold text-2xl text-white mb-2">
                  Input & Normalization
                </h3>
                <p className="text-[#b7c6c2] text-sm leading-relaxed max-w-xs">
                  User inputs text, voice, or attaches an image. The NLP preprocessor tokenizes, cleans contractions, and extracts MIME metadata.
                </p>
              </div>

              {/* Step 2 */}
              <div className="flex flex-col items-center text-center">
                <div className="w-24 h-24 rounded-full bg-[#171e19] border-4 border-[#ffe17c] flex items-center justify-center font-cabinet font-black text-3xl text-[#ffe17c] mb-6 shadow-[0_0_20px_rgba(255,225,124,0.4)]">
                  02
                </div>
                <h3 className="font-cabinet font-extrabold text-2xl text-white mb-2">
                  ML Intent & TF-IDF
                </h3>
                <p className="text-[#b7c6c2] text-sm leading-relaxed max-w-xs">
                  Logistic Regression classifies intent while TF-IDF vectorizes the query to calculate cosine similarity with the knowledge base.
                </p>
              </div>

              {/* Step 3 */}
              <div className="flex flex-col items-center text-center">
                <div className="w-24 h-24 rounded-full bg-[#171e19] border-4 border-white flex items-center justify-center font-cabinet font-black text-3xl text-white mb-6 shadow-[0_0_20px_rgba(255,255,255,0.4)]">
                  03
                </div>
                <h3 className="font-cabinet font-extrabold text-2xl text-white mb-2">
                  Multimodal Synthesis
                </h3>
                <p className="text-[#b7c6c2] text-sm leading-relaxed max-w-xs">
                  Gemini 2.5 Flash synthesizes answers with image perception, translated into the target language and saved in SQLite.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 7. USE CASE PERSONAS */}
      <section id="personas" className="bg-white py-24 px-4 md:px-8 border-b-2 border-black">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="bg-[#b7c6c2] text-black border-2 border-black px-3 py-1 text-xs font-bold uppercase rounded-full neo-shadow-4">
              Target Audience
            </span>
            <h2 className="font-cabinet text-4xl md:text-5xl font-black text-black mt-4 tracking-tighter">
              DESIGNED FOR SPECIALIZED WORKFLOWS
            </h2>
            <p className="text-neutral-700 text-base md:text-lg mt-3">
              From academic computer science research to daily engineering troubleshooting.
            </p>
          </div>

          {/* 3-Column Bento Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Card 1: Sage */}
            <div className="bg-[#b7c6c2] border-2 border-black rounded-2xl p-8 neo-shadow-4 flex flex-col justify-between">
              <div>
                <span className="inline-block bg-white text-black border-2 border-black px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-6">
                  STUDENTS & ACADEMICS
                </span>
                <h3 className="font-cabinet font-extrabold text-2xl text-black mb-4">
                  Step-by-Step Learning Tutor
                </h3>
                <p className="text-neutral-900 text-sm leading-relaxed mb-6">
                  Upload textbook diagrams, mathematical calculus questions, or handwritten assignments. IntelliBot breaks complex proofs into plain language with tutor analogies.
                </p>
              </div>
              <div className="bg-white/70 border border-black p-3 rounded-xl text-xs font-bold text-black">
                Featured: Math Solver & Document Parsing
              </div>
            </div>

            {/* Card 2: Yellow with 8px Hard Shadow */}
            <div className="bg-[#ffe17c] border-2 border-black rounded-2xl p-8 neo-shadow-8 flex flex-col justify-between">
              <div>
                <span className="inline-block bg-white text-black border-2 border-black px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-6">
                  SOFTWARE ENGINEERS
                </span>
                <h3 className="font-cabinet font-extrabold text-2xl text-black mb-4">
                  Code & Error Debugging
                </h3>
                <p className="text-black text-sm leading-relaxed mb-6">
                  Drag and drop terminal error screenshots or complex algorithm architectures. IntelliBot inspects code blocks, highlights syntax, and outputs optimal fixes.
                </p>
              </div>
              <div className="bg-black text-[#ffe17c] p-3 rounded-xl text-xs font-mono font-bold">
                $ intellibot inspect --syntax=python --trace
              </div>
            </div>

            {/* Card 3: Dark Gray */}
            <div className="bg-[#272727] text-white border-2 border-black rounded-2xl p-8 neo-shadow-4 flex flex-col justify-between">
              <div>
                <span className="inline-block bg-white text-black border-2 border-black px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-6">
                  MULTILINGUAL TEAMS
                </span>
                <h3 className="font-cabinet font-extrabold text-2xl text-white mb-4">
                  Regional Language Voice
                </h3>
                <p className="text-[#b7c6c2] text-sm leading-relaxed mb-6">
                  Conduct voice conversations in Kannada, Hindi, Tamil, Telugu, or Malayalam. Ideal for regional healthcare, educational portals, and rural advisory.
                </p>
              </div>
              <div className="bg-neutral-800 border border-neutral-600 p-3 rounded-xl text-xs font-bold text-[#ffe17c]">
                Active: Web Speech STT & Regional TTS
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 8. TESTIMONIALS */}
      <section id="reviews" className="bg-[#b7c6c2] py-24 px-4 md:px-8 border-b-2 border-black">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="bg-black text-[#ffe17c] border-2 border-black px-3 py-1 text-xs font-bold uppercase rounded-full">
              Verified Reviews
            </span>
            <h2 className="font-cabinet text-4xl md:text-5xl font-black text-black mt-4 tracking-tighter">
              LOVED BY RESEARCHERS & DEVELOPERS
            </h2>
          </div>

          {/* Grid of 3 white cards with asymmetric corner rounding */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Testimonial 1 */}
            <div className="bg-white border-2 border-black p-8 neo-asymmetric-card neo-shadow-4 flex flex-col justify-between">
              <div>
                {/* 5-star rating */}
                <div className="flex items-center gap-1 text-[#ffbc2e] mb-4">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="w-5 h-5 fill-[#ffbc2e]" />
                  ))}
                </div>
                <p className="text-black font-medium text-sm md:text-base leading-relaxed italic mb-6">
                  "The multimodal image understanding blew us away. We tested handwritten calculus formulas and botanical leaf disease photos — it identified the exact condition instantly."
                </p>
              </div>
              <div className="border-t-2 border-black pt-4 flex items-center gap-3">
                <div className="w-10 h-10 bg-black text-[#ffe17c] font-cabinet font-bold flex items-center justify-center rounded-lg border border-black">
                  DR
                </div>
                <div>
                  <div className="font-cabinet font-extrabold text-sm text-black">Dr. Rajesh Rao</div>
                  <div className="text-xs text-neutral-600">Head of CSE AI Lab</div>
                </div>
              </div>
            </div>

            {/* Testimonial 2 */}
            <div className="bg-white border-2 border-black p-8 neo-asymmetric-card neo-shadow-4 flex flex-col justify-between">
              <div>
                {/* 5-star rating */}
                <div className="flex items-center gap-1 text-[#ffbc2e] mb-4">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="w-5 h-5 fill-[#ffbc2e]" />
                  ))}
                </div>
                <p className="text-black font-medium text-sm md:text-base leading-relaxed italic mb-6">
                  "Having genuine Scikit-Learn intent classification combined with Gemini 2.5 Flash makes this suitable for real enterprise use cases rather than a toy demo."
                </p>
              </div>
              <div className="border-t-2 border-black pt-4 flex items-center gap-3">
                <div className="w-10 h-10 bg-[#ffe17c] text-black font-cabinet font-bold flex items-center justify-center rounded-lg border border-black">
                  AK
                </div>
                <div>
                  <div className="font-cabinet font-extrabold text-sm text-black">Ananya Kulkarni</div>
                  <div className="text-xs text-neutral-600">Lead ML Architect</div>
                </div>
              </div>
            </div>

            {/* Testimonial 3 */}
            <div className="bg-white border-2 border-black p-8 neo-asymmetric-card neo-shadow-4 flex flex-col justify-between">
              <div>
                {/* 5-star rating */}
                <div className="flex items-center gap-1 text-[#ffbc2e] mb-4">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="w-5 h-5 fill-[#ffbc2e]" />
                  ))}
                </div>
                <p className="text-black font-medium text-sm md:text-base leading-relaxed italic mb-6">
                  "The Kannada and Hindi language translations with speech recognition are remarkably accurate. Truly impressed with how fast and polished the application feels."
                </p>
              </div>
              <div className="border-t-2 border-black pt-4 flex items-center gap-3">
                <div className="w-10 h-10 bg-[#b7c6c2] text-black font-cabinet font-bold flex items-center justify-center rounded-lg border border-black">
                  VS
                </div>
                <div>
                  <div className="font-cabinet font-extrabold text-sm text-black">Vikram Sundaram</div>
                  <div className="text-xs text-neutral-600">Full-Stack Consultant</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 9. FINAL CTA */}
      <section className="bg-[#ffe17c] py-28 px-4 md:px-8 border-b-2 border-black text-center neo-dot-bg">
        <div className="max-w-4xl mx-auto flex flex-col items-center gap-8">
          <span className="bg-white text-black border-2 border-black px-4 py-1.5 rounded-full text-xs md:text-sm font-bold uppercase tracking-wider neo-shadow-4">
            Zero Cost • Instant Setup
          </span>

          <h2 className="font-cabinet text-5xl md:text-6xl lg:text-7xl font-black text-black tracking-tighter leading-none">
            READY TO EXPERIENCE INTELLIBOT AI?
          </h2>

          <p className="text-black/85 text-lg md:text-xl font-medium max-w-2xl leading-relaxed">
            Test the live chatbot interface now. Upload an image, ask a difficult question, or explore the real-time ML inspector.
          </p>

          <button
            onClick={onLaunchApp}
            className="neo-push-btn text-lg md:text-xl py-4 px-10"
          >
            <span>Launch IntelliBot AI Workspace</span>
            <ArrowRight className="w-6 h-6 ml-3" />
          </button>
        </div>
      </section>

      {/* 10. FOOTER */}
      <footer className="bg-[#171e19] text-[#b7c6c2] py-16 px-4 md:px-8 border-t-2 border-black">
        <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-12 mb-12">
          {/* Col 1: Brand & Bio */}
          <div className="flex flex-col gap-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-[#ffe17c] flex items-center justify-center border border-black rounded">
                <Zap className="w-5 h-5 text-black fill-black" />
              </div>
              <span className="font-cabinet font-extrabold text-xl text-white tracking-tight">
                INTELLIBOT.AI
              </span>
            </div>
            <p className="text-xs text-[#b7c6c2]/80 leading-relaxed font-satoshi">
              An advanced multimodal intelligent chatbot featuring supervised Machine Learning, TF-IDF cosine similarity, and free Google Gemini 2.5 Flash generative AI.
            </p>
          </div>

          {/* Col 2: Product Links */}
          <div className="flex flex-col gap-3 text-sm">
            <span className="font-cabinet font-extrabold text-white text-base tracking-wide">
              CAPABILITIES
            </span>
            <a href="#features" className="hover:text-[#ffe17c] transition-colors">Multimodal Vision</a>
            <a href="#features" className="hover:text-[#ffe17c] transition-colors">Intent Classification</a>
            <a href="#features" className="hover:text-[#ffe17c] transition-colors">TF-IDF Vector Search</a>
            <a href="#features" className="hover:text-[#ffe17c] transition-colors">6-Language Translation</a>
            <a href="#features" className="hover:text-[#ffe17c] transition-colors">Speech Recognition</a>
          </div>

          {/* Col 3: Algorithms & AI */}
          <div className="flex flex-col gap-3 text-sm">
            <span className="font-cabinet font-extrabold text-white text-base tracking-wide">
              TECH STACK
            </span>
            <span className="hover:text-[#ffe17c]">Google Gemini 2.5 Flash</span>
            <span className="hover:text-[#ffe17c]">Scikit-Learn Logistic Regression</span>
            <span className="hover:text-[#ffe17c]">FastAPI & SQLite Database</span>
            <span className="hover:text-[#ffe17c]">React 19 & Tailwind CSS v4</span>
            <span className="hover:text-[#ffe17c]">PyMuPDF Document Chunker</span>
          </div>

          {/* Col 4: Social & Links */}
          <div className="flex flex-col gap-4">
            <span className="font-cabinet font-extrabold text-white text-base tracking-wide">
              COMMUNITY
            </span>
            <p className="text-xs text-[#b7c6c2]/80">
              Built for CSE AI/ML Mini-Project demonstration and academic research.
            </p>
            {/* 10x10 squares in #272727 that turn Yellow/Black on hover */}
            <div className="flex items-center gap-3">
              <a
                href="#features"
                className="w-10 h-10 bg-[#272727] border-2 border-neutral-600 rounded-lg flex items-center justify-center text-white hover:bg-[#ffe17c] hover:text-black hover:border-black transition-colors"
                title="Code"
              >
                <Code2 className="w-5 h-5" />
              </a>
              <a
                href="#how-it-works"
                className="w-10 h-10 bg-[#272727] border-2 border-neutral-600 rounded-lg flex items-center justify-center text-white hover:bg-[#ffe17c] hover:text-black hover:border-black transition-colors"
                title="Architecture"
              >
                <Layers className="w-5 h-5" />
              </a>
              <a
                href="#comparison"
                className="w-10 h-10 bg-[#272727] border-2 border-neutral-600 rounded-lg flex items-center justify-center text-white hover:bg-[#ffe17c] hover:text-black hover:border-black transition-colors"
                title="Global Network"
              >
                <Globe className="w-5 h-5" />
              </a>
              <button
                onClick={onLaunchApp}
                className="w-10 h-10 bg-[#272727] border-2 border-neutral-600 rounded-lg flex items-center justify-center text-white hover:bg-[#ffe17c] hover:text-black hover:border-black transition-colors cursor-pointer"
                title="Launch Chatbot Workspace"
              >
                <Zap className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>

        {/* Bottom copyright line */}
        <div className="max-w-7xl mx-auto pt-8 border-t border-[#272727] flex flex-col sm:flex-row items-center justify-between text-xs text-[#b7c6c2]/60 gap-4">
          <div>
            © {new Date().getFullYear()} IntelliBot AI. Developed with Neo-Brutalist Architecture. All rights reserved.
          </div>
          <div className="flex items-center gap-6">
            <span>Privacy Policy</span>
            <span>Terms of Service</span>
            <span>API Status: Normal</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
