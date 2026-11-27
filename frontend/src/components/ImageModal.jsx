import React from 'react';
import { X, Download, ExternalLink } from 'lucide-react';

export default function ImageModal({ imageUrl, filename, onClose }) {
  if (!imageUrl) return null;

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center p-2 sm:p-4 bg-black/80 backdrop-blur-sm animate-fade-in"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="relative w-full max-w-[96vw] sm:max-w-4xl max-h-[92dvh] bg-white dark:bg-slate-900 border border-neutral-200 dark:border-slate-800 rounded-2xl overflow-hidden shadow-2xl flex flex-col"
      >
        {/* Top Header */}
        <div className="flex items-center justify-between px-3.5 sm:px-4 py-2.5 bg-neutral-50 dark:bg-slate-950/80 border-b border-neutral-200 dark:border-slate-800 text-neutral-700 dark:text-slate-300 text-xs">
          <span className="font-medium truncate max-w-[200px] sm:max-w-sm">{filename || 'Attached Image'}</span>
          <div className="flex items-center space-x-1 sm:space-x-2 shrink-0">
            <a
              href={imageUrl}
              download={filename || 'image.jpg'}
              target="_blank"
              rel="noreferrer"
              className="p-2 hover:text-neutral-900 dark:hover:text-white rounded-lg hover:bg-neutral-200 dark:hover:bg-slate-800 transition-colors"
              title="Download image"
              aria-label="Download image"
            >
              <Download className="w-4 h-4" />
            </a>
            <button
              onClick={onClose}
              className="p-2 hover:text-neutral-900 dark:hover:text-white rounded-lg hover:bg-neutral-200 dark:hover:bg-slate-800 transition-colors cursor-pointer"
              title="Close"
              aria-label="Close image preview"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Image Display */}
        <div className="p-2 flex items-center justify-center bg-black/40 overflow-auto">
          <img
            src={imageUrl}
            alt={filename || 'Zoomed view'}
            className="max-h-[80vh] max-w-full object-contain rounded-lg"
          />
        </div>
      </div>
    </div>
  );
}
