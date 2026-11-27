import React, { useState, useRef, useEffect } from 'react';
import {
  ArrowUp,
  Square,
  Plus,
  Image as ImageIcon,
  FileText,
  Music,
  Globe,
  Mic,
  MicOff,
  X,
  ChevronDown,
  Sparkles,
  Zap,
  Brain
} from 'lucide-react';
import { LANGUAGE_SPEECH_MAP, LANGUAGE_PLACEHOLDERS } from '../services/languages';

const AVAILABLE_MODELS = [
  { id: 'gemini-3.5-flash-lite', name: 'Gemini 3.5 Flash Lite', desc: 'Fast, high-quota & verified active', icon: Zap, provider: 'gemini' },
  { id: 'gemini-flash-lite-latest', name: 'Gemini Flash Lite (Latest)', desc: 'Official latest lightweight model', icon: Zap, provider: 'gemini' },
  { id: 'gemini-3.1-flash-lite-preview', name: 'Gemini 3.1 Flash Lite', desc: 'Ultra-fast preview model', icon: Zap, provider: 'gemini' },
  { id: 'gemini-3-flash-preview', name: 'Gemini 3 Flash Preview', desc: 'Preview model (20 req/day quota)', icon: Brain, provider: 'gemini' },
  { id: 'gpt-4o', name: 'GPT-4o', desc: 'OpenAI flagship reasoning', icon: Sparkles, provider: 'openai' },
  { id: 'gpt-4o-mini', name: 'GPT-4o Mini', desc: 'Fast OpenAI model', icon: Zap, provider: 'openai' },
];

export default function ChatInput({
  onSendMessage,
  onUploadDocument,
  isLoading,
  onStop,
  language = 'en',
  selectedModel = 'gemini-3.5-flash-lite',
  onChangeModel,
  webSearchEnabled,
  onToggleWebSearch,
  onOpenReelAnalyzer,
  onOpenReelTruth,
  placeholder
}) {
  const [text, setText] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [showAttachMenu, setShowAttachMenu] = useState(false);
  const [showModelMenu, setShowModelMenu] = useState(false);
  const [attachedFiles, setAttachedFiles] = useState([]); // array of { file, previewUrl, name, type: 'image' | 'audio' | 'doc' }
  const [attachedDoc, setAttachedDoc] = useState(null);

  const textareaRef = useRef(null);
  const imageInputRef = useRef(null);
  const audioInputRef = useRef(null);
  const docInputRef = useRef(null);
  const recognitionRef = useRef(null);
  const menuRef = useRef(null);
  const modelMenuRef = useRef(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 180)}px`;
    }
  }, [text]);

  // Click outside to close menus
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) {
        setShowAttachMenu(false);
      }
      if (modelMenuRef.current && !modelMenuRef.current.contains(e.target)) {
        setShowModelMenu(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Web Speech API for voice dictation
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = LANGUAGE_SPEECH_MAP[language] || 'en-US';

      recognition.onresult = (event) => {
        let transcript = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          transcript += event.results[i][0].transcript;
        }
        setText(prev => (prev ? `${prev} ${transcript}` : transcript));
      };

      recognition.onerror = () => setIsRecording(false);
      recognition.onend = () => setIsRecording(false);

      recognitionRef.current = recognition;
    }
  }, [language]);

  const toggleRecording = () => {
    if (!recognitionRef.current) {
      alert('Speech recognition is not supported in this browser. Try Google Chrome or Microsoft Edge.');
      return;
    }
    if (isRecording) {
      recognitionRef.current.stop();
      setIsRecording(false);
    } else {
      setIsRecording(true);
      recognitionRef.current.start();
    }
  };

  // Support clipboard pasting of images/audio/files
  const handlePaste = (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;

    const filesToUpload = [];
    for (let i = 0; i < items.length; i++) {
      if (items[i].kind === 'file') {
        const file = items[i].getAsFile();
        if (file) filesToUpload.push(file);
      }
    }
    if (filesToUpload.length > 0) {
      e.preventDefault();
      addIncomingFiles(filesToUpload);
    }
  };

  const addIncomingFiles = (files) => {
    const newItems = [];
    for (const file of Array.from(files)) {
      const isImg = /\.(jpg|jpeg|png|webp)$/i.test(file.name) || file.type.startsWith('image/');
      const isAud = /\.(mp3|wav|m4a|ogg|webm)$/i.test(file.name) || file.type.startsWith('audio/');

      if (isImg) {
        newItems.push({
          file,
          previewUrl: URL.createObjectURL(file),
          name: file.name,
          type: 'image'
        });
      } else if (isAud) {
        newItems.push({
          file,
          previewUrl: URL.createObjectURL(file),
          name: file.name,
          type: 'audio'
        });
      } else {
        // Treat as document
        if (onUploadDocument) {
          setAttachedDoc(file.name);
          onUploadDocument(file);
        }
      }
    }

    if (newItems.length > 0) {
      setAttachedFiles(prev => [...prev, ...newItems]);
    }
    setShowAttachMenu(false);
  };

  const removeAttachedFile = (index) => {
    setAttachedFiles(prev => {
      const updated = [...prev];
      if (updated[index]?.previewUrl) {
        URL.revokeObjectURL(updated[index].previewUrl);
      }
      updated.splice(index, 1);
      return updated;
    });
  };

  const handleDocumentChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setShowAttachMenu(false);
    setAttachedDoc(file.name);
    if (onUploadDocument) {
      await onUploadDocument(file);
    }
    e.target.value = '';
  };

  const handleSubmit = (e) => {
    e?.preventDefault();
    if (isLoading) return;
    if (!text.trim() && attachedFiles.length === 0) return;

    const filesToSend = attachedFiles.map(item => item.file);
    onSendMessage(text.trim(), filesToSend);

    // Reset input state
    setText('');
    setAttachedFiles([]);
    setAttachedDoc(null);
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const activeModelObj = AVAILABLE_MODELS.find(m => m.id === selectedModel) || AVAILABLE_MODELS[0];

  return (
    <div className="w-full pb-safe pt-1 px-2.5 sm:px-6 bg-gradient-to-t from-white via-white/80 to-transparent dark:from-[#212121] dark:via-[#212121]/80 dark:to-transparent font-body select-none">
      <div className="max-w-3xl mx-auto flex flex-col">
        {/* Model Selector Bar above composer */}
        <div className="flex items-center justify-between mb-1.5 sm:mb-2 px-1">
          <div className="relative" ref={modelMenuRef}>
            <button
              type="button"
              onClick={() => setShowModelMenu(!showModelMenu)}
              className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-xl bg-neutral-100 hover:bg-neutral-200 dark:bg-neutral-800/80 dark:hover:bg-neutral-700/80 border border-neutral-200 dark:border-neutral-700 text-xs font-semibold text-neutral-800 dark:text-neutral-200 transition-colors shadow-xs cursor-pointer"
            >
              <activeModelObj.icon className="w-3.5 h-3.5 text-emerald-500" />
              <span>{activeModelObj.name}</span>
              <ChevronDown className="w-3 h-3 text-neutral-400" />
            </button>

            {showModelMenu && (
              <div className="absolute bottom-8 left-0 w-[min(16rem,calc(100vw-1.5rem))] p-1.5 rounded-2xl bg-white dark:bg-[#1e1e1e] border border-neutral-200 dark:border-neutral-700 shadow-2xl z-50 flex flex-col space-y-1 text-xs">
                <div className="px-2.5 py-1 text-[10px] font-bold text-neutral-400 uppercase tracking-wider">
                  Select AI Reasoning Engine
                </div>
                {AVAILABLE_MODELS.map(m => {
                  const Icon = m.icon;
                  const isSelected = m.id === selectedModel;
                  return (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => {
                        onChangeModel && onChangeModel(m.id);
                        setShowModelMenu(false);
                      }}
                      className={`flex items-start space-x-2.5 p-2 rounded-xl text-left transition-colors cursor-pointer ${
                        isSelected
                          ? 'bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-500/30 text-emerald-600 dark:text-emerald-400 font-semibold'
                          : 'hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-800 dark:text-neutral-200'
                      }`}
                    >
                      <Icon className="w-4 h-4 mt-0.5 shrink-0 text-emerald-500" />
                      <div className="flex-1 min-w-0">
                        <div className="font-medium flex items-center justify-between">
                          <span>{m.name}</span>
                          <span className="text-[9px] uppercase px-1 rounded bg-neutral-200 dark:bg-neutral-700 text-neutral-500 font-mono">
                            {m.provider}
                          </span>
                        </div>
                        <div className="text-[10px] text-neutral-400 truncate">{m.desc}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          <div className="text-[11px] text-neutral-400 font-medium">
            {language !== 'en' && <span className="mr-2">Language: <strong>{language.toUpperCase()}</strong></span>}
          </div>
        </div>

        {/* Pre-send File Attachment Preview Bar */}
        {(attachedFiles.length > 0 || attachedDoc) && (
          <div className="flex flex-wrap items-center gap-2 mb-2 p-2 rounded-2xl bg-neutral-100 dark:bg-[#2f2f2f] border border-neutral-200 dark:border-neutral-700">
            {attachedFiles.map((item, idx) => (
              <div key={idx} className="relative group rounded-xl overflow-hidden border border-neutral-300 dark:border-neutral-600 bg-black/10">
                {item.type === 'image' ? (
                  <img
                    src={item.previewUrl}
                    alt={item.name}
                    className="h-14 w-14 object-cover"
                  />
                ) : (
                  <div className="h-14 px-3 flex items-center space-x-1.5 bg-neutral-200 dark:bg-neutral-800">
                    <Music className="w-4 h-4 text-emerald-500" />
                    <span className="text-xs truncate max-w-[100px]">{item.name}</span>
                  </div>
                )}
                <button
                  type="button"
                  onClick={() => removeAttachedFile(idx)}
                  className="absolute top-1 right-1 p-0.5 rounded-full bg-black/70 text-white hover:bg-rose-500 transition-colors cursor-pointer"
                  title="Remove file"
                >
                  <X className="w-3 h-3" />
                </button>
              </div>
            ))}

            {attachedDoc && (
              <div className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-white dark:bg-neutral-800 border border-neutral-300 dark:border-neutral-600 text-xs font-medium">
                <FileText className="w-3.5 h-3.5 text-blue-500" />
                <span className="max-w-[140px] truncate">{attachedDoc}</span>
                <button
                  type="button"
                  onClick={() => setAttachedDoc(null)}
                  className="p-0.5 text-neutral-400 hover:text-rose-500 cursor-pointer"
                >
                  <X className="w-3 h-3" />
                </button>
              </div>
            )}
          </div>
        )}

        {/* Live speech recording indicator banner */}
        {isRecording && (
          <div className="flex items-center space-x-2 px-3 py-1 mb-2 rounded-full bg-rose-500/10 border border-rose-500/30 text-rose-500 text-xs font-medium w-fit mx-auto animate-pulse">
            <span className="w-2 h-2 rounded-full bg-rose-500 animate-ping" />
            <span>Listening... Speak in English, Kannada, Hindi or your chosen language</span>
          </div>
        )}

        {/* Floating Input Container (ChatGPT Style) */}
        <div
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setIsDragging(false);
            if (e.dataTransfer.files?.length > 0) {
              addIncomingFiles(e.dataTransfer.files);
            }
          }}
          className={`relative flex flex-col bg-neutral-100 dark:bg-[#2f2f2f] rounded-3xl border transition-all shadow-sm ${
            isDragging
              ? 'border-emerald-500 ring-2 ring-emerald-500/30 bg-emerald-50/10'
              : 'border-neutral-200 dark:border-neutral-700/80 focus-within:border-neutral-400 dark:focus-within:border-neutral-500'
          }`}
        >
          {/* Text Area */}
          <textarea
            ref={textareaRef}
            rows={1}
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={handleKeyDown}
            onPaste={handlePaste}
            placeholder={placeholder || (attachedFiles.length > 0 ? "Ask a question about the attached media/audio..." : (LANGUAGE_PLACEHOLDERS[language] || "Message NOVA AI..."))}
            className="w-full pt-3 sm:pt-3.5 pb-2 sm:pb-2.5 px-3.5 sm:px-4 bg-transparent resize-none text-[15px] sm:text-sm text-neutral-900 dark:text-neutral-100 placeholder-neutral-400 dark:placeholder-neutral-500 focus:outline-none max-h-40 sm:max-h-48 leading-relaxed font-body"
          />

          {/* Bottom Action Controls */}
          <div className="flex items-center justify-between px-3 py-2 text-neutral-500 dark:text-neutral-400">
            {/* Left Tools: Attachment (+) + Web Search + Voice */}
            <div className="flex items-center space-x-1.5 relative" ref={menuRef}>
              {/* Attachment Popup Trigger Button */}
              <button
                type="button"
                onClick={() => setShowAttachMenu(!showAttachMenu)}
                className="p-2 sm:p-1.5 min-h-[36px] min-w-[36px] sm:min-h-0 sm:min-w-0 flex items-center justify-center rounded-full hover:bg-neutral-200 dark:hover:bg-neutral-700 text-neutral-600 dark:text-neutral-300 transition-colors cursor-pointer"
                title="Attach Images, Documents, or Audio"
                aria-label="Open attachments menu"
              >
                <Plus className="w-4 h-4" />
              </button>

              {/* Attachment Dropdown Menu */}
              {showAttachMenu && (
                <div className="absolute bottom-11 left-0 w-[min(15rem,calc(100vw-2rem))] p-1.5 rounded-2xl bg-white dark:bg-[#1e1e1e] border border-neutral-200 dark:border-neutral-700 shadow-xl z-50 flex flex-col space-y-0.5 text-xs">
                  {/* Image Option */}
                  <button
                    type="button"
                    onClick={() => imageInputRef.current?.click()}
                    className="flex items-center space-x-2.5 p-2 rounded-xl hover:bg-neutral-100 dark:hover:bg-neutral-800 text-left text-neutral-800 dark:text-neutral-200 transition-colors cursor-pointer"
                  >
                    <ImageIcon className="w-4 h-4 text-emerald-500" />
                    <div>
                      <div className="font-medium">Attach Images</div>
                      <div className="text-[10px] text-neutral-400">JPG, PNG, WEBP (Photos, Charts)</div>
                    </div>
                  </button>

                  {/* Audio Option */}
                  <button
                    type="button"
                    onClick={() => audioInputRef.current?.click()}
                    className="flex items-center space-x-2.5 p-2 rounded-xl hover:bg-neutral-100 dark:hover:bg-neutral-800 text-left text-neutral-800 dark:text-neutral-200 transition-colors cursor-pointer"
                  >
                    <Music className="w-4 h-4 text-purple-500" />
                    <div>
                      <div className="font-medium">Attach Audio Recording</div>
                      <div className="text-[10px] text-neutral-400">MP3, WAV, M4A, OGG</div>
                    </div>
                  </button>

                  {/* Document Option */}
                  <button
                    type="button"
                    onClick={() => docInputRef.current?.click()}
                    className="flex items-center space-x-2.5 p-2 rounded-xl hover:bg-neutral-100 dark:hover:bg-neutral-800 text-left text-neutral-800 dark:text-neutral-200 transition-colors cursor-pointer"
                  >
                    <FileText className="w-4 h-4 text-blue-500" />
                    <div>
                      <div className="font-medium">Attach Document</div>
                      <div className="text-[10px] text-neutral-400">PDF, DOCX, PPTX, XLSX, CSV, Code</div>
                    </div>
                  </button>

                  {/* Instagram Reel Analyzer Option */}
                  <button
                    type="button"
                    onClick={() => {
                      setShowAttachMenu(false);
                      onOpenReelAnalyzer && onOpenReelAnalyzer();
                    }}
                    className="flex items-center space-x-2.5 p-2 rounded-xl hover:bg-neutral-100 dark:hover:bg-neutral-800 text-left text-neutral-800 dark:text-neutral-200 transition-colors cursor-pointer border-t border-neutral-100 dark:border-neutral-800 mt-0.5 pt-1.5"
                  >
                    <div className="w-4 h-4 rounded-md bg-gradient-to-tr from-[#f09433] via-[#dc2743] to-[#bc1888] flex items-center justify-center text-white shrink-0">
                      <svg className="w-2.5 h-2.5 fill-current" viewBox="0 0 24 24">
                        <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
                      </svg>
                    </div>
                    <div>
                      <div className="font-medium">Instagram Reel Analyzer</div>
                      <div className="text-[10px] text-neutral-400">Fake news & deepfake detector</div>
                    </div>
                  </button>

                </div>
              )}

              {/* Hidden File Inputs */}
              <input
                ref={imageInputRef}
                type="file"
                multiple
                accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                onChange={(e) => {
                  if (e.target.files && e.target.files.length > 0) {
                    addIncomingFiles(e.target.files);
                  }
                  e.target.value = '';
                }}
                className="hidden"
              />

              <input
                ref={audioInputRef}
                type="file"
                accept=".mp3,.wav,.m4a,.ogg,.webm,audio/*"
                onChange={(e) => {
                  if (e.target.files && e.target.files.length > 0) {
                    addIncomingFiles(e.target.files);
                  }
                  e.target.value = '';
                }}
                className="hidden"
              />

              <input
                ref={docInputRef}
                type="file"
                accept=".pdf,.docx,.doc,.pptx,.ppt,.xlsx,.xls,.csv,.txt,.md,.json,.xml,.html,.py,.js,.ts"
                onChange={handleDocumentChange}
                className="hidden"
              />

              {/* Web Search Toggle Pill */}
              {onToggleWebSearch && (
                <button
                  type="button"
                  onClick={onToggleWebSearch}
                  className={`flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold transition-colors cursor-pointer ${
                    webSearchEnabled
                      ? 'bg-blue-500/15 text-blue-600 dark:text-blue-400 border border-blue-500/30'
                      : 'hover:bg-neutral-200 dark:hover:bg-neutral-700 text-neutral-500'
                  }`}
                  title={webSearchEnabled ? 'Live Web Search is active' : 'Click to enable live Google Search grounding'}
                >
                  <Globe className="w-3.5 h-3.5" />
                  <span className="text-[11px]">Search</span>
                </button>
              )}

              {/* Microphone Voice Button */}
              <button
                type="button"
                onClick={toggleRecording}
                className={`p-2 sm:p-1.5 min-h-[36px] min-w-[36px] sm:min-h-0 sm:min-w-0 flex items-center justify-center rounded-full transition-colors cursor-pointer ${
                  isRecording
                    ? 'text-rose-500 bg-rose-500/20'
                    : 'hover:bg-neutral-200 dark:hover:bg-neutral-700 text-neutral-500 dark:text-neutral-400'
                }`}
                title={isRecording ? 'Stop voice recording' : 'Voice dictation (speech-to-text)'}
                aria-label="Voice dictation"
              >
                {isRecording ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
              </button>
            </div>

            {/* Right: Send / Stop Button */}
            <div>
              {isLoading ? (
                <button
                  type="button"
                  onClick={onStop}
                  className="w-9 h-9 sm:w-8 sm:h-8 rounded-full bg-neutral-900 dark:bg-white text-white dark:text-black flex items-center justify-center hover:opacity-85 transition-opacity cursor-pointer shadow-xs"
                  title="Stop generating"
                  aria-label="Stop generating"
                >
                  <Square className="w-3.5 h-3.5 fill-current" />
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleSubmit}
                  disabled={!text.trim() && attachedFiles.length === 0}
                  className={`w-9 h-9 sm:w-8 sm:h-8 rounded-full flex items-center justify-center transition-all cursor-pointer shadow-xs ${
                    text.trim() || attachedFiles.length > 0
                      ? 'bg-neutral-900 dark:bg-white text-white dark:text-black hover:opacity-85 active:scale-95'
                      : 'bg-neutral-300 dark:bg-neutral-700 text-neutral-400 dark:text-neutral-500 cursor-not-allowed'
                  }`}
                  title="Send message"
                >
                  <ArrowUp className="w-4 h-4 stroke-[2.5]" />
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Disclaimer Note */}
        <p className="text-center text-[11px] text-neutral-400 dark:text-neutral-500 mt-2">
          NOVA AI can make mistakes. Verify critical facts, documents, and web sources.
        </p>
      </div>
    </div>
  );
}
