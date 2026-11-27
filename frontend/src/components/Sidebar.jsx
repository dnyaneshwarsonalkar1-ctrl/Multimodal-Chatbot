import React, { useState, useEffect, useRef } from 'react';
import {
  Sparkles,
  Plus,
  MessageSquare,
  Trash2,
  Edit2,
  Check,
  X,
  Search,
  Settings,
  Image as ImageIcon,
  PanelLeftClose,
  Shield,
  MoreHorizontal,
  Loader2
} from 'lucide-react';

function formatRelativeTime(dateInput) {
  if (!dateInput) return '';
  const d = new Date(dateInput);
  if (Number.isNaN(d.getTime())) return '';
  const diffMs = Date.now() - d.getTime();
  const diffMin = Math.floor(diffMs / 60000);
  if (diffMin < 1) return 'Just now';
  if (diffMin < 60) return `${diffMin}m`;
  const diffHr = Math.floor(diffMin / 60);
  if (diffHr < 24) return `${diffHr}h`;
  const diffDays = Math.floor(diffHr / 24);
  if (diffDays === 1) return 'Yesterday';
  if (diffDays < 7) return `${diffDays}d`;
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
}

export default function Sidebar({
  conversations,
  historyLoading = false,
  currentConvId,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  onRenameConversation,
  onSearchConversations,
  onOpenSettings,
  onOpenReelTruth,
  isOpen,
  onToggleOpen,
  isMobile
}) {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState(null);
  const [isSearching, setIsSearching] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [editTitle, setEditTitle] = useState('');
  const [openMenuId, setOpenMenuId] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const menuContainerRef = useRef(null);

  // Close three-dot menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (menuContainerRef.current && !menuContainerRef.current.contains(e.target)) {
        setOpenMenuId(null);
      }
    };
    if (openMenuId) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [openMenuId]);

  // Debounced backend search across titles and message content
  useEffect(() => {
    const q = searchQuery.trim();
    if (!q) {
      setSearchResults(null);
      setIsSearching(false);
      return;
    }

    if (!onSearchConversations) {
      setSearchResults(
        conversations.filter(c => (c.title || '').toLowerCase().includes(q.toLowerCase()))
      );
      return;
    }

    setIsSearching(true);
    const timer = setTimeout(async () => {
      try {
        const res = await onSearchConversations(q);
        setSearchResults(res);
      } catch {
        setSearchResults(
          conversations.filter(c => (c.title || '').toLowerCase().includes(q.toLowerCase()))
        );
      } finally {
        setIsSearching(false);
      }
    }, 250);

    return () => clearTimeout(timer);
  }, [searchQuery, conversations, onSearchConversations]);

  const displayedConversations = searchResults !== null ? searchResults : conversations;

  // Group conversations into Today, Yesterday, Previous 7 Days, Previous 30 Days, Older
  const now = new Date();
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const oneDay = 24 * 60 * 60 * 1000;
  const startOfYesterday = startOfToday - oneDay;
  const sevenDaysAgo = startOfToday - 7 * oneDay;
  const thirtyDaysAgo = startOfToday - 30 * oneDay;

  const grouped = {
    today: [],
    yesterday: [],
    previous7: [],
    previous30: [],
    older: []
  };

  displayedConversations.forEach(conv => {
    const d = new Date(conv.updated_at || conv.created_at || Date.now()).getTime();
    if (d >= startOfToday) {
      grouped.today.push(conv);
    } else if (d >= startOfYesterday) {
      grouped.yesterday.push(conv);
    } else if (d >= sevenDaysAgo) {
      grouped.previous7.push(conv);
    } else if (d >= thirtyDaysAgo) {
      grouped.previous30.push(conv);
    } else {
      grouped.older.push(conv);
    }
  });

  const startEditing = (conv, e) => {
    e.stopPropagation();
    setOpenMenuId(null);
    setEditingId(conv.id);
    setEditTitle(conv.title || '');
  };

  const saveEditing = (id, e) => {
    e.stopPropagation();
    if (editTitle.trim()) {
      onRenameConversation(id, editTitle.trim());
    }
    setEditingId(null);
  };

  const cancelEditing = (e) => {
    e.stopPropagation();
    setEditingId(null);
  };

  const renderConvItem = (conv) => {
    const isActive = conv.id === currentConvId;
    const isEditing = conv.id === editingId;
    const menuOpen = openMenuId === conv.id;
    const relTime = formatRelativeTime(conv.updated_at || conv.created_at);

    return (
      <div
        key={conv.id}
        onClick={() => !isEditing && onSelectConversation(conv.id)}
        className={`group relative flex items-center justify-between px-3 py-2.5 sm:py-2 rounded-xl text-xs font-medium cursor-pointer transition-colors ${
          isActive
            ? 'bg-neutral-200/80 dark:bg-[#212121] text-neutral-900 dark:text-white font-semibold'
            : 'text-neutral-600 dark:text-neutral-400 hover:bg-neutral-200/50 dark:hover:bg-[#212121]/60 hover:text-neutral-900 dark:hover:text-neutral-200'
        }`}
      >
        <div className="flex items-center space-x-2 min-w-0 flex-1 pr-1">
          <MessageSquare className={`w-3.5 h-3.5 shrink-0 ${isActive ? 'text-emerald-500' : 'text-neutral-400'}`} />

          {isEditing ? (
            <input
              type="text"
              autoFocus
              value={editTitle}
              onChange={(e) => setEditTitle(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') saveEditing(conv.id, e);
                if (e.key === 'Escape') cancelEditing(e);
              }}
              onClick={(e) => e.stopPropagation()}
              className="bg-white dark:bg-neutral-800 text-neutral-900 dark:text-white px-1.5 py-0.5 rounded text-xs w-full focus:outline-none border border-emerald-500"
            />
          ) : (
            <span className="truncate flex-1 select-none text-left" title={conv.title}>
              {conv.title || 'New Chat'}
            </span>
          )}

          {!isEditing && conv.has_images && (
            <span title="Contains attachments" className="shrink-0 text-emerald-500">
              <ImageIcon className="w-3 h-3" />
            </span>
          )}
        </div>

        {/* Relative Time & Three-dot Menu */}
        <div className="flex items-center space-x-1 shrink-0" ref={menuOpen ? menuContainerRef : null}>
          {isEditing ? (
            <>
              <button
                onClick={(e) => saveEditing(conv.id, e)}
                className="p-1 text-emerald-500 hover:text-emerald-600"
                title="Save"
                aria-label="Save title"
              >
                <Check className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={cancelEditing}
                className="p-1 text-neutral-400 hover:text-neutral-600"
                title="Cancel"
                aria-label="Cancel rename"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </>
          ) : (
            <>
              {relTime && (
                <span className="text-[10px] text-neutral-400 dark:text-neutral-500 group-hover:hidden">
                  {relTime}
                </span>
              )}
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setOpenMenuId(menuOpen ? null : conv.id);
                }}
                className={`p-1 rounded-md text-neutral-400 hover:text-neutral-800 dark:hover:text-neutral-100 hover:bg-neutral-200 dark:hover:bg-neutral-700 transition-opacity ${
                  menuOpen ? 'opacity-100 bg-neutral-200 dark:bg-neutral-700' : 'opacity-100 sm:opacity-0 sm:group-hover:opacity-100'
                }`}
                title="Conversation options"
                aria-label="Conversation options"
              >
                <MoreHorizontal className="w-3.5 h-3.5" />
              </button>

              {menuOpen && (
                <div
                  onClick={(e) => e.stopPropagation()}
                  className="absolute right-2 top-9 w-36 p-1 rounded-xl bg-white dark:bg-[#262626] border border-neutral-200 dark:border-neutral-700 shadow-xl z-50 flex flex-col text-xs animate-fade-in"
                >
                  <button
                    onClick={(e) => startEditing(conv, e)}
                    className="flex items-center space-x-2 px-2.5 py-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800 text-neutral-700 dark:text-neutral-200 text-left cursor-pointer"
                  >
                    <Edit2 className="w-3.5 h-3.5 text-neutral-400" />
                    <span>Rename</span>
                  </button>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setOpenMenuId(null);
                      setDeleteTarget(conv);
                    }}
                    className="flex items-center space-x-2 px-2.5 py-2 rounded-lg hover:bg-rose-50 dark:hover:bg-rose-950/40 text-rose-600 dark:text-rose-400 text-left cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    <span>Delete</span>
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    );
  };

  const sections = [
    { key: 'today', label: 'Today', items: grouped.today },
    { key: 'yesterday', label: 'Yesterday', items: grouped.yesterday },
    { key: 'previous7', label: 'Previous 7 Days', items: grouped.previous7 },
    { key: 'previous30', label: 'Previous 30 Days', items: grouped.previous30 },
    { key: 'older', label: 'Older', items: grouped.older },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {isMobile && isOpen && (
        <div
          onClick={onToggleOpen}
          className="fixed inset-0 bg-black/60 backdrop-blur-xs z-40 transition-opacity"
        />
      )}

      <aside
        className={`fixed md:static inset-y-0 left-0 z-50 flex flex-col w-[82vw] max-w-[280px] md:w-64 shrink-0 bg-[#f9f9f9] dark:bg-[#171717] border-r border-neutral-200 dark:border-neutral-800 text-neutral-800 dark:text-neutral-200 transition-all duration-200 ease-in-out font-body pt-safe pb-safe ${
          isOpen ? 'translate-x-0 shadow-2xl md:shadow-none' : '-translate-x-full md:translate-x-0 md:w-0 md:overflow-hidden'
        }`}
      >
        {/* Brand Header */}
        <div className="flex items-center justify-between p-3.5 border-b border-neutral-200 dark:border-neutral-800/80">
          <div className="flex items-center space-x-2.5 cursor-pointer" onClick={onNewChat}>
            <div className="w-7 h-7 rounded-lg bg-emerald-500 text-white flex items-center justify-center shadow-xs">
              <Sparkles className="w-4 h-4 fill-white" />
            </div>
            <div className="flex items-center space-x-1.5">
              <span className="font-display font-bold text-sm text-neutral-900 dark:text-white tracking-tight">
                NOVA AI
              </span>
              <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-semibold border border-emerald-500/20">
                3.0
              </span>
            </div>
          </div>

          <button
            onClick={onToggleOpen}
            className="p-1.5 text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-200 rounded-lg hover:bg-neutral-200 dark:hover:bg-neutral-800 transition-colors cursor-pointer"
            title="Toggle Sidebar"
            aria-label="Close navigation menu"
          >
            <PanelLeftClose className="w-4 h-4" />
          </button>
        </div>

        {/* New Chat CTA Button & ReelTruth Launcher */}
        <div className="p-3 space-y-2">
          <button
            onClick={onNewChat}
            className="w-full flex items-center justify-between py-2.5 sm:py-2 px-3 rounded-xl bg-white dark:bg-[#212121] hover:bg-neutral-100 dark:hover:bg-[#2a2a2a] border border-neutral-200 dark:border-neutral-700/80 text-neutral-900 dark:text-white font-medium text-xs shadow-xs transition-all cursor-pointer group"
          >
            <div className="flex items-center space-x-2">
              <Plus className="w-4 h-4 text-emerald-500 transition-transform group-hover:rotate-90" />
              <span>New chat</span>
            </div>
            <span className="text-[10px] text-neutral-400 font-mono">Ctrl+K</span>
          </button>

          {onOpenReelTruth && (
            <button
              onClick={() => {
                onOpenReelTruth();
                if (isMobile) onToggleOpen();
              }}
              className="w-full flex items-center justify-between py-2.5 sm:py-2 px-3 rounded-xl bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 text-emerald-700 dark:text-emerald-300 font-medium text-xs transition-all cursor-pointer group"
            >
              <div className="flex items-center space-x-2">
                <Shield className="w-4 h-4 text-emerald-500" />
                <span>ReelTruth Engine</span>
              </div>
              <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 font-bold">3.0</span>
            </button>
          )}
        </div>

        {/* Search History Bar */}
        <div className="px-3 pb-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-neutral-400 absolute left-2.5 top-2.5" />
            <input
              type="text"
              placeholder="Search chats & messages..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-8 pr-7 py-1.5 bg-white dark:bg-[#212121] border border-neutral-200 dark:border-neutral-700/70 rounded-lg text-xs text-neutral-800 dark:text-neutral-200 placeholder-neutral-400 focus:outline-none focus:border-emerald-500 transition-colors"
            />
            {isSearching ? (
              <Loader2 className="w-3.5 h-3.5 text-emerald-500 animate-spin absolute right-2 top-2" />
            ) : searchQuery ? (
              <button
                onClick={() => setSearchQuery('')}
                className="absolute right-2 top-2 text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-200"
                aria-label="Clear search"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            ) : null}
          </div>
        </div>

        {/* Recent Chats Label */}
        <div className="px-4 pt-1 pb-0.5 text-[10px] font-bold uppercase tracking-wider text-neutral-400 dark:text-neutral-500">
          Recent Chats
        </div>

        {/* Conversation List with Date Grouping */}
        <div className="flex-1 overflow-y-auto px-2 py-1 space-y-3">
          {historyLoading && displayedConversations.length === 0 ? (
            <div className="flex items-center justify-center py-10 space-x-2 text-xs text-neutral-400">
              <Loader2 className="w-4 h-4 animate-spin text-emerald-500" />
              <span>Loading history...</span>
            </div>
          ) : displayedConversations.length === 0 ? (
            <div className="text-center py-10 text-xs text-neutral-400 px-4">
              {searchQuery ? 'No matching conversations found' : 'No saved chats yet. Ask a question to begin!'}
            </div>
          ) : (
            sections.map(sec =>
              sec.items.length > 0 ? (
                <div key={sec.key} className="space-y-0.5">
                  <div className="px-2 py-1 text-[11px] font-semibold text-neutral-400 dark:text-neutral-500">
                    {sec.label}
                  </div>
                  {sec.items.map(renderConvItem)}
                </div>
              ) : null
            )
          )}
        </div>

        {/* Bottom Profile Area & Settings CTA */}
        <div className="p-3 border-t border-neutral-200 dark:border-neutral-800/80 bg-neutral-100/60 dark:bg-[#1a1a1a] flex items-center justify-between">
          <div className="flex items-center space-x-2.5 min-w-0">
            <div className="w-7 h-7 rounded-full bg-emerald-600 text-white flex items-center justify-center text-xs font-bold shrink-0">
              N
            </div>
            <div className="min-w-0 truncate">
              <div className="text-xs font-semibold text-neutral-800 dark:text-neutral-200 truncate">Nova User</div>
              <div className="text-[10px] text-neutral-500 truncate">Free Plan</div>
            </div>
          </div>

          <div className="flex items-center space-x-1">
            <a
              href="https://www.instagram.com/sonalkar_dnyaneshwar_45?gwpx=MXNvN3p2c2wyaXZsdA=="
              target="_blank"
              rel="noopener noreferrer"
              className="p-1.5 text-neutral-400 hover:text-pink-600 dark:hover:text-pink-400 hover:bg-neutral-200 dark:hover:bg-neutral-800 rounded-lg transition-colors cursor-pointer"
              title="Instagram (@sonalkar_dnyaneshwar_45)"
            >
              <svg
                className="w-4 h-4"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <rect width="20" height="20" x="2" y="2" rx="5" ry="5" />
                <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z" />
                <line x1="17.5" x2="17.51" y1="6.5" y2="6.5" />
              </svg>
            </a>

            <button
              onClick={onOpenSettings}
              className="p-1.5 text-neutral-400 hover:text-neutral-800 dark:hover:text-neutral-100 hover:bg-neutral-200 dark:hover:bg-neutral-800 rounded-lg transition-colors cursor-pointer"
              title="Settings & Personalization"
              aria-label="Settings"
            >
              <Settings className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Delete Conversation Confirmation Dialog */}
      {deleteTarget && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-black/60 backdrop-blur-xs animate-fade-in">
          <div className="w-full max-w-sm bg-white dark:bg-[#1e1e1e] border border-neutral-200 dark:border-neutral-700 rounded-2xl p-5 shadow-2xl space-y-4">
            <div className="flex items-start space-x-3">
              <div className="w-9 h-9 rounded-xl bg-rose-500/15 text-rose-500 flex items-center justify-center shrink-0">
                <Trash2 className="w-5 h-5" />
              </div>
              <div className="min-w-0">
                <h3 className="text-sm font-semibold text-neutral-900 dark:text-white">Delete conversation?</h3>
                <p className="text-xs text-neutral-500 dark:text-neutral-400 mt-1 break-words">
                  This will permanently delete <span className="font-medium text-neutral-700 dark:text-neutral-200">"{deleteTarget.title}"</span>.
                </p>
              </div>
            </div>
            <div className="flex justify-end space-x-2">
              <button
                onClick={() => setDeleteTarget(null)}
                className="px-3.5 py-2 rounded-xl text-xs font-medium text-neutral-600 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  const id = deleteTarget.id;
                  setDeleteTarget(null);
                  onDeleteConversation(id);
                }}
                className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-500 text-white cursor-pointer"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
