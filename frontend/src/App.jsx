import React, { useState, useEffect, useRef, lazy, Suspense } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import WelcomeScreen from './components/WelcomeScreen';
import ChatMessage from './components/ChatMessage';
import ChatInput from './components/ChatInput';

const SettingsModal = lazy(() => import('./components/SettingsModal'));
const ModelInspectorModal = lazy(() => import('./components/ModelInspectorModal'));
const ImageModal = lazy(() => import('./components/ImageModal'));
const InstagramReelModal = lazy(() => import('./components/InstagramReelModal'));
const ReelTruthModal = lazy(() => import('./components/ReelTruthModal'));
import {
  fetchConversations,
  searchConversations,
  createConversation,
  getConversation,
  updateConversation,
  deleteConversation,
  clearAllConversations,
  clearConversationMessages,
  saveConversationMessage,
  sendMessage,
  streamChatMessage,
  uploadDocument
} from './services/api';

export default function App() {
  // Theme state: ChatGPT-style Dark theme default
  const [isDark, setIsDark] = useState(() => {
    const saved = localStorage.getItem('nova_theme');
    return saved ? saved === 'dark' : true;
  });

  // Active AI Model selection
  const [selectedModel, setSelectedModel] = useState(() => {
    const saved = localStorage.getItem('nova_model');
    if (!saved || saved === 'gemini-3.8-flash' || saved === 'gemini-2.5-flash' || saved === 'gemini-3-flash-preview') {
      return 'gemini-3.5-flash-lite';
    }
    return saved;
  });

  const handleModelChange = (modelId) => {
    setSelectedModel(modelId);
    localStorage.setItem('nova_model', modelId);
  };

  // Conversations state (strictly per-tab; always starts with an empty New Chat)
  const [conversations, setConversations] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [currentConvId, setCurrentConvId] = useState(null);
  const [currentConv, setCurrentConv] = useState(null);
  const [messages, setMessages] = useState([]);

  // UI state
  const [isLoading, setIsLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [isMobile, setIsMobile] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(false);
  const [latestTelemetry, setLatestTelemetry] = useState(null);
  const [currentLanguage, setCurrentLanguage] = useState(() => {
    return localStorage.getItem('nova_language') || 'en';
  });

  const handleLanguageChange = (langCode) => {
    setCurrentLanguage(langCode);
    localStorage.setItem('nova_language', langCode);
  };

  const [mode, setMode] = useState('concise');
  const [webSearchEnabled, setWebSearchEnabled] = useState(false);
  const [modalImage, setModalImage] = useState(null);
  const [reelModalOpen, setReelModalOpen] = useState(false);
  const [reelTruthOpen, setReelTruthOpen] = useState(false);

  const messagesEndRef = useRef(null);
  const abortControllerRef = useRef(null);

  // Sync dark class to html document and body
  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
      document.body.classList.add('dark');
      localStorage.setItem('nova_theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      document.body.classList.remove('dark');
      localStorage.setItem('nova_theme', 'light');
    }
  }, [isDark]);

  // Window resize handler for mobile responsiveness
  useEffect(() => {
    const checkViewport = () => {
      const mobile = window.innerWidth < 768;
      setIsMobile(mobile);
      if (mobile) setSidebarOpen(false);
    };
    checkViewport();
    window.addEventListener('resize', checkViewport);
    return () => window.removeEventListener('resize', checkViewport);
  }, []);

  // Keyboard shortcut Ctrl+K to create new chat
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        handleNewChat();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  // Scroll to bottom on new messages
  const scrollToBottom = (smooth = true) => {
    messagesEndRef.current?.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  // Initial Load of Recent Chats history (main window stays on a fresh empty New Chat)
  useEffect(() => {
    loadConversations();
  }, []);

  const loadConversations = async () => {
    setHistoryLoading(true);
    try {
      const list = await fetchConversations();
      setConversations(list);
    } catch (err) {
      console.error('Failed to load conversations:', err);
    } finally {
      setHistoryLoading(false);
    }
  };

  const selectConversation = async (convId) => {
    try {
      setCurrentConvId(convId);
      const data = await getConversation(convId);
      setCurrentConv(data);
      setMessages(data.messages || []);
      if (isMobile) setSidebarOpen(false);
    } catch (err) {
      console.error('Failed to get conversation:', err);
    }
  };

  // Start a clean empty New Chat without deleting or overwriting previous chats
  const handleNewChat = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
      setIsLoading(false);
    }
    setCurrentConvId(null);
    setCurrentConv(null);
    setMessages([]);
    if (isMobile) setSidebarOpen(false);
  };

  const handleDeleteConversation = async (convId) => {
    try {
      await deleteConversation(convId);
      setConversations(prev => prev.filter(c => c.id !== convId));
      if (currentConvId === convId) {
        setCurrentConvId(null);
        setCurrentConv(null);
        setMessages([]);
      }
    } catch (err) {
      console.error('Failed to delete conversation:', err);
    }
  };

  const handleRenameConversation = async (convId, newTitle) => {
    try {
      await updateConversation(convId, { title: newTitle });
      setConversations(prev =>
        prev.map(c => c.id === convId ? { ...c, title: newTitle } : c)
      );
      if (currentConv && currentConv.id === convId) {
        setCurrentConv(prev => ({ ...prev, title: newTitle }));
      }
    } catch (err) {
      console.error('Failed to rename conversation:', err);
    }
  };

  const handleClearAllConversations = async () => {
    try {
      await clearAllConversations();
      setConversations([]);
      setCurrentConvId(null);
      setCurrentConv(null);
      setMessages([]);
    } catch (err) {
      console.error('Failed to clear all conversations:', err);
    }
  };

  const handleClearMessages = async () => {
    if (!currentConvId) return;
    if (window.confirm('Clear all messages in this conversation?')) {
      try {
        await clearConversationMessages(currentConvId);
        setMessages([]);
      } catch (err) {
        console.error('Failed to clear messages:', err);
      }
    }
  };

  const handleShareConversation = () => {
    if (messages.length === 0) return;
    let transcript = `# ${currentConv?.title || 'NOVA AI Conversation'}\n\n`;
    messages.forEach(m => {
      transcript += `### ${m.role === 'user' ? 'User' : 'NOVA AI'}\n${m.content}\n\n`;
    });
    navigator.clipboard.writeText(transcript);
    alert('Conversation transcript copied to clipboard in Markdown format!');
  };

  const handleStopGeneration = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
    setMessages(prev => prev.map(m => m.isStreaming ? { ...m, isStreaming: false } : m));
  };

  const handleSendMessage = async (userText, files = []) => {
    if ((!userText.trim() && files.length === 0) || isLoading) return;

    const provider = selectedModel.startsWith('gpt-') ? 'openai' : 'gemini';

    // Temporary optimistic attachments for visual preview
    const tempAttachments = files.map((file, i) => ({
      id: `temp_att_${Date.now()}_${i}`,
      filename: file.name,
      mime_type: file.type,
      storage_path: URL.createObjectURL(file),
      url: URL.createObjectURL(file)
    }));

    const tempUserMsg = {
      id: `temp_${Date.now()}`,
      role: 'user',
      content: userText || (files.length > 0 ? `Attached ${files.length} file(s)` : ''),
      attachments: tempAttachments,
      created_at: new Date().toISOString()
    };

    setIsLoading(true);

    // CASE 1: Multimodal message with attached images or audio
    if (files.length > 0) {
      setMessages(prev => [...prev, tempUserMsg]);
      try {
        const response = await sendMessage({
          conversation_id: currentConvId,
          message: userText,
          language: currentLanguage,
          mode: mode,
          web_search: webSearchEnabled,
          model: selectedModel,
          provider: provider,
          files: files
        });

        if (!currentConvId || currentConvId !== response.conversation_id) {
          setCurrentConvId(response.conversation_id);
        }

        setMessages(prev => {
          const withoutTemp = prev.filter(m => m.id !== tempUserMsg.id);
          return [...withoutTemp, response.user_message, response.assistant_message];
        });

        if (response.pipeline_insights) {
          setLatestTelemetry({
            ...response.pipeline_insights,
            query: userText || 'Multimodal Inspection'
          });
        }
        loadConversations();
      } catch (err) {
        setMessages(prev => [
          ...prev,
          {
            id: `err_${Date.now()}`,
            role: 'assistant',
            content: `⚠️ **Error**: ${err.message || 'Media processing failed.'}`,
            created_at: new Date().toISOString()
          }
        ]);
      } finally {
        setIsLoading(false);
      }
      return;
    }

    // CASE 2: Text question with Real-time Token Streaming
    const tempAssistantId = `assistant_stream_${Date.now()}`;
    setMessages(prev => [
      ...prev,
      tempUserMsg,
      {
        id: tempAssistantId,
        role: 'assistant',
        content: '',
        model_used: selectedModel,
        isStreaming: true,
        created_at: new Date().toISOString()
      }
    ]);

    const controller = new AbortController();
    abortControllerRef.current = controller;

    await streamChatMessage({
      conversation_id: currentConvId,
      message: userText,
      language: currentLanguage,
      mode: mode,
      web_search: webSearchEnabled,
      model: selectedModel,
      provider: provider,
      signal: controller.signal,
      onChunk: (chunk) => {
        setMessages(prev =>
          prev.map(m => m.id === tempAssistantId ? { ...m, content: m.content + chunk } : m)
        );
      },
      onDone: (doneData) => {
        setIsLoading(false);
        abortControllerRef.current = null;
        setMessages(prev =>
          prev.map(m => m.id === tempAssistantId ? {
            ...m,
            id: doneData.assistant_message_id,
            isStreaming: false,
            model_used: doneData.model_used || selectedModel,
            citations: doneData.citations
          } : m)
        );

        if (!currentConvId || currentConvId !== doneData.conversation_id) {
          setCurrentConvId(doneData.conversation_id);
        }

        setLatestTelemetry({
          query: userText,
          intent_detected: doneData.intent,
          intent_confidence: doneData.confidence,
          citations: doneData.citations,
          model_used: doneData.model_used || selectedModel
        });

        loadConversations();
      },
      onError: (errMsg) => {
        setIsLoading(false);
        abortControllerRef.current = null;
        setMessages(prev =>
          prev.map(m => m.id === tempAssistantId ? {
            ...m,
            isStreaming: false,
            content: m.content || `⚠️ **Error**: ${errMsg}`
          } : m)
        );
      }
    });
  };

  const handleRegenerate = async () => {
    if (messages.length === 0 || isLoading) return;
    const lastUserMsg = [...messages].reverse().find(m => m.role === 'user');
    if (lastUserMsg) {
      handleSendMessage(lastUserMsg.content, []);
    }
  };

  const handleEditUserMessage = (newText) => {
    handleSendMessage(newText, []);
  };

  const handleUploadDocument = async (file) => {
    let convId = currentConvId;
    if (!convId) {
      const newConv = await createConversation(`Doc: ${file.name}`);
      convId = newConv.id;
      setCurrentConvId(newConv.id);
      setCurrentConv(newConv);
      setConversations([newConv, ...conversations]);
    }

    try {
      const res = await uploadDocument(convId, file);
      setMessages(prev => [...prev, res.assistant_message]);
      loadConversations();
    } catch (err) {
      alert(`Document upload failed: ${err.message}`);
    }
  };

  const handleSelectPrompt = (promptText) => {
    handleSendMessage(promptText, []);
  };

  const handleInspectSpecificMessage = (msg) => {
    try {
      const ctx = msg.retrieved_context ? JSON.parse(msg.retrieved_context) : [];
      setLatestTelemetry({
        query: msg.content.substring(0, 80) + '...',
        preprocessed_text: msg.content.substring(0, 80) + '...',
        intent_detected: msg.intent_detected || 'general_qa',
        intent_confidence: msg.intent_confidence || 0.98,
        tfidf_cosine_similarity: ctx.length > 0 ? ctx[0].score : 0.0,
        retrieved_context: ctx,
        model_used: msg.model_used || 'NOVA AI'
      });
      setInspectorOpen(true);
    } catch {
      setInspectorOpen(true);
    }
  };

  const handleInsertReelReportIntoChat = async (reportMarkdown, sourceLabel) => {
    const userContent = `📱 **Instagram Reel Fact-Check**: ${sourceLabel}`;
    const tempUserMsg = {
      id: `user_reel_${Date.now()}`,
      role: 'user',
      content: userContent,
      created_at: new Date().toISOString()
    };
    const tempAssistantMsg = {
      id: `assistant_reel_${Date.now()}`,
      role: 'assistant',
      content: reportMarkdown,
      model_used: selectedModel,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg, tempAssistantMsg]);

    try {
      let targetId = currentConvId;
      if (!targetId) {
        const created = await createConversation(`Reel: ${sourceLabel}`.slice(0, 50));
        targetId = created.id;
        setCurrentConvId(targetId);
        setCurrentConv(created);
      }
      await saveConversationMessage(targetId, 'user', userContent);
      await saveConversationMessage(targetId, 'assistant', reportMarkdown, selectedModel);
      loadConversations();
    } catch (err) {
      console.error('Failed to persist Reel report to chat history:', err);
    }
  };

  return (
    <div className="flex h-[100dvh] w-full overflow-hidden bg-white dark:bg-[#212121] font-body text-neutral-900 dark:text-neutral-100 transition-colors">
      {/* 1. Modern ChatGPT Sidebar */}
      <Sidebar
        conversations={conversations}
        historyLoading={historyLoading}
        currentConvId={currentConvId}
        onSelectConversation={selectConversation}
        onNewChat={handleNewChat}
        onDeleteConversation={handleDeleteConversation}
        onRenameConversation={handleRenameConversation}
        onSearchConversations={searchConversations}
        onClearAll={handleClearAllConversations}
        onOpenSettings={() => setSettingsOpen(true)}
        onOpenReelTruth={() => setReelTruthOpen(true)}
        isOpen={sidebarOpen}
        onToggleOpen={() => setSidebarOpen(!sidebarOpen)}
        isMobile={isMobile}
      />

      {/* 2. Main Chat Viewport */}
      <div className="flex-1 flex flex-col h-full min-w-0 relative">
        {/* Header Bar */}
        <Header
          isDark={isDark}
          onToggleTheme={() => setIsDark(!isDark)}
          onOpenSettings={() => setSettingsOpen(true)}
          onOpenInspector={() => setInspectorOpen(true)}
          onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
          sidebarOpen={sidebarOpen}
          conversationTitle={currentConv?.title}
          onClearMessages={handleClearMessages}
          onShareConversation={handleShareConversation}
          hasMessages={messages.length > 0}
          mode={mode}
          webSearchEnabled={webSearchEnabled}
          onToggleWebSearch={() => setWebSearchEnabled(!webSearchEnabled)}
          selectedModel={selectedModel}
          currentLanguage={currentLanguage}
          onChangeLanguage={handleLanguageChange}
        />

        {/* Messages or Welcome Screen */}
        <div className="flex-1 overflow-y-auto flex flex-col">
          {messages.length === 0 ? (
            <WelcomeScreen onSelectPrompt={handleSelectPrompt} language={currentLanguage} />
          ) : (
            <div className="flex-1 pb-4">
              {messages.map((msg, idx) => (
                <ChatMessage
                  key={msg.id || idx}
                  message={msg}
                  onRegenerate={idx === messages.length - 1 && msg.role === 'assistant' ? handleRegenerate : null}
                  onEditUserMessage={msg.role === 'user' ? handleEditUserMessage : null}
                  onInspectDetails={handleInspectSpecificMessage}
                  onOpenImage={(url, filename) => setModalImage({ url, filename })}
                  language={currentLanguage}
                />
              ))}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Floating Centered Chat Input (ChatGPT Style) */}
        <ChatInput
          onSendMessage={handleSendMessage}
          onUploadDocument={handleUploadDocument}
          isLoading={isLoading}
          onStop={handleStopGeneration}
          language={currentLanguage}
          selectedModel={selectedModel}
          onChangeModel={handleModelChange}
          webSearchEnabled={webSearchEnabled}
          onToggleWebSearch={() => setWebSearchEnabled(!webSearchEnabled)}
          onOpenReelAnalyzer={() => setReelModalOpen(true)}
          onOpenReelTruth={() => setReelTruthOpen(true)}
        />
      </div>

      {/* Lazy-loaded Modals for fast mobile initial load */}
      <Suspense fallback={null}>
        <SettingsModal
          isOpen={settingsOpen}
          onClose={() => setSettingsOpen(false)}
          isDark={isDark}
          onToggleTheme={() => setIsDark(!isDark)}
          language={currentLanguage}
          onChangeLanguage={handleLanguageChange}
          mode={mode}
          onChangeMode={setMode}
          webSearchEnabled={webSearchEnabled}
          onToggleWebSearch={() => setWebSearchEnabled(!webSearchEnabled)}
          selectedModel={selectedModel}
          onChangeModel={handleModelChange}
          onClearAllConversations={handleClearAllConversations}
          conversations={conversations}
        />

        <InstagramReelModal
          isOpen={reelModalOpen}
          onClose={() => setReelModalOpen(false)}
          selectedModel={selectedModel}
          onInsertIntoChat={handleInsertReelReportIntoChat}
        />

        <ReelTruthModal
          isOpen={reelTruthOpen}
          onClose={() => setReelTruthOpen(false)}
          isDark={isDark}
        />

        <ModelInspectorModal
          isOpen={inspectorOpen}
          onClose={() => setInspectorOpen(false)}
          latestTelemetry={latestTelemetry}
        />

        <ImageModal
          imageUrl={modalImage?.url}
          filename={modalImage?.filename}
          onClose={() => setModalImage(null)}
        />
      </Suspense>
    </div>
  );
}
