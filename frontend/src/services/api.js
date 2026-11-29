const API_BASE = (
  import.meta.env.VITE_API_URL ||
  'https://multimodal-chatgpt.onrender.com/api'
).replace(/\/+$/, '');

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}

export async function fetchSettings() {
  const res = await fetch(`${API_BASE}/settings`);
  return res.json();
}

export async function updateApiKey(apiKey, model = 'gemini-3.8-flash', groqKey = '', openrouterKey = '') {
  const res = await fetch(`${API_BASE}/settings/api-key`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      api_key: apiKey,
      model,
      groq_key: groqKey,
      openrouter_key: openrouterKey
    }),
  });
  if (!res.ok) throw new Error('Failed to update credentials');
  return res.json();
}

export async function fetchLanguages() {
  const res = await fetch(`${API_BASE}/languages`);
  return res.json();
}

export async function fetchConversations() {
  const res = await fetch(`${API_BASE}/conversations`);
  if (!res.ok) throw new Error('Failed to fetch conversations');
  return res.json();
}

export async function searchConversations(query) {
  const res = await fetch(`${API_BASE}/conversations/search?q=${encodeURIComponent(query)}`);
  if (!res.ok) throw new Error('Failed to search conversations');
  return res.json();
}

export async function saveConversationMessage(convId, role, content, modelUsed = null) {
  const res = await fetch(`${API_BASE}/conversations/${convId}/messages`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ role, content, model_used: modelUsed }),
  });
  if (!res.ok) throw new Error('Failed to save message');
  return res.json();
}

export async function createConversation(title = 'New Conversation') {
  const res = await fetch(`${API_BASE}/conversations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  });
  if (!res.ok) throw new Error('Failed to create conversation');
  return res.json();
}

export async function getConversation(id) {
  const res = await fetch(`${API_BASE}/conversations/${id}`);
  if (!res.ok) throw new Error('Failed to load conversation');
  return res.json();
}

export async function updateConversation(id, data) {
  const res = await fetch(`${API_BASE}/conversations/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to update conversation');
  return res.json();
}

export async function deleteConversation(id) {
  const res = await fetch(`${API_BASE}/conversations/${id}`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to delete conversation');
  return res.json();
}

export async function clearAllConversations() {
  const res = await fetch(`${API_BASE}/conversations`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to clear conversations');
  return res.json();
}

export async function clearConversationMessages(id) {
  const res = await fetch(`${API_BASE}/conversations/${id}/messages`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to clear messages');
  return res.json();
}

export async function sendMessage({
  conversation_id,
  message,
  language = 'en',
  mode = 'concise',
  web_search = false,
  model = null,
  provider = null,
  files = []
}) {
  if (files && files.length > 0) {
    const formData = new FormData();
    formData.append('message', message || '');
    if (conversation_id) formData.append('conversation_id', conversation_id);
    formData.append('language', language);
    formData.append('mode', mode);
    formData.append('web_search', web_search ? 'true' : 'false');
    if (model) formData.append('model', model);
    if (provider) formData.append('provider', provider);

    for (const file of files) {
      formData.append('files', file);
    }

    const res = await fetch(`${API_BASE}/chat/multimodal`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Multimodal message failed');
    }
    return res.json();
  }

  // Pure text chat
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ conversation_id, message, language, mode, web_search, model, provider }),
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to send message');
  }
  return res.json();
}

export async function streamChatMessage({
  conversation_id,
  message,
  language = 'en',
  mode = 'concise',
  web_search = false,
  model = null,
  provider = null,
  onChunk,
  onDone,
  onError,
  signal
}) {
  try {
    const res = await fetch(`${API_BASE}/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ conversation_id, message, language, mode, web_search, model, provider }),
      signal
    });

    if (!res.ok) {
      const errJson = await res.json().catch(() => ({}));
      throw new Error(errJson.detail || 'Stream request failed');
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n\n');
      buffer = lines.pop(); // keep last incomplete line

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const raw = line.slice(6).trim();
          if (raw) {
            try {
              const data = JSON.parse(raw);
              if (data.type === 'chunk') {
                onChunk && onChunk(data.content);
              } else if (data.type === 'done') {
                onDone && onDone(data);
              } else if (data.type === 'error') {
                onError && onError(data.message);
              }
            } catch (e) {
              console.warn('Failed to parse SSE line:', raw);
            }
          }
        }
      }
    }
  } catch (err) {
    if (err.name === 'AbortError') {
      console.log('Stream generation aborted by user.');
    } else {
      onError && onError(err.message || 'Stream connection failed');
    }
  }
}

export async function submitFeedback(message_id, feedback) {
  const res = await fetch(`${API_BASE}/chat/feedback`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message_id, feedback }),
  });
  if (!res.ok) throw new Error('Failed to submit feedback');
  return res.json();
}

export async function inspectIntent(text) {
  const res = await fetch(`${API_BASE}/inspect-intent`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error('Failed to inspect intent');
  return res.json();
}

export async function uploadDocument(conv_id, file) {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE}/conversations/${conv_id}/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Document upload failed');
  }
  return res.json();
}

export async function analyzeReelUrl(url, model = 'gemini-3.5-flash-lite') {
  const res = await fetch(`${API_BASE}/reel/analyze-url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, model }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to analyze Instagram Reel URL');
  }
  return res.json();
}

export async function analyzeReelVideo(file, model = 'gemini-3.5-flash-lite') {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('model', model);

  const res = await fetch(`${API_BASE}/reel/analyze-video`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to process Reel video upload');
  }
  return res.json();
}

export async function fetchReelStatus() {
  const res = await fetch(`${API_BASE}/reel/status`);
  if (!res.ok) throw new Error('Failed to fetch Reel Analyzer status');
  return res.json();
}

// ============================================================
// ReelTruth Intelligence Engine — NOVA AI 3.0
// ============================================================

export async function startReelTruthAnalysis(url) {
  const res = await fetch(`${API_BASE}/reeltruth/analyze-url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to start ReelTruth analysis');
  }
  return res.json();
}

export async function uploadReelTruthVideo(file, platform = 'uploaded', url = '') {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('platform', platform);
  formData.append('url', url);
  const res = await fetch(`${API_BASE}/reeltruth/upload-video`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to upload video for ReelTruth analysis');
  }
  return res.json();
}

export async function getReelTruthStatus(jobId) {
  const res = await fetch(`${API_BASE}/reeltruth/status/${jobId}`);
  if (!res.ok) throw new Error('Failed to get ReelTruth job status');
  return res.json();
}

export async function getReelTruthReport(jobId) {
  const res = await fetch(`${API_BASE}/reeltruth/report/${jobId}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to get ReelTruth report');
  }
  return res.json();
}

export async function getReelTruthHistory() {
  const res = await fetch(`${API_BASE}/reeltruth/history`);
  if (!res.ok) throw new Error('Failed to fetch ReelTruth history');
  return res.json();
}

export async function verifyReelTruthClaim(claim) {
  const res = await fetch(`${API_BASE}/reeltruth/verify-claim?claim=${encodeURIComponent(claim)}`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Claim verification failed');
  return res.json();
}


