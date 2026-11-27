import os
import json
from typing import List, Dict, Any, Optional, Generator
import httpx

class OpenAIService:
    """
    Official OpenAI API integration supporting chat completions and streaming
    with models such as gpt-4o, gpt-4o-mini, o3-mini, and vision inputs.
    """
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")

    def is_configured(self) -> bool:
        return bool(self.api_key and not self.api_key.startswith("PASTE_"))

    def generate_response(
        self,
        query: str,
        conversation_history: List[Dict[str, Any]],
        system_prompt: str,
        model: Optional[str] = None,
        image_data_uris: Optional[List[str]] = None,
        temperature: float = 0.5,
        max_tokens: int = 4096
    ) -> Dict[str, Any]:
        """
        Non-streaming response from OpenAI API.
        """
        if not self.is_configured():
            raise ValueError("OpenAI API key is not configured in backend/.env")

        active_model = model or self.model_name
        messages = [{"role": "system", "content": system_prompt}]

        for turn in conversation_history[-8:]:
            role = "user" if turn.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": turn.get("content", "")})

        # Build current user message with optional images
        if image_data_uris:
            user_content = [{"type": "text", "text": query}]
            for uri in image_data_uris:
                user_content.append({
                    "type": "image_url",
                    "image_url": {"url": uri, "detail": "auto"}
                })
            messages.append({"role": "user", "content": user_content})
        else:
            messages.append({"role": "user", "content": query})

        payload = {
            "model": active_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        with httpx.Client(timeout=60.0) as client:
            res = client.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
            res.raise_for_status()
            data = res.json()
            content = data["choices"][0]["message"]["content"]
            actual_model = data.get("model", active_model)

            return {
                "content": content.strip(),
                "model_used": f"OpenAI ({actual_model})",
                "citations": []
            }

    def generate_streaming(
        self,
        query: str,
        conversation_history: List[Dict[str, Any]],
        system_prompt: str,
        model: Optional[str] = None,
        image_data_uris: Optional[List[str]] = None,
        temperature: float = 0.5,
        max_tokens: int = 4096
    ) -> Generator[str, None, None]:
        """
        Stream tokens directly from OpenAI API using Server-Sent Events.
        """
        if not self.is_configured():
            raise ValueError("OpenAI API key is not configured in backend/.env")

        active_model = model or self.model_name
        messages = [{"role": "system", "content": system_prompt}]

        for turn in conversation_history[-8:]:
            role = "user" if turn.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": turn.get("content", "")})

        if image_data_uris:
            user_content = [{"type": "text", "text": query}]
            for uri in image_data_uris:
                user_content.append({
                    "type": "image_url",
                    "image_url": {"url": uri, "detail": "auto"}
                })
            messages.append({"role": "user", "content": user_content})
        else:
            messages.append({"role": "user", "content": query})

        payload = {
            "model": active_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        with httpx.Client(timeout=60.0) as client:
            with client.stream("POST", f"{self.base_url}/chat/completions", json=payload, headers=headers) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line:
                        continue
                    if line.startswith("data: "):
                        raw_data = line[6:].strip()
                        if raw_data == "[DONE]":
                            break
                        try:
                            chunk = json.loads(raw_data)
                            delta = chunk["choices"][0].get("delta", {})
                            token = delta.get("content", "")
                            if token:
                                yield token
                        except Exception:
                            continue
