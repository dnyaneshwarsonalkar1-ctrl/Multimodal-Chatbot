import time
import json
import os
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from ..models import Conversation, Message, Attachment
from ..ml.preprocessor import preprocess_text
from ..ml.intent_classifier import IntentClassifier
from ..ml.vector_search import TFIDFVectorSearch
from ..ai.multimodal_service import MultimodalService
from ..ai.context_manager import ContextManager
from .document_service import chunk_text
from .translation_service import get_language_info, detect_script_language, detect_romanized_indian_language
from .web_search import search_web
from ..utils.file_utils import UPLOAD_DIR

class AIPipeline:
    def __init__(self):
        self.intent_classifier = IntentClassifier()
        self.kb_search = TFIDFVectorSearch()
        self.multimodal_service = MultimodalService()
        self.context_manager = ContextManager()

    def process_message(
        self,
        db: Session,
        query: str,
        conversation_id: Optional[str] = None,
        attached_files_info: Optional[List[Dict[str, Any]]] = None,
        language: str = "en",
        mode: str = "concise",
        web_search: bool = False,
        model: Optional[str] = None,
        provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the formal AI processing workflow for text and multimodal image queries:
        1. Receive user input & image/document attachments.
        2. Preprocess text (tokenization, lemmatization).
        3. Predict intent via Supervised ML Classifier.
        4. TF-IDF vectorization & Cosine Similarity knowledge retrieval.
        5. Live web search if requested or time-sensitive.
        6. Multi-turn conversation context retrieval & image reference linking.
        7. Multimodal response generation (Gemini Vision / Cloud / Local Engine).
        8. Multilingual localization.
        9. Database persistence (Messages, Attachments, Insights).
        """
        start_time = time.time()

        # Step 1: Ensure conversation exists in SQLite
        conversation = None
        if conversation_id:
            conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()

        if not conversation:
            from ..utils.title_utils import generate_smart_title
            if query and query.strip():
                short_title = generate_smart_title(query)
            elif attached_files_info:
                short_title = f"File: {attached_files_info[0]['filename']}"
            else:
                short_title = "New Analysis"
            conversation = Conversation(title=short_title, language=language)
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
        else:
            from ..utils.title_utils import generate_smart_title, is_generic_title
            if query and query.strip() and is_generic_title(conversation.title):
                conversation.title = generate_smart_title(query)
                db.commit()

        # Step 2: Retrieve conversation history
        previous_messages = (
            db.query(Message)
            .filter(Message.conversation_id == conversation.id)
            .order_by(Message.created_at.asc())
            .all()
        )
        history = self.context_manager.extract_recent_history(previous_messages)
        previous_images = self.context_manager.find_previous_images(previous_messages)

        # Step 3: NLP Preprocessing
        preprocessed = preprocess_text(query)

        # Step 4: Supervised ML Intent Classification
        if attached_files_info and len(attached_files_info) > 0:
            detected_intent = "image_analysis"
            confidence = 0.99
            top_intents = [{"tag": "image_analysis", "confidence": 0.99}]
        else:
            intent_prediction = self.intent_classifier.predict(query)
            detected_intent = intent_prediction.get("tag", "general_qa")
            confidence = intent_prediction.get("confidence", 0.0)
            top_intents = intent_prediction.get("top_matches", [])

        # Step 5: TF-IDF Vectorization & Cosine Similarity Knowledge Retrieval
        retrieved_context = []
        similarity_score = 0.0

        if query.strip():
            kb_hits = self.kb_search.search(query, top_k=2, threshold=0.15)
            retrieved_context.extend(kb_hits)
            if retrieved_context:
                similarity_score = retrieved_context[0].get("score", 0.0)

        # Step 6: Web Search Retrieval (if enabled or intent is web search / temporal keywords)
        web_search_results = []
        is_web_query = (
            web_search or
            detected_intent == "web_search" or
            any(w in query.lower() for w in ["latest", "recent", "news", "today", "current", "release", "update", "2025", "2026", "weather", "price"])
        )
        if is_web_query and query.strip():
            try:
                web_search_results = search_web(query, max_results=3)
            except Exception as e:
                print(f"[NOVA AI] Web search error: {e}")

        # Resolve physical storage paths of newly attached images
        new_image_paths = []
        if attached_files_info:
            for file_info in attached_files_info:
                local_path = os.path.join(UPLOAD_DIR, file_info["stored_filename"])
                if os.path.exists(local_path):
                    new_image_paths.append(local_path)

        # Detect script language if user enters native script and didn't lock explicit language
        detected_lang = detect_script_language(query) or detect_romanized_indian_language(query)
        effective_language = detected_lang if (detected_lang and (language == "en" or not language)) else (language or "en")

        # Step 7: Generate Multimodal Response
        generation_result = self.multimodal_service.generate_multimodal_response(
            query=query,
            conversation_history=history,
            image_paths=new_image_paths,
            previous_image_paths=previous_images,
            intent=detected_intent,
            confidence=confidence,
            retrieved_context=retrieved_context,
            web_search_results=web_search_results,
            language=effective_language,
            mode=mode,
            model=model,
            provider=provider
        )
        response_text = generation_result["content"]
        model_used = generation_result["model_used"]
        citations = generation_result.get("citations", [])

        # Step 8: Persist User Message and Attachments
        user_msg = Message(
            conversation_id=conversation.id,
            role="user",
            content=query or ("Attached file" if attached_files_info else ""),
            intent_detected=detected_intent,
            intent_confidence=confidence,
            model_used=model_used
        )
        db.add(user_msg)
        db.commit()
        db.refresh(user_msg)

        # Associate attachments with user message
        saved_attachments = []
        if attached_files_info:
            for file_info in attached_files_info:
                att = Attachment(
                    conversation_id=conversation.id,
                    message_id=user_msg.id,
                    filename=file_info["filename"],
                    mime_type=file_info["mime_type"],
                    storage_path=file_info["storage_path"],
                    file_size=file_info.get("file_size", 0)
                )
                db.add(att)
                saved_attachments.append(att)
            db.commit()

        # Step 9: Persist Assistant Message
        assistant_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_text,
            intent_detected=detected_intent,
            intent_confidence=confidence,
            retrieved_context=json.dumps(retrieved_context) if retrieved_context else None,
            citations=json.dumps(citations) if citations else None,
            model_used=model_used
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        # Update conversation timestamp
        conversation.updated_at = assistant_msg.created_at
        db.commit()

        elapsed_ms = round((time.time() - start_time) * 1000, 2)

        pipeline_insights = {
            "execution_time_ms": elapsed_ms,
            "preprocessed_text": preprocessed,
            "intent_detected": detected_intent,
            "intent_confidence": confidence,
            "top_intents": top_intents,
            "tfidf_cosine_similarity": similarity_score,
            "retrieved_context_count": len(retrieved_context),
            "retrieved_context": retrieved_context,
            "web_search_count": len(web_search_results),
            "citations": citations,
            "model_used": model_used,
            "mode": mode,
            "language": language
        }

        return {
            "conversation_id": conversation.id,
            "user_message": user_msg,
            "assistant_message": assistant_msg,
            "pipeline_insights": pipeline_insights
        }
