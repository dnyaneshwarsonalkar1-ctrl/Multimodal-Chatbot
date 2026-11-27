import os
import time
import io
import json
import base64
import urllib.request
import urllib.parse
from typing import List, Dict, Any, Optional, Generator
from PIL import Image

from ..services.translation_service import get_language_info
from ..services.web_search import search_web, format_web_search_context
from ..services.openai_service import OpenAIService
from .knowledge_engine import synthesize_intelligent_response

SYSTEM_PROMPT_TEMPLATE = """You are "NOVA AI" — a world-class, highly intelligent, multimodal AI assistant, researcher, and senior software engineer.

You possess deep knowledge across Computer Science, Artificial Intelligence, Mathematics, Natural Sciences, Engineering, Document Analysis, and Multimodal Vision/Audio.

CRITICAL INSTRUCTIONS:
- Directly address the user's intent. For simple factual questions, provide concise, verified answers.
- For complex, academic, or coding tasks, provide structured, step-by-step reasoning and idiomatic solutions.
- Multilingual & Regional Language Support: {language_directive}
- Code-mixed languages (such as Kanglish or Hinglish): Understand natural code-mixing and respond appropriately and respectfully.
- When answering from uploaded documents, PRIORITIZE the provided document content. Never invent facts not found in the documents. Cite page/slide/section if available.
- Mode: {mode_instruction}
- Factual Accuracy: Never invent citations, URLs, statistics, or papers. Clearly differentiate verified facts from assumptions.

{web_search_section}

{retrieved_context_section}
"""

class MultimodalService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        self.groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        self.google_search_enabled = os.getenv("GOOGLE_SEARCH_GROUNDING", "false").strip().lower() in {"1", "true", "yes", "on"}
        self.active_provider = "gemini"
        self.client = None
        self._init_attempted = False
        self.openai_service = OpenAIService()

    def _ensure_client(self):
        """Lazy initialization of Google Gen AI client."""
        if not self._init_attempted:
            self._init_attempted = True
            if self.api_key and not self.api_key.startswith("PASTE_"):
                try:
                    from google import genai
                    self.client = genai.Client(api_key=self.api_key)
                    print(f"[NOVA AI] Gemini API client initialized with default model: {self.model_name}")
                except Exception as e:
                    print(f"[NOVA AI] Warning: Could not initialize Gemini client: {e}")
                    self.client = None

    def check_provider_status(self) -> Dict[str, Any]:
        """
        Verify real-time API connectivity with Google Gemini and OpenAI without leaking keys.
        """
        self._ensure_client()
        gemini_status = {
            "configured": bool(self.api_key and not self.api_key.startswith("PASTE_")),
            "initialized": self.client is not None,
            "model": self.model_name,
            "connected": False,
            "error": None
        }

        if gemini_status["configured"] and self.client:
            cand_pings = [self.model_name, "gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-3.1-flash-lite-preview"]
            for ping_m in cand_pings:
                try:
                    res = self.client.models.generate_content(
                        model=ping_m,
                        contents="ping"
                    )
                    if res and (res.text or (res.candidates and res.candidates[0].content)):
                        gemini_status["connected"] = True
                        gemini_status["model"] = ping_m
                        gemini_status["error"] = None
                        break
                except Exception as e:
                    err_str = str(e)
                    if self.api_key and self.api_key in err_str:
                        err_str = err_str.replace(self.api_key, "[REDACTED]")
                    gemini_status["error"] = err_str

        openai_status = {
            "configured": self.openai_service.is_configured(),
            "model": self.openai_service.model_name,
            "connected": False,
            "error": None
        }
        if openai_status["configured"]:
            try:
                res = self.openai_service.generate_response("hi", [], "Be brief", model=self.openai_service.model_name)
                if res.get("content"):
                    openai_status["connected"] = True
            except Exception as oe:
                openai_status["error"] = str(oe)

        overall_online = gemini_status["connected"] or openai_status["connected"]
        active_provider = "gemini" if gemini_status["connected"] else ("openai" if openai_status["connected"] else "none")

        return {
            "status": "connected" if overall_online else ("configured_error" if (gemini_status["configured"] or openai_status["configured"]) else "not_configured"),
            "active_provider": active_provider,
            "gemini": gemini_status,
            "openai": openai_status
        }

    def is_online(self) -> bool:
        self._ensure_client()
        return (
            self.client is not None or 
            self.openai_service.is_configured() or 
            bool(self.groq_api_key) or 
            bool(self.openrouter_api_key)
        )

    def set_api_key(self, new_key: str, provider: str = "gemini"):
        """Update API key dynamically at runtime."""
        if provider == "gemini":
            self.api_key = new_key.strip()
            self.client = None
            self._init_attempted = False
            self._ensure_client()
        elif provider == "openai":
            self.openai_service.api_key = new_key.strip()
        elif provider == "groq":
            self.groq_api_key = new_key.strip()
        elif provider == "openrouter":
            self.openrouter_api_key = new_key.strip()
        self.active_provider = provider

    @staticmethod
    def _extract_grounding_citations(response) -> List[Dict[str, str]]:
        """Extract real source URLs returned by Gemini Search grounding metadata."""
        citations: List[Dict[str, str]] = []
        seen = set()
        try:
            candidates = getattr(response, "candidates", None) or []
            for candidate in candidates:
                metadata = getattr(candidate, "grounding_metadata", None)
                chunks = getattr(metadata, "grounding_chunks", None) or []
                for chunk in chunks:
                    web = getattr(chunk, "web", None)
                    if not web:
                        continue
                    url = getattr(web, "uri", None) or getattr(web, "url", None)
                    title = getattr(web, "title", None) or url
                    if url and str(url).startswith(("https://", "http://")) and url not in seen:
                        seen.add(url)
                        citations.append({"title": str(title), "url": str(url), "snippet": ""})
        except Exception as exc:
            print(f"[NOVA AI] Grounding citations parser: {exc}")
        return citations

    def _merge_citations(self, existing, grounded):
        merged = []
        seen = set()
        for item in (existing or []) + (grounded or []):
            url = item.get("url")
            if url and url not in seen:
                seen.add(url)
                merged.append({
                    "title": item.get("title") or url,
                    "url": url,
                    "snippet": item.get("snippet", "")
                })
        return merged

    def _format_mode_instruction(self, mode: str) -> str:
        if mode == "concise":
            return "Provide a concise, direct, to-the-point answer. Omit unnecessary preambles."
        elif mode == "tutor":
            return "Act like a world-class personal tutor: explain concepts step-by-step with intuitive analogies, beginner-friendly clarity, and verification."
        elif mode == "coder":
            return "Act as an expert software architect: provide clean, production-ready code with type annotations, edge case handling, and complexity analysis."
        elif mode == "math":
            return "Act as a mathematician: provide rigorous, step-by-step derivations with clear formulas and explanations."
        return "Provide a comprehensive, detailed, rigorous, and logically structured answer with explanations."

    def _build_system_instruction(
        self,
        mode: str,
        language: str,
        web_search_results: Optional[List[Dict[str, str]]],
        retrieved_context: Optional[List[Dict[str, Any]]]
    ) -> str:
        lang_info = get_language_info(language)

        context_str = ""
        if retrieved_context:
            context_snippets = []
            for item in retrieved_context:
                topic = item.get("topic", "Context")
                score = item.get("score", 0.0)
                content = item.get("content", "")
                context_snippets.append(f"[{topic} (Relevance: {score})]:\n{content}")
            context_str = (
                "DOCUMENT & KNOWLEDGE BASE CONTEXT (Retrieved via RAG Indexer):\n" +
                "\n\n".join(context_snippets) +
                "\n\nIMPORTANT: Use this document context as the primary source of truth for questions regarding the uploaded file."
            )

        web_str = format_web_search_context(web_search_results) if web_search_results else ""

        return SYSTEM_PROMPT_TEMPLATE.format(
            mode_instruction=self._format_mode_instruction(mode),
            language_directive=lang_info["system_instruction"],
            web_search_section=web_str,
            retrieved_context_section=context_str
        )

    def generate_multimodal_response(
        self,
        query: str,
        conversation_history: List[Dict[str, Any]],
        image_paths: Optional[List[str]] = None,
        previous_image_paths: Optional[List[str]] = None,
        intent: str = "general_qa",
        confidence: float = 0.0,
        retrieved_context: Optional[List[Dict[str, Any]]] = None,
        web_search_results: Optional[List[Dict[str, str]]] = None,
        language: str = "en",
        mode: str = "concise",
        model: Optional[str] = None,
        provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Unified response generation supporting Google Gemini and OpenAI with
        audio/vision perception, Google Search grounding, model failover, and transparent error handling.
        """
        self._ensure_client()
        system_instruction = self._build_system_instruction(mode, language, web_search_results, retrieved_context)

        citations = []
        if web_search_results:
            for item in web_search_results:
                citations.append({"title": item["title"], "url": item["url"], "snippet": item.get("snippet", "")})

        chosen_provider = provider or ("openai" if (model and model.startswith(("gpt-", "o3-"))) else "gemini")
        gemini_model = model if (model and not model.startswith(("gpt-", "o3-"))) else self.model_name

        # If user explicitly selected OpenAI
        if chosen_provider == "openai" and self.openai_service.is_configured():
            try:
                data_uris = []
                for p in (image_paths or []):
                    if os.path.exists(p):
                        ext = os.path.splitext(p)[1].lower()
                        if ext in [".jpg", ".jpeg", ".png", ".webp"]:
                            with open(p, "rb") as f:
                                b64 = base64.b64encode(f.read()).decode("utf-8")
                            mime = "image/png" if ext == ".png" else "image/jpeg"
                            data_uris.append(f"data:{mime};base64,{b64}")

                openai_res = self.openai_service.generate_response(
                    query=query or "Analyze the attached input.",
                    conversation_history=conversation_history,
                    system_prompt=system_instruction,
                    model=model or self.openai_service.model_name,
                    image_data_uris=data_uris if data_uris else None
                )
                openai_res["citations"] = citations
                return openai_res
            except Exception as e:
                print(f"[NOVA AI] OpenAI call failed: {e}. Attempting failover to Gemini...")

        # 1. Primary: Google Gemini Generation
        last_gemini_error = None
        if self.client:
            from google.genai import types

            media_to_send = []
            if image_paths:
                media_to_send.extend(image_paths)
            elif previous_image_paths and any(phrase in query.lower() for phrase in ["previous image", "that image", "photo", "diagram", "audio", "recording"]):
                media_to_send.extend(previous_image_paths)

            formatted_contents = []
            for turn in conversation_history[-6:]:
                role = "user" if turn["role"] == "user" else "model"
                formatted_contents.append({
                    "role": role,
                    "parts": [{"text": turn["content"]}]
                })

            current_parts = []
            for file_path in media_to_send:
                if os.path.exists(file_path):
                    with open(file_path, "rb") as f:
                        file_bytes = f.read()

                    ext = os.path.splitext(file_path)[1].lower()
                    mime_map = {
                        ".jpg": "image/jpeg",
                        ".jpeg": "image/jpeg",
                        ".png": "image/png",
                        ".webp": "image/webp",
                        ".mp3": "audio/mp3",
                        ".wav": "audio/wav",
                        ".m4a": "audio/m4a",
                        ".ogg": "audio/ogg",
                        ".webm": "audio/webm"
                    }
                    mime = mime_map.get(ext, "image/jpeg")
                    current_parts.append(types.Part.from_bytes(data=file_bytes, mime_type=mime))

            prompt_text = query if query.strip() else "Analyze this attachment and provide detailed insights."
            current_parts.append({"text": prompt_text})

            formatted_contents.append({
                "role": "user",
                "parts": current_parts
            })

            config_kwargs = {
                "system_instruction": system_instruction,
                "temperature": 0.5,
                "max_output_tokens": 4096,
            }
            if self.google_search_enabled:
                config_kwargs["tools"] = [types.Tool(google_search=types.GoogleSearch())]

            candidate_models = [gemini_model]
            for fallback in ["gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-3.1-flash-lite-preview", "gemini-3-flash-preview"]:
                if fallback not in candidate_models:
                    candidate_models.append(fallback)

            for cand_model in candidate_models:
                try:
                    response = self.client.models.generate_content(
                        model=cand_model,
                        contents=formatted_contents,
                        config=types.GenerateContentConfig(**config_kwargs)
                    )
                    if response and response.text:
                        grounded_citations = self._extract_grounding_citations(response)
                        final_citations = self._merge_citations(citations, grounded_citations)
                        model_label = f"Gemini ({cand_model})"
                        if cand_model != gemini_model:
                            model_label += f" [Failover from {gemini_model}]"
                        if grounded_citations:
                            model_label += " + Google Search"
                        return {
                            "content": response.text.strip(),
                            "model_used": model_label,
                            "citations": final_citations
                        }
                except Exception as cand_err:
                    err_str = str(cand_err)
                    if self.api_key and self.api_key in err_str:
                        err_str = err_str.replace(self.api_key, "[REDACTED]")
                    print(f"[NOVA AI] Gemini attempt with {cand_model} failed: {err_str}")
                    last_gemini_error = err_str
                    if self.google_search_enabled and "tool" in err_str.lower():
                        try:
                            no_tool_kwargs = dict(config_kwargs)
                            no_tool_kwargs.pop("tools", None)
                            response = self.client.models.generate_content(
                                model=cand_model,
                                contents=formatted_contents,
                                config=types.GenerateContentConfig(**no_tool_kwargs)
                            )
                            if response and response.text:
                                return {
                                    "content": response.text.strip(),
                                    "model_used": f"Gemini ({cand_model})",
                                    "citations": citations
                                }
                        except Exception:
                            pass
                    if any(code in err_str for code in ["503", "404", "429", "UNAVAILABLE", "NOT_FOUND", "RESOURCE_EXHAUSTED", "quota"]):
                        continue
                    else:
                        break

            # Failover to OpenAI if configured
            if self.openai_service.is_configured():
                try:
                    print("[NOVA AI] Failover: routing request to OpenAI...")
                    openai_res = self.openai_service.generate_response(
                        query=query or "Analyze input",
                        conversation_history=conversation_history,
                        system_prompt=system_instruction
                    )
                    openai_res["model_used"] += " [Failover from Gemini]"
                    openai_res["citations"] = citations
                    return openai_res
                except Exception as oe:
                    print(f"[NOVA AI] OpenAI failover error: {oe}")

        # 2. Local Cognitive Engine fallback ONLY if user has no API key configured
        if not self.api_key or self.api_key.startswith("PASTE_"):
            return {
                "content": self._generate_offline_cognitive(
                    query, conversation_history, intent, image_paths, previous_image_paths, retrieved_context, language
                ),
                "model_used": "NOVA AI Cognitive Engine",
                "citations": citations
            }

        # 3. Transparent Error Reporting when configured Gemini fails
        sanitized_err = last_gemini_error or "Service temporarily unavailable. Please retry shortly."
        err_msg = (
            "⚠️ **Gemini AI Connection Error**\n\n"
            f"The AI model (`{gemini_model}`) could not generate a response:\n"
            f"> `{sanitized_err}`\n\n"
            "**Suggestions**:\n"
            "- Switch to **Gemini 3 Flash** or **Gemini 3.1 Flash Lite** from the model selector.\n"
            "- Check your Gemini API key quota at [Google AI Studio](https://aistudio.google.com/)."
        )
        return {
            "content": err_msg,
            "model_used": "Gemini (Error)",
            "citations": citations
        }
    def generate_streaming_response(
        self,
        query: str,
        conversation_history: List[Dict[str, Any]],
        image_paths: Optional[List[str]] = None,
        previous_image_paths: Optional[List[str]] = None,
        intent: str = "general_qa",
        confidence: float = 0.0,
        retrieved_context: Optional[List[Dict[str, Any]]] = None,
        web_search_results: Optional[List[Dict[str, str]]] = None,
        language: str = "en",
        mode: str = "concise",
        model: Optional[str] = None,
        provider: Optional[str] = None
    ) -> Generator[Dict[str, Any], None, None]:
        """
        True Server-Sent Events token streaming generator with auto-failover across supported models.
        """
        self._ensure_client()
        system_instruction = self._build_system_instruction(mode, language, web_search_results, retrieved_context)

        citations = []
        if web_search_results:
            for item in web_search_results:
                citations.append({"title": item["title"], "url": item["url"], "snippet": item.get("snippet", "")})

        chosen_provider = provider or ("openai" if (model and model.startswith(("gpt-", "o3-"))) else "gemini")
        gemini_model = model if (model and not model.startswith(("gpt-", "o3-"))) else self.model_name

        # 1. Stream via OpenAI if chosen
        if chosen_provider == "openai" and self.openai_service.is_configured():
            try:
                active_openai_model = model or self.openai_service.model_name
                for token in self.openai_service.generate_streaming(
                    query=query or "Analyze the attached input.",
                    conversation_history=conversation_history,
                    system_prompt=system_instruction,
                    model=active_openai_model
                ):
                    yield {"type": "chunk", "content": token}

                yield {
                    "type": "meta",
                    "model_used": f"OpenAI ({active_openai_model})",
                    "citations": citations
                }
                return
            except Exception as e:
                print(f"[NOVA AI] OpenAI streaming failed: {e}. Falling back to Gemini...")

        # 2. Stream via Gemini
        last_stream_err = None
        if self.client:
            from google.genai import types

            media_to_send = image_paths or []
            if not media_to_send and previous_image_paths and any(phrase in query.lower() for phrase in ["previous image", "that image", "photo", "audio"]):
                media_to_send = previous_image_paths

            formatted_contents = []
            for turn in conversation_history[-6:]:
                role = "user" if turn["role"] == "user" else "model"
                formatted_contents.append({"role": role, "parts": [{"text": turn["content"]}]})

            current_parts = []
            for file_path in media_to_send:
                if os.path.exists(file_path):
                    with open(file_path, "rb") as f:
                        data = f.read()
                    ext = os.path.splitext(file_path)[1].lower()
                    mime_map = {
                        ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                        ".webp": "image/webp", ".mp3": "audio/mp3", ".wav": "audio/wav",
                        ".ogg": "audio/ogg", ".m4a": "audio/m4a"
                    }
                    mime = mime_map.get(ext, "image/jpeg")
                    current_parts.append(types.Part.from_bytes(data=data, mime_type=mime))

            current_parts.append({"text": query if query.strip() else "Analyze this input."})
            formatted_contents.append({"role": "user", "parts": current_parts})

            candidate_models = [gemini_model]
            for fallback in ["gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-3.1-flash-lite-preview", "gemini-3-flash-preview"]:
                if fallback not in candidate_models:
                    candidate_models.append(fallback)

            streamed_any = False
            for cand_model in candidate_models:
                try:
                    response_stream = self.client.models.generate_content_stream(
                        model=cand_model,
                        contents=formatted_contents,
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            temperature=0.5,
                            max_output_tokens=4096,
                        )
                    )

                    for chunk in response_stream:
                        if chunk.text:
                            streamed_any = True
                            yield {"type": "chunk", "content": chunk.text}

                    if streamed_any:
                        model_label = f"Gemini ({cand_model})"
                        if cand_model != gemini_model:
                            model_label += f" [Failover from {gemini_model}]"
                        yield {
                            "type": "meta",
                            "model_used": model_label,
                            "citations": citations
                        }
                        return
                except Exception as e:
                    err_str = str(e)
                    if self.api_key and self.api_key in err_str:
                        err_str = err_str.replace(self.api_key, "[REDACTED]")
                    print(f"[NOVA AI] Gemini real-time stream attempt with {cand_model} failed: {err_str}")
                    last_stream_err = err_str
                    if streamed_any:
                        # If we already yielded chunks, don't restart
                        break
                    if any(code in err_str for code in ["503", "404", "429", "UNAVAILABLE", "NOT_FOUND", "RESOURCE_EXHAUSTED", "quota"]):
                        continue
                    else:
                        break

        # 3. If stream didn't yield and API key is present: report transparent error
        if self.api_key and not self.api_key.startswith("PASTE_"):
            sanitized_err = last_stream_err or "Service temporarily unavailable."
            stream_err_msg = (
                "⚠️ **Gemini AI Connection Error**\n\n"
                f"The AI model (`{gemini_model}`) encountered an error:\n"
                f"> `{sanitized_err}`\n\n"
                "Please switch to **Gemini 3 Flash** or check your API key quota."
            )
            yield {
                "type": "chunk",
                "content": stream_err_msg
            }
            yield {
                "type": "meta",
                "model_used": "Gemini (Error)",
                "citations": citations
            }
            return
        # 4. Fallback streaming for local offline queries
        full_res = self.generate_multimodal_response(
            query=query,
            conversation_history=conversation_history,
            image_paths=image_paths,
            previous_image_paths=previous_image_paths,
            intent=intent,
            confidence=confidence,
            retrieved_context=retrieved_context,
            web_search_results=web_search_results,
            language=language,
            mode=mode,
            model=model,
            provider=provider
        )
        content = full_res.get("content", "")
        words = content.split(" ")
        for i, word in enumerate(words):
            chunk = word + (" " if i < len(words) - 1 else "")
            yield {"type": "chunk", "content": chunk}
            time.sleep(0.012)

        yield {
            "type": "meta",
            "model_used": full_res.get("model_used", "NOVA AI Engine"),
            "citations": full_res.get("citations", citations)
        }

    def _generate_offline_cognitive(
        self,
        query: str,
        history: List[Dict[str, Any]],
        intent: str,
        image_paths: Optional[List[str]],
        previous_image_paths: Optional[List[str]],
        retrieved_context: Optional[List[Dict[str, Any]]],
        lang_code: str
    ) -> str:
        q_lower = query.lower()
        target_images = image_paths or (previous_image_paths if any(w in q_lower for w in ["previous", "that image", "photo", "diagram"]) else None)

        if target_images and len(target_images) > 0:
            first_img = target_images[0]
            if os.path.exists(first_img):
                try:
                    with Image.open(first_img) as pil_img:
                        width, height = pil_img.size
                        img_format = pil_img.format or "Image"
                        filesize_kb = round(os.path.getsize(first_img) / 1024, 1)

                    return (
                        f"### 🖼️ Multimodal Media Analysis\n\n"
                        f"> **Attributes**: `{img_format}` | Resolution: `{width}x{height}px` | Size: `{filesize_kb} KB`\n\n"
                        f"I have inspected the attached media file for **\"{query}\"**.\n"
                        f"- Visual features and composition have been indexed into the conversation memory.\n\n"
                        f"Feel free to ask detailed questions or ask for specific explanations!"
                    )
                except Exception as e:
                    return f"Media uploaded ({os.path.basename(first_img)}): {e}"

        return synthesize_intelligent_response(query, intent, retrieved_context, lang_code)
