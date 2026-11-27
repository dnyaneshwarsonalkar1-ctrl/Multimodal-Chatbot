import os
from typing import Optional
from fastapi import APIRouter
from pydantic import BaseModel
from ..schemas.ml import IntentInspectionRequest, IntentInspectionResponse
from .chat import get_pipeline
from ..services.translation_service import SUPPORTED_LANGUAGES

router = APIRouter(prefix="/api", tags=["Machine Learning & Settings"])

class ApiKeyUpdateRequest(BaseModel):
    api_key: str
    model: str = "gemini-3.8-flash"
    provider: Optional[str] = "gemini"
    groq_key: Optional[str] = None
    openrouter_key: Optional[str] = None

@router.get("/health")
def health_check():
    pipeline = get_pipeline()
    gemini_model = pipeline.multimodal_service.model_name
    pipeline.multimodal_service._ensure_client()
    gemini_ready = pipeline.multimodal_service.client is not None

    return {
        "status": "healthy",
        "app_name": "NOVA AI",
        "version": "2.5.0 (Multimodal Vision, Web Search & ML)",
        "ml_intent_classifier": pipeline.intent_classifier.is_trained,
        "kb_indexed": pipeline.kb_search.is_indexed,
        "gemini_online": gemini_ready,
        "active_model": gemini_model,
        "vision_supported": gemini_ready,
        "web_search_available": pipeline.multimodal_service.google_search_enabled and gemini_ready,
        "google_search_grounding": pipeline.multimodal_service.google_search_enabled,
        "supported_languages": list(SUPPORTED_LANGUAGES.keys())
    }

@router.get("/languages")
def get_languages():
    return SUPPORTED_LANGUAGES

@router.get("/settings")
def get_settings():
    pipeline = get_pipeline()
    key = pipeline.multimodal_service.api_key
    masked_key = f"{key[:6]}...{key[-4:]}" if len(key) > 10 else ("Configured" if key else "")
    groq_configured = bool(pipeline.multimodal_service.groq_api_key)
    openrouter_configured = bool(pipeline.multimodal_service.openrouter_api_key)

    return {
        "gemini_configured": bool(key),
        "masked_key": masked_key,
        "active_model": pipeline.multimodal_service.model_name,
        "groq_configured": groq_configured,
        "openrouter_configured": openrouter_configured,
        "is_online": pipeline.multimodal_service.is_online(),
        "free_cloud_generation": False,
        "web_search_enabled": pipeline.multimodal_service.google_search_enabled,
        "google_search_grounding": pipeline.multimodal_service.google_search_enabled
    }

@router.post("/settings/api-key")
def update_api_key_endpoint(req: ApiKeyUpdateRequest):
    pipeline = get_pipeline()
    if req.api_key:
        pipeline.multimodal_service.set_api_key(req.api_key, provider="gemini")
    if req.groq_key:
        pipeline.multimodal_service.set_api_key(req.groq_key, provider="groq")
    if req.openrouter_key:
        pipeline.multimodal_service.set_api_key(req.openrouter_key, provider="openrouter")
    if req.model:
        pipeline.multimodal_service.model_name = req.model.strip()

    # Also persist to backend/.env
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
    try:
        lines = []
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        
        updates = {}
        if req.api_key:
            updates["GEMINI_API_KEY"] = req.api_key.strip()
        if req.model:
            updates["GEMINI_MODEL"] = req.model.strip()
        if req.groq_key:
            updates["GROQ_API_KEY"] = req.groq_key.strip()
        if req.openrouter_key:
            updates["OPENROUTER_API_KEY"] = req.openrouter_key.strip()

        new_lines = []
        handled_keys = set()
        for line in lines:
            replaced = False
            for k, v in updates.items():
                if line.startswith(f"{k}="):
                    new_lines.append(f"{k}={v}\n")
                    handled_keys.add(k)
                    replaced = True
                    break
            if not replaced:
                new_lines.append(line)

        for k, v in updates.items():
            if k not in handled_keys:
                new_lines.append(f"{k}={v}\n")

        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
    except Exception as e:
        print(f"[Settings] Warning updating .env: {e}")

    return {
        "status": "success",
        "gemini_online": pipeline.multimodal_service.is_online(),
        "model": pipeline.multimodal_service.model_name,
        "message": "AI Provider credentials updated successfully! Live multimodal assistant is active."
    }

@router.post("/inspect-intent", response_model=IntentInspectionResponse)
def inspect_intent_endpoint(req: IntentInspectionRequest):
    pipeline = get_pipeline()
    inspection = pipeline.inspect_intent(req.text)
    return IntentInspectionResponse(**inspection)
