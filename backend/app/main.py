
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

# ============================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ============================================================

_BACKEND_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

ENV_FILE = os.path.join(_BACKEND_DIR, ".env")

load_dotenv(ENV_FILE, override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

print("\n" + "=" * 55)
print("              NOVA AI CONFIGURATION")
print("=" * 55)
print(f"[NOVA AI] Environment file: {ENV_FILE}")
print(f"[NOVA AI] Gemini API key configured: {bool(GEMINI_API_KEY)}")
print(f"[NOVA AI] Gemini model: {GEMINI_MODEL}")
print("=" * 55 + "\n")

# ============================================================
# 2. IMPORT APPLICATION MODULES
# ============================================================

from .database.session import init_db, get_db
from .models.conversation import Conversation
from .models.message import Message
from .models.attachment import Attachment
from .schemas.chat import MessageSchema

from .api.conversations import router as conversations_router
from .api.chat import router as chat_router, get_pipeline
from .api.ml import router as ml_router
from .api.reel import router as reel_router
from .api.reeltruth import router as reeltruth_router

from .services.document_service import extract_text_from_file
from .utils.file_utils import UPLOAD_DIR, sanitize_filename, MAX_FILE_SIZE, MAX_UPLOAD_SIZE_MB
from .ml.trainer import train_and_evaluate, MODEL_FILE

# ============================================================
# 3. APPLICATION LIFESPAN
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("\n[NOVA AI] Starting application...")

    # Initialize database
    print("[NOVA AI] Initializing database...")
    init_db()

    # Load or train ML intent classifier
    if not os.path.exists(MODEL_FILE):

        print(
            "[NOVA AI] No existing intent model found. "
            "Training initial model..."
        )

        train_and_evaluate()

    else:
        print("[NOVA AI] Existing ML intent model found.")

    # Initialize AI pipeline
    print(
        "[NOVA AI] Initializing AI Pipeline, "
        "Multimodal Vision, and Web Search..."
    )

    pipeline = get_pipeline()

    is_online = pipeline.multimodal_service.is_online()

    print(
        f"[NOVA AI] Multimodal System Online: {is_online}"
    )

    print(
        f"[NOVA AI] Active Model: "
        f"{pipeline.multimodal_service.model_name}"
    )

    if not GEMINI_API_KEY:
        print(
            "[WARNING] Gemini API key is missing. "
            "Check backend/.env"
        )

    elif not is_online:
        print(
            "[WARNING] Gemini API key exists, but the AI service "
            "is not reporting online. Check the Gemini service."
        )

    else:
        print("[SUCCESS] NOVA AI Gemini service is online.")

    print("[NOVA AI] Application startup completed.\n")

    yield

    print("[NOVA AI] Application shutting down...")

# ============================================================
# 4. CREATE FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="NOVA AI – Intelligent Multimodal Assistant API",
    description=(
        "Full-stack AI Assistant with Gemini Vision, "
        "Document Understanding, Web Search, and ML"
    ),
    version="3.0.0",
    lifespan=lifespan
)

# ============================================================
# 5. CORS CONFIGURATION
# ============================================================

# ============================================================
# 5. CORS CONFIGURATION
# ============================================================

ALLOWED_ORIGINS = [
    "https://multimodal-chatgpt2.onrender.com",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# 6. REGISTER API ROUTERS
# ============================================================

app.include_router(conversations_router)
app.include_router(chat_router)
app.include_router(ml_router)
app.include_router(reel_router)
app.include_router(reeltruth_router)

# ============================================================
# 6b. HEALTH CHECK & PROVIDER STATUS
# ============================================================

@app.get("/api/health")
def health_check():
    """System health check and live AI provider verification."""
    pipeline = get_pipeline()
    provider_status = pipeline.multimodal_service.check_provider_status()
    return {
        "status": "healthy",
        "service": "NOVA AI",
        "version": "2.5.0",
        "provider_status": provider_status
    }

@app.get("/api/provider-status")
def provider_status_endpoint():
    """Live AI provider verification for frontend model and status pills."""
    pipeline = get_pipeline()
    return pipeline.multimodal_service.check_provider_status()

# ============================================================
# 7. UPLOAD DIRECTORY
# ============================================================

os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads"
)

# ============================================================
# 8. DOCUMENT UPLOAD AND INDEXING
# ============================================================

@app.post("/api/conversations/{conv_id}/upload")
def upload_document(
    conv_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    """
    Upload and index PDF, DOCX, TXT, MD, and CSV documents.
    """

    # Check conversation
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id)
        .first()
    )

    if not conv:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    # Read uploaded file
    content_bytes = file.file.read()

    if len(content_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds maximum upload size of {MAX_UPLOAD_SIZE_MB}MB."
        )

    # Extract document text
    extracted_text = extract_text_from_file(
        file.filename,
        content_bytes
    )

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract readable text from file."
        )

    # Save uploaded document with sanitized name and path traversal prevention
    safe_filename = sanitize_filename(file.filename)

    doc_path = os.path.join(
        UPLOAD_DIR,
        f"doc_{safe_filename}"
    )

    with open(doc_path, "wb") as f:
        f.write(content_bytes)

    # Save attachment details
    att = Attachment(
        conversation_id=conv.id,
        filename=file.filename,
        mime_type=(
            file.content_type or "application/octet-stream"
        ),
        storage_path=f"/uploads/doc_{safe_filename}",
        file_size=len(content_bytes)
    )

    db.add(att)
    db.commit()
    db.refresh(att)

    # Index document chunks
    from .services.document_service import chunk_text

    pipeline = get_pipeline()

    chunks = chunk_text(
        extracted_text,
        chunk_size=500,
        overlap=80
    )

    for i, chunk in enumerate(chunks[:20]):

        pipeline.kb_search.add_document(
            topic=f"File: {file.filename} (Part {i + 1})",
            content=chunk
        )

    # Calculate word count
    word_count = len(extracted_text.split())

    # Create assistant confirmation message
    doc_ack_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=(
            f"📄 **Document Attached & Indexed**: "
            f"`{file.filename}` ({word_count:,} words extracted).\n\n"
            f"I have parsed and indexed this document using "
            f"**TF-IDF & Cosine Similarity**. "
            f"You can now ask questions about this document, "
            f"request a summary, or extract specific findings!"
        ),
        intent_detected="document_qa",
        model_used="NOVA AI Document Indexer"
    )

    db.add(doc_ack_msg)
    db.commit()
    db.refresh(doc_ack_msg)

    return {
        "status": "success",
        "document_id": att.id,
        "filename": att.filename,
        "word_count": word_count,
        "assistant_message": MessageSchema.model_validate(
            doc_ack_msg
        )
    }

# ============================================================
# 9. SERVE FRONTEND PRODUCTION BUILD
# ============================================================

FRONTEND_DIST = os.path.join(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )
    ),
    "frontend",
    "dist"
)

if os.path.exists(FRONTEND_DIST):

    app.mount(
        "/",
        StaticFiles(
            directory=FRONTEND_DIST,
            html=True
        ),
        name="frontend"
    )

    print(
        f"[NOVA AI] Frontend production build loaded: "
        f"{FRONTEND_DIST}"
    )

else:

    print(
        "[NOVA AI] Frontend dist folder not found. "
        "Run the frontend build."
    )