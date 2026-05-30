import os
import re
import time
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Local storage directory for snapshots
SNAPSHOTS_DIR = Path(os.environ.get("LOCAL_STORAGE_DIR", "/app/data")) / "snapshots"


class S3Storage:
    """Local file-based storage for code snapshots.

    Structure:
        data/snapshots/{session_id}/{timestamp}/frontend/
        data/snapshots/{session_id}/{timestamp}/backend/
        data/snapshots/{session_id}/{timestamp}/index.html  (single-file)
    """

    def __init__(self):
        SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"Using local snapshot storage at: {SNAPSHOTS_DIR}")

    async def save_snapshot(
        self,
        session_id: str,
        code: str,
        framework: str,
        target: str = "frontend",
    ) -> str:
        """Save a code snapshot to local filesystem.

        Args:
            session_id: Session identifier.
            code: Generated code (can be multi-file format).
            framework: Framework identifier (react, vue, fastapi, etc.).
            target: 'frontend' or 'backend' — determines subfolder.

        Structure:
            data/snapshots/{session_id}/{timestamp}/{target}/...

        Returns:
            The local directory path.
        """
        timestamp = self._get_or_create_timestamp(session_id)
        target_dir = SNAPSHOTS_DIR / session_id / str(timestamp) / target
        target_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Check for multi-file format
            file_pattern = r"// FILE: (.+?)(?:\n)(.*?)(?=// FILE:|$)"
            files = re.findall(file_pattern, code, re.DOTALL)

            if files and len(files) > 1:
                # Multi-file project — save each file
                for filepath, content in files:
                    filepath = filepath.strip()
                    # Strip any leading "frontend/" or "backend/" prefix from model output
                    if filepath.startswith(f"{target}/"):
                        filepath = filepath[len(target) + 1:]
                    file_path = target_dir / filepath
                    file_path.parent.mkdir(parents=True, exist_ok=True)

                    # Sanitize content before writing
                    clean_content = self._sanitize_file_content(filepath, content.strip())
                    file_path.write_text(clean_content, encoding="utf-8")
                    logger.info(f"  📄 {target}/{filepath}")

                logger.info(
                    f"✅ Saved {target} snapshot ({len(files)} files): {target_dir}"
                )
                return str(target_dir)
            else:
                # Single file
                extension = self._get_extension(framework)
                filename = f"index{extension}"
                filepath = target_dir / filename
                filepath.write_text(code, encoding="utf-8")
                logger.info(f"Saved {target} single-file snapshot: {filepath}")
                return str(filepath)

        except OSError as e:
            logger.error(f"Failed to save {target} snapshot for {session_id}: {e}")
            return ""

    def _get_or_create_timestamp(self, session_id: str) -> int:
        """Reuse the same timestamp dir within the same generation cycle.

        If a timestamp folder was created within the last 5 minutes, reuse it
        so frontend and backend land in the same parent folder.
        """
        session_dir = SNAPSHOTS_DIR / session_id
        if session_dir.exists():
            existing = [
                d for d in session_dir.iterdir()
                if d.is_dir() and d.name.isdigit()
            ]
            if existing:
                latest = max(existing, key=lambda d: int(d.name))
                latest_ts = int(latest.name)
                # Reuse if created within the last 5 minutes
                if (time.time() * 1000 - latest_ts) < 5 * 60 * 1000:
                    return latest_ts

        return int(time.time() * 1000)

    async def get_snapshot(self, session_id: str, timestamp: int) -> Optional[str]:
        """Retrieve a code snapshot by session and timestamp."""
        session_dir = SNAPSHOTS_DIR / session_id / str(timestamp)
        if not session_dir.exists():
            return None

        # Try frontend first, then backend
        for target in ["frontend", "backend"]:
            target_dir = session_dir / target
            if target_dir.exists():
                # Concatenate all files for retrieval
                contents = []
                for filepath in sorted(target_dir.rglob("*")):
                    if filepath.is_file():
                        try:
                            rel = filepath.relative_to(target_dir)
                            contents.append(f"// FILE: {rel}\n{filepath.read_text(encoding='utf-8')}")
                        except (OSError, UnicodeDecodeError):
                            continue
                if contents:
                    return "\n\n".join(contents)
        return None

    async def get_latest_snapshot(self, session_id: str) -> Optional[str]:
        """Get the most recent snapshot for a session."""
        session_dir = SNAPSHOTS_DIR / session_id
        if not session_dir.exists():
            return None

        existing = [
            d for d in session_dir.iterdir()
            if d.is_dir() and d.name.isdigit()
        ]
        if not existing:
            return None

        latest = max(existing, key=lambda d: int(d.name))
        return await self.get_snapshot(session_id, int(latest.name))

    def _get_extension(self, framework: str) -> str:
        extensions = {
            "react": ".jsx",
            "vue": ".vue",
            "angular": ".ts",
            "nextjs": ".tsx",
            "threejs": ".js",
            "webgl": ".html",
            "gsap": ".js",
            "vanilla": ".html",
            "backend": ".py",
            "fastapi": ".py",
            "django": ".py",
        }
        return extensions.get(framework, ".html")

    def _sanitize_file_content(self, filepath: str, content: str) -> str:
        """Sanitize file content before writing to disk.

        Fixes common model output issues:
        - Trailing markdown separators (---) after JSON
        - Trailing code fence markers (```)
        - Leading/trailing markdown prose that leaked into code
        - Invalid JSON with trailing commas or comments

        Args:
            filepath: The file path (used to determine file type).
            content: Raw content from the model.

        Returns:
            Cleaned content safe to write.
        """
        import json as json_mod

        # Strip trailing markdown separators and code fences
        content = re.sub(r"\n+---\s*$", "", content)
        content = re.sub(r"\n+```\s*$", "", content)
        content = re.sub(r"^```\w*\n", "", content)

        # For JSON files (package.json, tsconfig.json, etc.) — validate and fix
        if filepath.endswith(".json"):
            # Remove trailing commas before } or ]
            content = re.sub(r",\s*([}\]])", r"\1", content)
            # Remove single-line comments (// ...) — not valid JSON
            content = re.sub(r"//[^\n]*\n", "\n", content)
            # Try to parse and re-serialize for clean output
            try:
                parsed = json_mod.loads(content)
                content = json_mod.dumps(parsed, indent=2, ensure_ascii=False)
            except json_mod.JSONDecodeError:
                # If it still fails, try to find the JSON object boundaries
                first_brace = content.find("{")
                last_brace = content.rfind("}")
                if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
                    candidate = content[first_brace:last_brace + 1]
                    # Remove trailing commas again
                    candidate = re.sub(r",\s*([}\]])", r"\1", candidate)
                    try:
                        parsed = json_mod.loads(candidate)
                        content = json_mod.dumps(parsed, indent=2, ensure_ascii=False)
                    except json_mod.JSONDecodeError:
                        # Give up — write as-is, at least we stripped the ---
                        pass

        # For TypeScript/JavaScript files — remove any leading markdown
        elif filepath.endswith((".ts", ".tsx", ".js", ".jsx")):
            # Remove leading markdown prose (lines starting with # or > or *)
            lines = content.split("\n")
            code_start = 0
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped and not stripped.startswith(("#", ">", "*", "---")):
                    # Check if this looks like code
                    if any(kw in stripped for kw in ["import", "export", "const", "let", "var", "function", "class", "//", "/*", "'use", '"use']):
                        code_start = i
                        break
                    elif stripped.startswith(("import", "export", "const", "let", "var", "function", "class", "//", "/*")):
                        code_start = i
                        break
                elif not stripped:
                    continue
                else:
                    # It's markdown — skip
                    code_start = i + 1

            if code_start > 0:
                content = "\n".join(lines[code_start:])

        # For CSS files — remove leading markdown
        elif filepath.endswith(".css"):
            lines = content.split("\n")
            code_start = 0
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped and (stripped.startswith(("@", ":", ".", "#", "*", "/", "--", "html", "body", "root")) or stripped == ""):
                    code_start = i
                    break
                elif not stripped:
                    continue
            if code_start > 0:
                content = "\n".join(lines[code_start:])

        return content.strip() + "\n"
