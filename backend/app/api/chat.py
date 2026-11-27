import json
import time
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..models import Conversation, Message, Attachment
from ..schemas.chat import ChatRequest, ChatResponse, MessageSchema, MessageFeedbackRequest
from ..schemas.attachment import AttachmentSchema
from ..services.ai_pipeline import AIPipeline
from ..services.translation_service import detect_script_language, detect_romanized_indian_language
from ..utils.file_utils import validate_and_save_media_or_doc, sanitize_filename

router = APIRouter(prefix="/api/chat", tags=["Chat"])

pipeline_instance: Optional[AIPipeline] = None

def get_pipeline() -> AIPipeline:
    global pipeline_instance
    if pipeline_instance is None:
        pipeline_instance = AIPipeline()
    return pipeline_instance

@router.post("", response_model=ChatResponse)
def text_chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    pipeline = get_pipeline()
    result = pipeline.process_message(
        db=db,
        query=req.message.strip(),
        conversation_id=req.conversation_id,
        attached_files_info=None,
        language=req.language or "en",
        mode=req.mode or "concise",
        web_search=req.web_search or False,
        model=req.model,
        provider=req.provider
    )

    user_msg_dict = MessageSchema.model_validate(result["user_message"])
    assistant_msg_dict = MessageSchema.model_validate(result["assistant_message"])

    return ChatResponse(
        conversation_id=result["conversation_id"],
        user_message=user_msg_dict,
        assistant_message=assistant_msg_dict,
        pipeline_insights=result["pipeline_insights"]
    )

@router.post("/stream")
def stream_chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)):
    """
    Server-Sent Events (SSE) streaming endpoint for real-time ChatGPT-like token streaming.
    Supports Google Gemini, OpenAI, and cognitive engine fallbacks.
    """
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    pipeline = get_pipeline()
    query = req.message.strip()
    language = req.language or "en"
    mode = req.mode or "concise"
    web_search = req.web_search or False
    model = req.model
    provider = req.provider

    # 1. Retrieve or create conversation
    conversation = None
    if req.conversation_id:
        conversation = db.query(Conversation).filter(Conversation.id == req.conversation_id).first()

    if not conversation:
        from ..utils.title_utils import generate_smart_title
        short_title = generate_smart_title(query)
        conversation = Conversation(title=short_title, language=language)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
    else:
        from ..utils.title_utils import generate_smart_title, is_generic_title
        if is_generic_title(conversation.title):
            conversation.title = generate_smart_title(query)
            db.commit()

    # 2. Extract conversation context
    previous_messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
        .all()
    )
    history = pipeline.context_manager.extract_recent_history(previous_messages)
    previous_images = pipeline.context_manager.find_previous_images(previous_messages)

    # 3. ML Intent & TF-IDF
    intent_prediction = pipeline.intent_classifier.predict(query)
    detected_intent = intent_prediction.get("tag", "general_qa")
    confidence = intent_prediction.get("confidence", 0.0)

    retrieved_context = []
    kb_hits = pipeline.kb_search.search(query, top_k=3, threshold=0.12)
    retrieved_context.extend(kb_hits)

    # 4. Web Search if applicable
    web_search_results = []
    is_web = web_search or detected_intent == "web_search" or any(w in query.lower() for w in ["latest", "recent", "news", "today", "current", "release", "2025", "2026"])
    if is_web:
        try:
            from ..services.web_search import search_web
            web_search_results = search_web(query, max_results=3)
        except Exception:
            pass

    # 5. Persist user message immediately
    user_msg = Message(
        conversation_id=conversation.id,
        role="user",
        content=query,
        intent_detected=detected_intent,
        intent_confidence=confidence,
        model_used="User Input"
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    # Detect script language if native characters or Romanized phrases are present
    detected_lang = detect_script_language(query) or detect_romanized_indian_language(query)
    effective_language = detected_lang if (detected_lang and (language == "en" or not language)) else (language or "en")

    def event_stream():
        accumulated_chunks = []
        actual_model_used = model or pipeline.multimodal_service.model_name
        citations = [{"title": w["title"], "url": w["url"]} for w in web_search_results]

        try:
            for item in pipeline.multimodal_service.generate_streaming_response(
                query=query,
                conversation_history=history,
                image_paths=None,
                previous_image_paths=previous_images,
                intent=detected_intent,
                confidence=confidence,
                retrieved_context=retrieved_context,
                web_search_results=web_search_results,
                language=effective_language,
                mode=mode,
                model=model,
                provider=provider
            ):
                if item.get("type") == "chunk":
                    chunk = item.get("content", "")
                    accumulated_chunks.append(chunk)
                    payload = json.dumps({"type": "chunk", "content": chunk})
                    yield f"data: {payload}\n\n"
                elif item.get("type") == "meta":
                    if item.get("model_used"):
                        actual_model_used = item["model_used"]
                    if item.get("citations"):
                        citations = item["citations"]

        except Exception as e:
            err_payload = json.dumps({"type": "error", "message": str(e)})
            yield f"data: {err_payload}\n\n"

        # Finalize assistant response in database
        full_text = "".join(accumulated_chunks).strip() or "No response was generated. Please verify your provider API key."

        assistant_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=full_text,
            intent_detected=detected_intent,
            intent_confidence=confidence,
            retrieved_context=json.dumps(retrieved_context) if retrieved_context else None,
            citations=json.dumps(citations) if citations else None,
            model_used=actual_model_used
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        conversation.updated_at = assistant_msg.created_at
        db.commit()

        done_payload = json.dumps({
            "type": "done",
            "conversation_id": conversation.id,
            "assistant_message_id": assistant_msg.id,
            "citations": citations,
            "model_used": actual_model_used,
            "intent": detected_intent,
            "confidence": confidence
        })
        yield f"data: {done_payload}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")

@router.post("/feedback")
def message_feedback_endpoint(req: MessageFeedbackRequest, db: Session = Depends(get_db)):
    """Saves user rating/feedback on assistant responses."""
    msg = db.query(Message).filter(Message.id == req.message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")

    msg.feedback = req.feedback
    db.commit()
    return {"status": "success", "message_id": req.message_id, "feedback": req.feedback}

@router.post("/multimodal", response_model=ChatResponse)
def multimodal_chat_endpoint(
    message: str = Form(default=""),
    conversation_id: Optional[str] = Form(default=None),
    language: str = Form(default="en"),
    mode: str = Form(default="concise"),
    web_search: bool = Form(default=False),
    model: Optional[str] = Form(default=None),
    provider: Optional[str] = Form(default=None),
    files: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db)
):
    """
    Handles multimodal message submissions with attached images (JPG, PNG, WEBP),
    audio files (MP3, WAV, M4A, OGG), and documents.
    """
    if not message.strip() and not files:
        raise HTTPException(status_code=400, detail="Must provide either a question or an attached file.")

    attached_files_info = []

    for upload in files:
        if not upload.filename:
            continue
        try:
            content_bytes = upload.file.read()
            clean_name = sanitize_filename(upload.filename)
            stored_name, rel_path, file_size, category = validate_and_save_media_or_doc(
                filename=clean_name,
                content_bytes=content_bytes,
                mime_type=upload.content_type or ""
            )
            attached_files_info.append({
                "filename": clean_name,
                "stored_filename": stored_name,
                "storage_path": rel_path,
                "mime_type": upload.content_type or ("audio/mpeg" if category == "audio" else "image/jpeg"),
                "file_size": file_size,
                "category": category
            })
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to process file '{upload.filename}': {e}")

    pipeline = get_pipeline()
    result = pipeline.process_message(
        db=db,
        query=message.strip(),
        conversation_id=conversation_id,
        attached_files_info=attached_files_info,
        language=language,
        mode=mode,
        web_search=web_search,
        model=model,
        provider=provider
    )

    user_attachments = [
        AttachmentSchema(
            id=att.id,
            conversation_id=result["conversation_id"],
            message_id=result["user_message"].id,
            filename=att.filename,
            mime_type=att.mime_type,
            storage_path=att.storage_path,
            url=att.storage_path,
            file_size=att.file_size,
            created_at=att.created_at
        )
        for att in getattr(result["user_message"], "attachments", [])
    ]

    user_msg_schema = MessageSchema.model_validate(result["user_message"])
    user_msg_schema.attachments = user_attachments
    assistant_msg_schema = MessageSchema.model_validate(result["assistant_message"])

    return ChatResponse(
        conversation_id=result["conversation_id"],
        user_message=user_msg_schema,
        assistant_message=assistant_msg_schema,
        pipeline_insights=result["pipeline_insights"]
    )
