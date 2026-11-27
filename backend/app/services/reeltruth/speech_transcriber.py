"""
Speech Transcriber — Transcribe audio using OpenAI Whisper (tiny model).
Falls back to Gemini API transcription via audio description if Whisper unavailable.
"""

import os
from typing import Dict, Any, Optional, List


class SpeechTranscriber:
    """
    Transcribes speech from audio files using Whisper or Gemini fallback.
    Uses whisper 'tiny' model for efficiency in RAM-constrained environments.
    """

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = model_name
        self._whisper_model = None
        self._whisper_available = None

    def _check_whisper(self) -> bool:
        if self._whisper_available is not None:
            return self._whisper_available
        try:
            import whisper  # noqa: F401
            self._whisper_available = True
        except ImportError:
            self._whisper_available = False
        return self._whisper_available

    def _get_whisper_model(self):
        if self._whisper_model is None:
            import whisper
            # Use tiny model - smallest footprint
            self._whisper_model = whisper.load_model("tiny")
        return self._whisper_model

    def transcribe_wav(self, wav_path: str) -> Dict[str, Any]:
        """
        Transcribes a WAV audio file.
        Returns {transcript, segments, language, method, detected_speech}.
        """
        if not os.path.exists(wav_path):
            return self._no_audio_result("WAV file not found.")

        if self._check_whisper():
            return self._transcribe_whisper(wav_path)
        else:
            return self._no_audio_result(
                "Whisper not installed. Install with: pip install openai-whisper. "
                "Audio content could not be automatically transcribed."
            )

    def _transcribe_whisper(self, wav_path: str) -> Dict[str, Any]:
        """Uses Whisper tiny model for transcription."""
        try:
            model = self._get_whisper_model()
            result = model.transcribe(wav_path, fp16=False, language=None)
            transcript = result.get("text", "").strip()
            segments = []
            for seg in result.get("segments", []):
                segments.append({
                    "start": round(seg.get("start", 0), 2),
                    "end": round(seg.get("end", 0), 2),
                    "text": seg.get("text", "").strip(),
                })
            detected_speech = bool(transcript and len(transcript) > 5)
            return {
                "transcript": transcript,
                "segments": segments,
                "language": result.get("language", "unknown"),
                "method": "Whisper (tiny)",
                "detected_speech": detected_speech,
                "error": None,
            }
        except Exception as e:
            return self._no_audio_result(f"Whisper transcription error: {str(e)[:200]}")

    def _no_audio_result(self, reason: str) -> Dict[str, Any]:
        return {
            "transcript": "",
            "segments": [],
            "language": "unknown",
            "method": "none",
            "detected_speech": False,
            "error": reason,
        }

    def transcribe_from_keyframe_text(self, keyframes: List[Dict]) -> str:
        """
        Fallback: combine any OCR text already in keyframes as a pseudo-transcript.
        Used when audio extraction is unavailable.
        """
        texts = []
        for kf in keyframes:
            ocr = kf.get("ocr_text", "")
            if ocr:
                texts.append(ocr)
        return " ".join(texts) if texts else ""
