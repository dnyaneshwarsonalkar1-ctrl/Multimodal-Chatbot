import React, { useState } from 'react';
import { X, Settings, Moon, Sun, Shield, Trash2, Download, Sliders, Cpu, FileText, Printer } from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../services/languages';

export default function SettingsModal({
  isOpen, onClose, isDark, onToggleTheme, language, onChangeLanguage,
  mode, onChangeMode, webSearchEnabled, onToggleWebSearch,
  selectedModel, onChangeModel,
  onClearAllConversations, conversations = []
}) {
  const [activeTab, setActiveTab] = useState('general');
  if (!isOpen) return null;

  const handleExportJSON = () => {
    const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(conversations, null, 2));
    const anchor = document.createElement('a');
    anchor.href = dataStr;
    anchor.download = `nova_ai_conversations_${new Date().toISOString().slice(0, 10)}.json`;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
  };

  const handleExportTXT = () => {
    let fullText = "NOVA AI — CONVERSATION EXPORT\n" + "=".repeat(50) + "\n\n";
    conversations.forEach((conv, i) => {
      fullText += `[Conversation ${i + 1}]: ${conv.title || 'Untitled'}\n`;
      fullText += `Date: ${conv.created_at || 'N/A'}\n`;
      fullText += "-".repeat(40) + "\n\n";
      if (conv.messages) {
        conv.messages.forEach(m => {
          fullText += `${m.role.toUpperCase()}: ${m.content}\n\n`;
        });
      }
      fullText += "\n" + "=".repeat(50) + "\n\n";
    });

    const dataStr = 'data:text/plain;charset=utf-8,' + encodeURIComponent(fullText);
    const anchor = document.createElement('a');
    anchor.href = dataStr;
    anchor.download = `nova_ai_export_${new Date().toISOString().slice(0, 10)}.txt`;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
  };

  const handlePrintPDF = () => {
    window.print();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-2 sm:p-4 bg-black/60 backdrop-blur-xs animate-fade-in font-body">
      <div className="relative w-full max-w-2xl bg-white dark:bg-[#1e1e1e] border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[92dvh] sm:max-h-[85vh]">
        <div className="flex items-center justify-between px-4 sm:px-6 py-3.5 sm:py-4 border-b border-neutral-200 dark:border-neutral-700">
          <div className="flex items-center space-x-2.5">
            <Settings className="w-5 h-5 text-emerald-500" />
            <h2 className="font-display font-semibold text-sm sm:text-base">Settings & Preferences</h2>
          </div>
          <button onClick={onClose} className="p-2 text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-200 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800 cursor-pointer" aria-label="Close settings">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="flex-1 flex flex-col sm:flex-row overflow-hidden">
          {/* Navigation Sidebar (horizontal scroll on mobile, vertical on sm+) */}
          <div className="w-full sm:w-48 p-2 sm:p-3 border-b sm:border-b-0 sm:border-r border-neutral-200 dark:border-neutral-700 flex sm:flex-col gap-1 bg-neutral-50 dark:bg-[#171717] shrink-0 overflow-x-auto">
            <button
              onClick={() => setActiveTab('general')}
              className={`flex items-center space-x-2 px-3 py-2 rounded-xl text-xs text-left cursor-pointer ${
                activeTab === 'general' ? 'bg-white dark:bg-[#2a2a2a] shadow-xs font-semibold text-emerald-600 dark:text-emerald-400' : 'text-neutral-600 dark:text-neutral-400'
              }`}
            >
              <Sliders className="w-4 h-4" />
              <span>General</span>
            </button>
            <button
              onClick={() => setActiveTab('ai')}
              className={`flex items-center space-x-2 px-3 py-2 rounded-xl text-xs text-left cursor-pointer ${
                activeTab === 'ai' ? 'bg-white dark:bg-[#2a2a2a] shadow-xs font-semibold text-emerald-600 dark:text-emerald-400' : 'text-neutral-600 dark:text-neutral-400'
              }`}
            >
              <Cpu className="w-4 h-4" />
              <span>AI Providers</span>
            </button>
            <button
              onClick={() => setActiveTab('data')}
              className={`flex items-center space-x-2 px-3 py-2 rounded-xl text-xs text-left cursor-pointer ${
                activeTab === 'data' ? 'bg-white dark:bg-[#2a2a2a] shadow-xs font-semibold text-emerald-600 dark:text-emerald-400' : 'text-neutral-600 dark:text-neutral-400'
              }`}
            >
              <Shield className="w-4 h-4" />
              <span>Data & Privacy</span>
            </button>
          </div>

          {/* Tab Content */}
          <div className="flex-1 p-4 sm:p-6 overflow-y-auto space-y-5 sm:space-y-6">
            {activeTab === 'general' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between pb-4 border-b border-neutral-200 dark:border-neutral-800">
                  <div>
                    <h3 className="text-sm font-medium">Appearance Theme</h3>
                    <p className="text-xs text-neutral-500">Switch between dark and light ChatGPT theme</p>
                  </div>
                  <button onClick={onToggleTheme} className="flex items-center space-x-2 px-3 py-1.5 rounded-xl border border-neutral-300 dark:border-neutral-700 text-xs cursor-pointer">
                    {isDark ? <Moon className="w-4 h-4 text-emerald-400" /> : <Sun className="w-4 h-4 text-amber-500" />}
                    <span>{isDark ? 'Dark Theme' : 'Light Theme'}</span>
                  </button>
                </div>

                <div className="flex items-center justify-between pb-4 border-b border-neutral-200 dark:border-neutral-800">
                  <div>
                    <h3 className="text-sm font-medium">Primary Language</h3>
                    <p className="text-xs text-neutral-500">Choose response & recognition language</p>
                  </div>
                  <select
                    value={language}
                    onChange={e => onChangeLanguage(e.target.value)}
                    className="px-3 py-1.5 rounded-xl border border-neutral-300 dark:border-neutral-700 bg-white dark:bg-neutral-800 text-xs cursor-pointer"
                  >
                    <optgroup label="Indian Regional Languages">
                      {SUPPORTED_LANGUAGES.filter(l => l.region === 'India').map(l => (
                        <option key={l.code} value={l.code}>{l.flag} {l.native} — {l.name}</option>
                      ))}
                    </optgroup>
                    <optgroup label="Global Languages">
                      {SUPPORTED_LANGUAGES.filter(l => l.region !== 'India').map(l => (
                        <option key={l.code} value={l.code}>{l.flag} {l.native} — {l.name}</option>
                      ))}
                    </optgroup>
                  </select>
                </div>

                <div className="pb-4 border-b border-neutral-200 dark:border-neutral-800 space-y-2">
                  <h3 className="text-sm font-medium">Response Reasoning Mode</h3>
                  <div className="grid grid-cols-4 gap-2">
                    {[
                      { id: 'concise', title: 'Concise', desc: 'Direct answers' },
                      { id: 'detailed', title: 'Detailed', desc: 'Comprehensive' },
                      { id: 'tutor', title: 'Tutor', desc: 'Step-by-step' },
                      { id: 'coder', title: 'Code', desc: 'Architecture' }
                    ].map(s => (
                      <button
                        key={s.id}
                        onClick={() => onChangeMode(s.id)}
                        className={`p-2 rounded-xl border text-left cursor-pointer transition-colors ${
                          mode === s.id
                            ? 'border-emerald-500 bg-emerald-50/20 text-emerald-600 dark:text-emerald-400 font-semibold'
                            : 'border-neutral-200 dark:border-neutral-700'
                        }`}
                      >
                        <div className="text-xs">{s.title}</div>
                        <div className="text-[10px] text-neutral-500">{s.desc}</div>
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-sm font-medium">Google Search Grounding</h3>
                    <p className="text-xs text-neutral-500">Gemini searches live web for current facts & citations</p>
                  </div>
                  <button
                    onClick={onToggleWebSearch}
                    className={`w-11 h-6 flex items-center rounded-full p-1 transition-colors cursor-pointer ${
                      webSearchEnabled ? 'bg-emerald-500' : 'bg-neutral-300 dark:bg-neutral-700'
                    }`}
                  >
                    <span className={`bg-white w-4 h-4 rounded-full transform transition-transform ${webSearchEnabled ? 'translate-x-5' : ''}`} />
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'ai' && (
              <div className="space-y-4 text-xs">
                <div className="p-3.5 rounded-xl bg-neutral-50 dark:bg-neutral-800/60 border border-neutral-200 dark:border-neutral-700">
                  <div className="font-semibold text-sm mb-1 text-emerald-500 flex items-center space-x-1.5">
                    <Cpu className="w-4 h-4" />
                    <span>Multi-Provider AI Architecture</span>
                  </div>
                  <p className="text-neutral-600 dark:text-neutral-400 leading-relaxed">
                    NOVA AI natively supports dual AI engines: <strong>Google Gemini</strong> (Primary: 2.5 Flash & 2.5 Pro) and <strong>OpenAI</strong> (Secondary: GPT-4o & GPT-4o Mini). You can switch models directly in the chat composer.
                  </p>
                </div>

                <div className="space-y-2">
                  <h4 className="font-medium text-sm">Active Provider Keys & Configuration:</h4>
                  <ul className="space-y-1.5 text-neutral-600 dark:text-neutral-300 list-disc pl-4">
                    <li>
                      <strong>Google Gemini API</strong>: Configured via <code>GEMINI_API_KEY</code> in <code>backend/.env</code>.
                    </li>
                    <li>
                      <strong>OpenAI API</strong>: Configured via <code>OPENAI_API_KEY</code> in <code>backend/.env</code>.
                    </li>
                    <li>
                      <strong>Automatic Failover</strong>: If the primary engine experiences a temporary rate limit or quota block, requests fail over cleanly to the alternative configured provider without inventing model origins.
                    </li>
                  </ul>
                </div>
              </div>
            )}

            {activeTab === 'data' && (
              <div className="space-y-5">
                <div className="p-3.5 rounded-xl bg-neutral-50 dark:bg-neutral-800/60 border border-neutral-200 dark:border-neutral-700 text-xs">
                  <div className="font-semibold mb-1">Local Storage & SQLite Database</div>
                  <p className="text-neutral-600 dark:text-neutral-400">
                    All chat conversations, document chunks, and multimodal attachments are saved locally on your machine in <code>intellibot.db</code>.
                  </p>
                </div>

                <div className="space-y-2">
                  <h4 className="text-xs font-medium">Export Options</h4>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={handleExportJSON}
                      className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl border border-neutral-300 dark:border-neutral-700 text-xs hover:bg-neutral-100 dark:hover:bg-neutral-800 cursor-pointer"
                    >
                      <Download className="w-3.5 h-3.5 text-emerald-500" />
                      <span>Export JSON</span>
                    </button>
                    <button
                      onClick={handleExportTXT}
                      className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl border border-neutral-300 dark:border-neutral-700 text-xs hover:bg-neutral-100 dark:hover:bg-neutral-800 cursor-pointer"
                    >
                      <FileText className="w-3.5 h-3.5 text-blue-500" />
                      <span>Export TXT</span>
                    </button>
                    <button
                      onClick={handlePrintPDF}
                      className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl border border-neutral-300 dark:border-neutral-700 text-xs hover:bg-neutral-100 dark:hover:bg-neutral-800 cursor-pointer"
                    >
                      <Printer className="w-3.5 h-3.5 text-purple-500" />
                      <span>Print / Save PDF</span>
                    </button>
                  </div>
                </div>

                <div className="flex items-center justify-between pt-4 border-t border-neutral-200 dark:border-neutral-800">
                  <div>
                    <h4 className="text-xs font-medium text-rose-500">Delete All Conversations</h4>
                    <p className="text-[11px] text-neutral-500">Permanently clears your conversation history</p>
                  </div>
                  <button
                    onClick={() => {
                      if (window.confirm('Are you sure you want to delete all conversations? This action cannot be undone.')) {
                        onClearAllConversations();
                        onClose();
                      }
                    }}
                    className="px-3 py-1.5 rounded-xl bg-rose-50 dark:bg-rose-950/60 text-rose-600 dark:text-rose-400 text-xs font-medium hover:bg-rose-100 cursor-pointer"
                  >
                    <Trash2 className="inline w-3.5 h-3.5 mr-1" />
                    Clear All
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
