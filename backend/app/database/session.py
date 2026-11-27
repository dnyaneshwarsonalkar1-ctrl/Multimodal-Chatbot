import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "intellibot.db")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    from ..models.conversation import Conversation
    from ..models.message import Message
    from ..models.attachment import Attachment
    Base.metadata.create_all(bind=engine)

    # Automatically add newly added columns if upgrading existing SQLite database
    with engine.connect() as conn:
        for stmt in [
            "ALTER TABLE conversations ADD COLUMN summary TEXT",
            "ALTER TABLE conversations ADD COLUMN language VARCHAR(10)",
            "ALTER TABLE messages ADD COLUMN citations TEXT",
            "ALTER TABLE messages ADD COLUMN feedback VARCHAR(20)"
        ]:
            try:
                conn.execute(text(stmt))
                conn.commit()
            except Exception:
                pass
