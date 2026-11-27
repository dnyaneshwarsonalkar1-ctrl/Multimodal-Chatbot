import React, { useState, useRef, useEffect } from 'react';
import {
  PanelLeft,
  Moon,
  Sun,
  Globe,
  Sparkles,
  Trash2,
  Settings,
  ChevronDown,
  Languages,
  Check,
  Search,
  Share2,
  Zap,
  Brain
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../services/languages';

const MODEL_LABELS = {
  'gemini-3.5-flash-lite': 'Gemini 3.5 Flash Lite',
  'gemini-flash-lite-latest': 'Gemini Flash Lite',
  'gemini-3.1-flash-lite-preview': 'Gemini 3.1 Flash Lite',
  'gemini-3-flash-preview': 'Gemini 3 Flash Preview',
  'gemini-3.8-flash': 'Gemini 3.8 Flash',
  'gpt-4o': 'GPT-4o (OpenAI)',
  'gpt-4o-mini': 'GPT-4o Mini'
};

export default function Header({
  isDark,
  onToggleTheme,
  onOpenSettings,
  onOpenInspector,
  onToggleSidebar,
  sidebarOpen,
  conversationTitle,
  onClearMessages,
  onShareConversation,
  hasMessages,
  mode,
  webSearchEnabled,
  onToggleWebSearch,
  selectedModel = 'gemini-3.5-flash-lite',
  currentLanguage = 'en',
  onChangeLanguage
}) {
  const [langMenuOpen, setLangMenuOpen] = useState(false);
  const [langSearch, setLangSearch] = useState('');
  const langMenuRef = useRef(null);

  const activeLang = SUPPORTED_LANGUAGES.find(l => l.code === currentLanguage) || SUPPORTED_LANGUAGES[0];

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (langMenuRef.current && !langMenuRef.current.contains(e.target)) {
        setLangMenuOpen(false);
      }
    };
    if (langMenuOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [langMenuOpen]);

  const filteredLanguages = SUPPORTED_LANGUAGES.filter(l =>
    l.name.toLowerCase().includes(langSearch.toLowerCase()) ||
    l.native.toLowerCase().includes(langSearch.toLowerCase()) ||
    l.code.toLowerCase().includes(langSearch.toLowerCase())
  );

  const activeModelDisplay = MODEL_LABELS[selectedModel] || 'NOVA AI';

  return (
    <header className="sticky top-0 z-30 flex items-center justify-between h-14 px-2.5 sm:px-4 pt-safe bg-white/90 dark:bg-[#212121]/90 backdrop-blur-md border-b border-neutral-200 dark:border-neutral-800 transition-colors font-body">
      {/* Left: Sidebar toggle + Model Pill + Title */}
      <div className="flex items-center space-x-1.5 sm:space-x-3 min-w-0 flex-1 mr-1.5">
        {!sidebarOpen && (
          <button
            onClick={onToggleSidebar}
            className="p-2 min-w-[36px] min-h-[36px] flex items-center justify-center rounded-xl text-neutral-500 hover:text-neutral-900 dark:text-neutral-400 dark:hover:text-white hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer shrink-0"
            title="Open Sidebar"
            aria-label="Open navigation menu"
          >
            <PanelLeft className="w-5 h-5" />
          </button>
        )}

        {/* Model Selector Pill */}
        <button
          onClick={onOpenSettings}
          className="flex items-center space-x-1.5 px-2.5 sm:px-3 py-1.5 rounded-xl bg-neutral-100 dark:bg-[#2f2f2f] hover:bg-neutral-200 dark:hover:bg-[#383838] border border-neutral-200 dark:border-neutral-700 text-neutral-800 dark:text-neutral-200 text-xs font-semibold cursor-pointer transition-colors min-w-0 max-w-[135px] sm:max-w-none"
          title="Click to view Model and AI Provider Settings"
        >
          {selectedModel.startsWith('gpt-') ? (
            <Sparkles className="w-3.5 h-3.5 text-blue-500 shrink-0" />
          ) : (
            <Zap className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
          )}
          <span className="truncate">{activeModelDisplay}</span>
          <ChevronDown className="w-3 h-3 text-neutral-400 shrink-0" />
        </button>

        <span className="hidden md:inline text-xs text-neutral-400 truncate max-w-[200px]">
          {conversationTitle || 'New Chat'}
        </span>
      </div>

      {/* Right Controls */}
      <div className="flex items-center space-x-1 sm:space-x-2 shrink-0">
        {/* Multilingual Quick Selector Dropdown */}
        <div className="relative" ref={langMenuRef}>
          <button
            onClick={() => setLangMenuOpen(!langMenuOpen)}
            className="flex items-center space-x-1 sm:space-x-1.5 px-2 sm:px-2.5 py-1.5 min-h-[36px] rounded-xl border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-700 dark:text-neutral-300 text-xs font-medium cursor-pointer transition-colors"
            title="Change Response & Speech Language"
            aria-label="Change language"
          >
            <span className="text-sm">{activeLang.flag}</span>
            <span className="font-medium hidden sm:inline">{activeLang.native}</span>
            <ChevronDown className={`w-3 h-3 text-neutral-400 transition-transform ${langMenuOpen ? 'rotate-180' : ''}`} />
          </button>

          {/* Language Dropdown Menu (viewport-safe on 320px mobile) */}
          {langMenuOpen && (
            <div className="fixed sm:absolute left-3 right-3 sm:left-auto sm:right-0 top-14 sm:top-auto sm:mt-2 sm:w-64 max-h-[70vh] sm:max-h-80 bg-white dark:bg-[#262626] border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-xl z-50 overflow-hidden flex flex-col animate-fade-in font-body">
              {/* Search Filter */}
              <div className="p-2 border-b border-neutral-200 dark:border-neutral-700/80 bg-neutral-50 dark:bg-[#1f1f1f]">
                <div className="flex items-center px-2 py-1 bg-white dark:bg-[#2b2b2b] rounded-lg border border-neutral-200 dark:border-neutral-700 text-xs">
                  <Search className="w-3.5 h-3.5 text-neutral-400 mr-1.5 shrink-0" />
                  <input
                    type="text"
                    placeholder="Search 22 languages..."
                    value={langSearch}
                    onChange={(e) => setLangSearch(e.target.value)}
                    className="w-full bg-transparent border-none text-xs focus:outline-none text-neutral-800 dark:text-neutral-200"
                    autoFocus
                  />
                </div>
              </div>

              {/* Scrollable List */}
              <div className="overflow-y-auto max-h-64 p-1.5 space-y-0.5">
                {filteredLanguages.length === 0 ? (
                  <div className="p-3 text-center text-xs text-neutral-400">
                    No languages found
                  </div>
                ) : (
                  filteredLanguages.map((lang) => {
                    const isSelected = lang.code === currentLanguage;
                    return (
                      <button
                        key={lang.code}
                        onClick={() => {
                          if (onChangeLanguage) onChangeLanguage(lang.code);
                          setLangMenuOpen(false);
                          setLangSearch('');
                        }}
                        className={`w-full flex items-center justify-between px-2.5 py-1.5 rounded-xl text-left text-xs transition-colors cursor-pointer ${
                          isSelected
                            ? 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 font-semibold'
                            : 'hover:bg-neutral-100 dark:hover:bg-[#333333] text-neutral-700 dark:text-neutral-200'
                        }`}
                      >
                        <div className="flex items-center space-x-2">
                          <span className="text-sm">{lang.flag}</span>
                          <div>
                            <span className="font-medium">{lang.native}</span>
                            <span className="text-[10px] text-neutral-400 ml-1.5">({lang.name})</span>
                          </div>
                        </div>
                        {isSelected && <Check className="w-3.5 h-3.5 text-emerald-500" />}
                      </button>
                    );
                  })
                )}
              </div>
            </div>
          )}
        </div>

        {/* Web Search Toggle Quick Pill */}
        <button
          onClick={onToggleWebSearch}
          className={`flex items-center space-x-1.5 p-2 sm:px-2.5 sm:py-1.5 min-h-[36px] min-w-[36px] justify-center rounded-xl border text-xs font-medium cursor-pointer transition-all ${
            webSearchEnabled
              ? 'bg-blue-50 dark:bg-blue-950/60 border-blue-300 dark:border-blue-800 text-blue-600 dark:text-blue-400 shadow-xs'
              : 'border-neutral-200 dark:border-neutral-700 text-neutral-500 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800'
          }`}
          title={webSearchEnabled ? 'Live Web Search Active' : 'Enable Live Web Search'}
          aria-label="Toggle live web search"
        >
          <Globe className="w-4 h-4 sm:w-3.5 sm:h-3.5" />
          <span className="hidden sm:inline">Search</span>
          {webSearchEnabled && <span className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse" />}
        </button>

        {/* Share Conversation Button */}
        {hasMessages && onShareConversation && (
          <button
            onClick={onShareConversation}
            className="hidden sm:flex p-2 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-600 dark:text-neutral-300 transition-colors cursor-pointer"
            title="Share / Copy Conversation"
            aria-label="Share conversation"
          >
            <Share2 className="w-4 h-4" />
          </button>
        )}


        {/* Settings Modal Button */}
        <button
          onClick={onOpenSettings}
          className="hidden sm:flex p-2 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-600 dark:text-neutral-300 transition-colors cursor-pointer"
          title="Settings"
          aria-label="Settings"
        >
          <Settings className="w-4 h-4" />
        </button>

        {/* Clear Current Chat Messages */}
        {hasMessages && (
          <button
            onClick={onClearMessages}
            className="p-2 min-h-[36px] min-w-[36px] flex items-center justify-center rounded-xl text-neutral-400 hover:text-rose-500 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors cursor-pointer"
            title="Clear Chat Messages"
            aria-label="Clear chat messages"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}

        {/* Compact Mobile Theme Toggle (< sm) */}
        <button
          onClick={onToggleTheme}
          className="sm:hidden p-2 min-h-[36px] min-w-[36px] flex items-center justify-center rounded-xl bg-neutral-100 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 text-neutral-700 dark:text-neutral-200 transition-colors cursor-pointer"
          title={isDark ? 'Switch to Bright / Light Mode' : 'Switch to Dark Mode'}
          aria-label="Toggle theme"
        >
          {isDark ? (
            <Sun className="w-4 h-4 text-amber-400" />
          ) : (
            <Moon className="w-4 h-4 text-blue-600" />
          )}
        </button>

        {/* Desktop Dark & Bright / Light Mode Switcher (sm+) */}
        <div
          className="hidden sm:flex items-center p-0.5 rounded-xl bg-neutral-100 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 shadow-xs"
          role="group"
          aria-label="Theme mode switcher"
        >
          {/* Bright / Light Mode Button */}
          <button
            onClick={() => isDark && onToggleTheme()}
            className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-lg text-xs font-medium transition-all cursor-pointer ${
              !isDark
                ? 'bg-white text-amber-600 shadow-xs font-semibold'
                : 'text-neutral-500 dark:text-neutral-400 hover:text-neutral-800 dark:hover:text-neutral-200'
            }`}
            title="Switch to Bright / Light Mode"
          >
            <Sun className={`w-3.5 h-3.5 ${!isDark ? 'text-amber-500 fill-amber-400/20' : ''}`} />
            <span className="hidden sm:inline text-[11px]">Bright</span>
          </button>

          {/* Dark Mode Button */}
          <button
            onClick={() => !isDark && onToggleTheme()}
            className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-lg text-xs font-medium transition-all cursor-pointer ${
              isDark
                ? 'bg-[#2a2a2a] text-blue-400 shadow-xs font-semibold'
                : 'text-neutral-500 dark:text-neutral-400 hover:text-neutral-800 dark:hover:text-neutral-200'
            }`}
            title="Switch to Dark Mode"
          >
            <Moon className={`w-3.5 h-3.5 ${isDark ? 'text-blue-400 fill-blue-400/20' : ''}`} />
            <span className="hidden sm:inline text-[11px]">Dark</span>
          </button>
        </div>
      </div>
    </header>
  );
}
