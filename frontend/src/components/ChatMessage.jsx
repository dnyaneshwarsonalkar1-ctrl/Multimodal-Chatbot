import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  Sparkles,
  User,
  Copy,
  Check,
  Volume2,
  VolumeX,
  RotateCw,
  ThumbsUp,
  ThumbsDown,
  Globe,
  ExternalLink,
  Edit3,
  Music,
  Cpu
} from 'lucide-react';
import { submitFeedback } from '../services/api';
import { LANGUAGE_SPEECH_MAP } from '../services/languages';

export default function ChatMessage({
  message,
  onRegenerate,
  onEditUserMessage,
  onInspectDetails,
  onOpenImage,
  language = 'en'
}) {
  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [feedback, setFeedback] = useState(message.feedback || null);
  const [isEditing, setIsEditing] = useState(false);
  const [editText, setEditText] = useState(message.content || '');

  const isUser = message.role === 'user';
  const attachments = message.attachments || [];

  // Parse citations if present
  let citations = [];
  try {
    if (message.citations) {
      citations = typeof message.citations === 'string' ? JSON.parse(message.citations) : message.citations;
    }
  } catch (e) {
    citations = [];
  }

  // Copy message text
  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Text-to-Speech (Web Speech API)
  const handleTTS = () => {
    if (!('speechSynthesis' in window)) {
      alert('Speech synthesis is not supported in this browser.');
      return;
    }

    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }

    window.speechSynthesis.cancel();

    const cleanSpeechText = message.content
      .replace(/```[\s\S]*?```/g, 'Code snippet omitted.')
      .replace(/`([^`]+)`/g, '$1')
      .replace(/[#*_~>]/g, '')
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
      .trim();

    const utterance = new SpeechSynthesisUtterance(cleanSpeechText);
    utterance.lang = LANGUAGE_SPEECH_MAP[language] || 'en-US';
    utterance.rate = 1.0;
    utterance.pitch = 1.0;

    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);

    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  // Feedback handler (Thumbs up / down)
  const handleFeedback = async (type) => {
    const newFeedback = feedback === type ? null : type;
    setFeedback(newFeedback);
    if (message.id && !message.id.startsWith('temp_')) {
      try {
        await submitFeedback(message.id, newFeedback || 'none');
      } catch (e) {
        console.warn('Feedback submission failed:', e);
      }
    }
  };

  const handleSaveEdit = () => {
    if (editText.trim() && onEditUserMessage) {
      onEditUserMessage(editText.trim());
      setIsEditing(false);
    }
  };

  // Custom Code block renderer with syntax copying
  const CodeBlock = ({ node, inline, className, children, ...props }) => {
    const [codeCopied, setCodeCopied] = useState(false);
    const match = /language-(\w+)/.exec(className || '');
    const codeString = String(children).replace(/\n$/, '');

    const copyCode = () => {
      navigator.clipboard.writeText(codeString);
      setCodeCopied(true);
      setTimeout(() => setCodeCopied(false), 2000);
    };

    if (!inline && (match || codeString.includes('\n'))) {
      const languageName = match ? match[1] : 'code';
      return (
        <div className="relative my-3.5 rounded-xl overflow-hidden border border-neutral-300 dark:border-neutral-700 bg-neutral-900 text-left shadow-xs">
          <div className="flex items-center justify-between px-3.5 py-1.5 bg-neutral-950/80 border-b border-neutral-800 text-xs text-neutral-400">
            <span className="font-mono text-[11px] font-medium uppercase text-emerald-400">{languageName}</span>
            <button
              onClick={copyCode}
              className="flex items-center space-x-1 hover:text-white transition-colors cursor-pointer"
            >
              {codeCopied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              <span className="text-[11px]">{codeCopied ? 'Copied' : 'Copy code'}</span>
            </button>
          </div>
          <pre className="p-3.5 overflow-x-auto text-xs text-neutral-200 font-mono leading-relaxed">
            <code>{children}</code>
          </pre>
        </div>
      );
    }

    return (
      <code className="px-1.5 py-0.5 rounded bg-neutral-200 dark:bg-neutral-800 text-emerald-600 dark:text-emerald-400 font-mono text-[12px] font-medium" {...props}>
        {children}
      </code>
    );
  };

  // USER MESSAGE (ChatGPT-style right alignment with edit capability)
  if (isUser) {
    return (
      <div className="py-3 px-3 sm:py-4 sm:px-6 w-full font-body group overflow-x-hidden">
        <div className="max-w-3xl mx-auto flex justify-end">
          <div className="max-w-[90%] sm:max-w-[75%] flex flex-col items-end min-w-0">
            <div className="bg-neutral-100 dark:bg-[#2f2f2f] text-neutral-900 dark:text-neutral-100 rounded-2xl sm:rounded-3xl rounded-br-sm px-3.5 sm:px-4 py-2.5 shadow-xs text-sm leading-relaxed text-left break-words max-w-full">
              {/* Attached Images or Audio */}
              {attachments.length > 0 && (
                <div className="flex flex-wrap gap-2 mb-2 justify-end">
                  {attachments.map((att) => {
                    const isAudio = (att.mime_type && att.mime_type.startsWith('audio/')) || /\.(mp3|wav|m4a|ogg|webm)$/i.test(att.filename);
                    if (isAudio) {
                      return (
                        <div key={att.id || att.storage_path} className="flex flex-col p-2 rounded-xl bg-neutral-200 dark:bg-neutral-800">
                          <div className="flex items-center space-x-1.5 text-xs font-medium mb-1">
                            <Music className="w-3.5 h-3.5 text-purple-500" />
                            <span className="truncate max-w-[160px]">{att.filename}</span>
                          </div>
                          <audio controls className="h-8 max-w-[220px]">
                            <source src={att.url || att.storage_path} type={att.mime_type || "audio/mpeg"} />
                            Your browser does not support audio.
                          </audio>
                        </div>
                      );
                    }
                    return (
                      <div
                        key={att.id || att.storage_path}
                        onClick={() => onOpenImage && onOpenImage(att.url || att.storage_path, att.filename)}
                        className="relative rounded-xl overflow-hidden border border-neutral-300 dark:border-neutral-700 max-w-[180px] bg-black/20 cursor-pointer hover:opacity-90 transition-opacity"
                      >
                        <img
                          src={att.url || att.storage_path}
                          alt={att.filename}
                          className="h-28 w-full object-cover"
                        />
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Message text or Edit Form */}
              {isEditing ? (
                <div className="w-full flex flex-col space-y-2">
                  <textarea
                    value={editText}
                    onChange={(e) => setEditText(e.target.value)}
                    className="w-full p-2 text-sm bg-white dark:bg-neutral-800 border border-neutral-300 dark:border-neutral-600 rounded-xl focus:outline-none"
                    rows={3}
                  />
                  <div className="flex justify-end space-x-2">
                    <button
                      onClick={() => setIsEditing(false)}
                      className="px-2.5 py-1 text-xs rounded-lg text-neutral-500 hover:bg-neutral-200 dark:hover:bg-neutral-700 cursor-pointer"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={handleSaveEdit}
                      className="px-3 py-1 text-xs rounded-lg bg-emerald-500 text-white font-medium hover:bg-emerald-600 cursor-pointer"
                    >
                      Save & Resubmit
                    </button>
                  </div>
                </div>
              ) : (
                <div className="whitespace-pre-wrap">{message.content}</div>
              )}
            </div>

            {/* User Edit Trigger on hover / mobile */}
            {!isEditing && onEditUserMessage && (
              <button
                onClick={() => setIsEditing(true)}
                className="opacity-70 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-200 mt-1 mr-1.5 p-1.5 text-xs flex items-center space-x-1 cursor-pointer"
                title="Edit message"
              >
                <Edit3 className="w-3 h-3" />
                <span className="text-[10px]">Edit</span>
              </button>
            )}
          </div>
        </div>
      </div>
    );
  }

  // AI MESSAGE (ChatGPT-style clean full block with streaming cursor support)
  return (
    <div className="py-3 px-3 sm:py-4 sm:px-6 w-full font-body bg-transparent overflow-x-hidden">
      <div className="max-w-3xl mx-auto flex items-start space-x-2.5 sm:space-x-3.5">
        {/* NOVA AI Avatar */}
        <div className="w-7 h-7 rounded-lg bg-emerald-500 text-white flex items-center justify-center shrink-0 mt-0.5 shadow-xs">
          <Sparkles className="w-4 h-4 fill-white" />
        </div>

        {/* AI Content Area */}
        <div className="flex-1 min-w-0">
          <div className="text-sm text-neutral-800 dark:text-neutral-200 leading-relaxed">
            {/* Markdown Body */}
            <div className={`prose prose-neutral dark:prose-invert max-w-none text-sm leading-relaxed ${message.isStreaming ? 'streaming-cursor' : ''}`}>
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  code: CodeBlock,
                  p: ({ children }) => <p className="mb-3 last:mb-0">{children}</p>,
                  ul: ({ children }) => <ul className="list-disc pl-5 my-2 space-y-1">{children}</ul>,
                  ol: ({ children }) => <ol className="list-decimal pl-5 my-2 space-y-1">{children}</ol>,
                  li: ({ children }) => <li className="my-0.5">{children}</li>,
                  h1: ({ children }) => <h1 className="font-display text-lg font-bold my-3 text-neutral-900 dark:text-white">{children}</h1>,
                  h2: ({ children }) => <h2 className="font-display text-base font-bold my-2.5 text-neutral-900 dark:text-white">{children}</h2>,
                  h3: ({ children }) => <h3 className="font-display text-sm font-semibold my-2 text-neutral-900 dark:text-white">{children}</h3>,
                  blockquote: ({ children }) => (
                    <blockquote className="border-l-2 border-emerald-500 pl-3 my-2 text-neutral-600 dark:text-neutral-400 italic">
                      {children}
                    </blockquote>
                  ),
                  table: ({ children }) => (
                    <div className="overflow-x-auto my-3">
                      <table className="w-full text-xs text-left border border-neutral-300 dark:border-neutral-700">
                        {children}
                      </table>
                    </div>
                  ),
                  th: ({ children }) => (
                    <th className="p-2 border-b border-neutral-300 dark:border-neutral-700 bg-neutral-100 dark:bg-neutral-800 font-semibold">
                      {children}
                    </th>
                  ),
                  td: ({ children }) => (
                    <td className="p-2 border-b border-neutral-200 dark:border-neutral-800">
                      {children}
                    </td>
                  )
                }}
              >
                {message.content}
              </ReactMarkdown>
            </div>

            {/* Clickable Web Search Sources Chips (if present) */}
            {citations.length > 0 && (
              <div className="mt-3.5 pt-2.5 border-t border-neutral-200 dark:border-neutral-800 space-y-1.5">
                <span className="text-[11px] font-semibold text-neutral-500 flex items-center gap-1">
                  <Globe className="w-3 h-3 text-blue-500" /> Grounded Web Sources:
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {citations.map((cite, i) => (
                    <a
                      key={i}
                      href={cite.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-lg bg-neutral-100 dark:bg-[#2a2a2a] hover:bg-neutral-200 dark:hover:bg-[#333333] border border-neutral-200 dark:border-neutral-700 text-[11px] text-neutral-700 dark:text-neutral-300 transition-colors"
                      title={cite.snippet || cite.title}
                    >
                      <span className="truncate max-w-[180px] font-medium">{cite.title}</span>
                      <ExternalLink className="w-2.5 h-2.5 text-neutral-400" />
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* Action Bar: Model Attribution, Copy, TTS, Regenerate, Thumbs Feedback */}
            {!message.isStreaming && (
              <div className="flex items-center justify-between mt-3 text-neutral-400 text-xs">
                <div className="flex items-center space-x-1.5">
                  {/* Copy Button */}
                  <button
                    onClick={handleCopy}
                    className="p-1 rounded-md hover:text-neutral-800 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer"
                    title="Copy text"
                  >
                    {copied ? <Check className="w-3.5 h-3.5 text-emerald-500" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>

                  {/* Read aloud (TTS) */}
                  <button
                    onClick={handleTTS}
                    className={`p-1 rounded-md hover:text-neutral-800 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer ${speaking ? 'text-emerald-500' : ''}`}
                    title={speaking ? 'Stop speech' : 'Read aloud'}
                  >
                    {speaking ? <VolumeX className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5" />}
                  </button>

                  {/* Thumbs Up */}
                  <button
                    onClick={() => handleFeedback('like')}
                    className={`p-1 rounded-md hover:text-neutral-800 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer ${feedback === 'like' ? 'text-emerald-500' : ''}`}
                    title="Good response"
                  >
                    <ThumbsUp className="w-3.5 h-3.5" />
                  </button>

                  {/* Thumbs Down */}
                  <button
                    onClick={() => handleFeedback('dislike')}
                    className={`p-1 rounded-md hover:text-neutral-800 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer ${feedback === 'dislike' ? 'text-rose-500' : ''}`}
                    title="Bad response"
                  >
                    <ThumbsDown className="w-3.5 h-3.5" />
                  </button>

                  {/* Regenerate Response */}
                  {onRegenerate && (
                    <button
                      onClick={onRegenerate}
                      className="p-1 rounded-md hover:text-neutral-800 dark:hover:text-neutral-200 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer"
                      title="Regenerate with current model"
                    >
                      <RotateCw className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>

                {/* Model Attribution Badge */}
                {message.model_used && (
                  <div className="flex items-center space-x-1 text-[10px] text-neutral-400 dark:text-neutral-500 font-mono">
                    <Cpu className="w-3 h-3 text-neutral-400" />
                    <span className="truncate max-w-[200px]">{message.model_used}</span>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
