from typing import List, Dict, Any, Optional

class ContextManager:
    """
    Manages conversational memory, multi-turn history, image context tracking,
    and history compaction for long chats.
    """
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns

    def extract_recent_history(self, messages: List[Any]) -> List[Dict[str, str]]:
        """Extract clean role/content history for LLM prompt."""
        recent = messages[-self.max_turns:]
        return [{"role": m.role, "content": m.content} for m in recent]

    def find_previous_images(self, messages: List[Any]) -> List[str]:
        """Find image paths attached in previous turns of this conversation."""
        img_paths = []
        for m in reversed(messages):
            if hasattr(m, 'attachments') and m.attachments:
                for att in m.attachments:
                    if att.mime_type.startswith("image/"):
                        img_paths.append(att.storage_path)
            if img_paths:
                break
        return img_paths

    def summarize_if_needed(self, messages: List[Any]) -> Optional[str]:
        """Summarize conversation if turn count exceeds threshold for long conversations."""
        if len(messages) > 20:
            turn_summaries = [f"{m.role}: {m.content[:60]}..." for m in messages[:8]]
            return "Previous conversation summary:\n" + "\n".join(turn_summaries)
        return None
