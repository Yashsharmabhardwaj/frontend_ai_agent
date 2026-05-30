import os
import time
import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Local storage directory
DATA_DIR = Path(os.environ.get("LOCAL_STORAGE_DIR", "/app/data/sessions"))


class DynamoStorage:
    """Local file-based storage for sessions and chat history.

    Stores data as JSON files in the local filesystem.
    Structure:
        data/sessions/{session_id}/meta.json
        data/sessions/{session_id}/messages.json
    """

    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"Using local file storage at: {DATA_DIR}")

    def _session_dir(self, session_id: str) -> Path:
        d = DATA_DIR / session_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    async def put_session(
        self,
        session_id: str,
        framework: str,
        complexity: int,
        intent: str,
    ) -> dict:
        """Create or update a session record."""
        item = {
            "session_id": session_id,
            "framework": framework,
            "complexity": complexity,
            "intent": intent,
            "created_at": int(time.time() * 1000),
            "updated_at": int(time.time() * 1000),
        }

        meta_path = self._session_dir(session_id) / "meta.json"
        meta_path.write_text(json.dumps(item, indent=2))

        # Initialize messages file if it doesn't exist
        messages_path = self._session_dir(session_id) / "messages.json"
        if not messages_path.exists():
            messages_path.write_text("[]")

        return item

    async def get_session(self, session_id: str) -> Optional[dict]:
        """Get session metadata."""
        meta_path = DATA_DIR / session_id / "meta.json"
        if not meta_path.exists():
            return None

        try:
            return json.loads(meta_path.read_text())
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Failed to read session {session_id}: {e}")
            return None

    async def append_message(
        self,
        session_id: str,
        role: str,
        content: str,
        code: Optional[str] = None,
    ) -> dict:
        """Append a message to the session history."""
        timestamp = int(time.time() * 1000)
        item = {
            "session_id": session_id,
            "timestamp": timestamp,
            "type": "message",
            "role": role,
            "content": content,
        }
        if code:
            item["code"] = code

        messages_path = self._session_dir(session_id) / "messages.json"

        try:
            messages = []
            if messages_path.exists():
                messages = json.loads(messages_path.read_text())

            messages.append(item)
            messages_path.write_text(json.dumps(messages, indent=2))

            # Update session meta timestamp
            meta_path = self._session_dir(session_id) / "meta.json"
            if meta_path.exists():
                meta = json.loads(meta_path.read_text())
                meta["updated_at"] = timestamp
                meta_path.write_text(json.dumps(meta, indent=2))

        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Failed to append message to {session_id}: {e}")

        return item

    async def get_history(self, session_id: str, limit: int = 50) -> list[dict]:
        """Get chat history for a session, ordered by timestamp."""
        messages_path = DATA_DIR / session_id / "messages.json"
        if not messages_path.exists():
            return []

        try:
            messages = json.loads(messages_path.read_text())
            return [m for m in messages if m.get("type") == "message"][:limit]
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Failed to get history for {session_id}: {e}")
            return []
