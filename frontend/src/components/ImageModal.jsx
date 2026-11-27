import React from 'react';
import { X, Download, ExternalLink } from 'lucide-react';

export default function ImageModal({ imageUrl, filename, onClose }) {
  if (!imageUrl) return null;

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-fade-in"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="relative max-w-4xl max-h-[90vh] bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl flex flex-col"
      >
        {/* Top Header */}
        <div className="flex items-center justify-between px-4 py-2.5 bg-slate-950/80 border-b border-slate-800 text-slate-300 text-xs">
          <span className="font-medium truncate max-w-sm">{filename || 'Attached Image'}</span>
          <div className="flex items-center space-x-2">
            <a
              href={imageUrl}
              download={filename || 'image.jpg'}
              target="_blank"
              rel="noreferrer"
              className="p-1 hover:text-white rounded hover:bg-slate-800 transition-colors"
              title="Download image"
            >
              <Download className="w-4 h-4" />
            </a>
            <button
              onClick={onClose}
              className="p-1 hover:text-white rounded hover:bg-slate-800 transition-colors cursor-pointer"
              title="Close"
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
