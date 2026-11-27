import React, { useState, useEffect } from 'react';
import { X, Key, CheckCircle, ExternalLink, Sparkles, Shield, Zap } from 'lucide-react';
import { fetchSettings, updateApiKey } from '../services/api';

export default function ApiKeyModal({ isOpen, onClose, onSettingsUpdated }) {
  const [apiKey, setApiKey] = useState('');
  const [model, setModel] = useState('gemini-3.8-flash');
  const [loading, setLoading] = useState(false);
  const [settings, setSettings] = useState(null);
  const [savedSuccess, setSavedSuccess] = useState(false);

  useEffect(() => {
    if (isOpen) {
      fetchSettings().then(data => {
        setSettings(data);
        if (data.active_model) setModel(data.active_model);
      }).catch(console.error);
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setSavedSuccess(false);

    try {
      const res = await updateApiKey(apiKey, model);
      setSavedSuccess(true);
      setApiKey('');
      const updated = await fetchSettings();
      setSettings(updated);
      if (onSettingsUpdated) onSettingsUpdated(updated);
      setTimeout(() => {
        setSavedSuccess(false);
      }, 3000);
    } catch (err) {
      alert(err.message || 'Failed to update key');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-xs animate-fade-in">
      <div className="relative w-full max-w-md bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-2xl overflow-hidden flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/80">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white shadow-xs">
              <Key className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-800 dark:text-slate-100 flex items-center space-x-2">
                <span>Free Generative AI API Settings</span>
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Connect Google Gemini for live multimodal text & vision answers
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-5 space-y-4 text-xs text-slate-700 dark:text-slate-300">
          {/* Current status pill */}
          <div className="p-3 rounded-xl bg-slate-100 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between">
            <span className="text-slate-500">Active Engine:</span>
            <span className="font-semibold flex items-center space-x-1.5">
              <span className={`w-2 h-2 rounded-full ${settings?.is_online ? 'bg-emerald-500 animate-pulse' : 'bg-indigo-500'}`} />
              <span className="text-slate-900 dark:text-slate-100">
                {settings?.is_online ? 'Google Gemini 2.5 (Online)' : 'IntelliBot Cognitive Engine + Free Generation'}
              </span>
            </span>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-3">
            <div>
              <label className="block font-semibold text-slate-800 dark:text-slate-200 mb-1">
                Google Gemini API Key (100% Free Tier):
              </label>
              <input
                type="password"
                placeholder={settings?.masked_key ? `Configured (${settings.masked_key})` : "Paste AIzaSy... key here"}
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs focus:outline-none focus:border-indigo-500 font-mono"
              />
              <div className="flex items-center justify-between mt-1 text-[11px] text-slate-500">
                <span>Free-tier limits vary by model and feature</span>
                <a
                  href="https://aistudio.google.com/app/apikey"
                  target="_blank"
                  rel="noreferrer"
                  className="text-indigo-600 dark:text-indigo-400 hover:underline flex items-center space-x-1 font-medium"
                >
                  <span>Get Free Key at Google AI Studio</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </div>

            <div>
              <label className="block font-semibold text-slate-800 dark:text-slate-200 mb-1">
                Select Model:
              </label>
              <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs focus:outline-none focus:border-indigo-500 cursor-pointer"
              >
                <option value="gemini-3.8-flash">Gemini 2.5 Flash (Recommended - Multimodal Text & Vision)</option>
              </select>
            </div>

            {savedSuccess && (
              <div className="p-2.5 rounded-lg bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 text-emerald-700 dark:text-emerald-300 flex items-center space-x-2 text-xs font-medium">
                <CheckCircle className="w-4 h-4 shrink-0" />
                <span>API key saved successfully! Gemini 2.5 is now active.</span>
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !apiKey.trim()}
              className="w-full py-2.5 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-semibold text-xs transition-all shadow-md shadow-indigo-600/25 cursor-pointer flex items-center justify-center space-x-1.5"
            >
              <Zap className="w-3.5 h-3.5" />
              <span>{loading ? 'Validating...' : 'Activate Gemini API'}</span>
            </button>
          </form>

          {/* Privacy note */}
          <div className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-950/50 border border-slate-200/60 dark:border-slate-800/60 text-[11px] text-slate-500 flex items-start space-x-2">
            <Shield className="w-3.5 h-3.5 text-indigo-500 shrink-0 mt-0.5" />
            <span>
              Your API key is stored securely in your local environment file (`backend/.env`) and is never sent to any third party.
            </span>
          </div>
        </div>

        {/* Footer */}
        <div className="px-5 py-3 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/80 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-white text-xs font-medium cursor-pointer"
          >
            Done
          </button>
        </div>
      </div>
    </div>
  );
}
