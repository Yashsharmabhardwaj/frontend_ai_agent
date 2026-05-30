import json
import logging
import re
from typing import AsyncGenerator

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse

from ..models.request import ChatRequest
from ..services.bedrock import BedrockClient
from ..services.prompt_builder import PromptBuilder
from ..services.validator import validate_output
from ..services.memory import AgentMemory
from ..storage.dynamo import DynamoStorage
from ..storage.s3 import S3Storage
from ..storage.redis import RedisStorage

logger = logging.getLogger(__name__)
router = APIRouter()

bedrock = BedrockClient()
prompt_builder = PromptBuilder()
dynamo = DynamoStorage()
s3 = S3Storage()
redis_store = RedisStorage()
agent_memory = AgentMemory()

# Patterns indicating user complaints (which become lessons)
COMPLAINT_PATTERNS = [
    r"\b(broken|not working|doesn'?t work|wrong|bad|ugly|generic|boring|same|copy)\b",
    r"\b(too|very)\s+(slow|complex|simple|basic|generic)\b",
    r"\bfix\s+(the|this)",
    r"\b(can'?t|couldn'?t|won'?t)\b",
    r"\bissue with\b",
    r"\bdoesn'?t look\b",
]

# Patterns that indicate a minor edit (change X to Y, make the X, etc.)
MINOR_EDIT_PATTERNS = [
    r"^change\s+.+\s+to\s+",
    r"^make\s+(?:the|it|this)\s+",
    r"^add\s+(?:a|an|the)\s+",
    r"^remove\s+(?:the|this)\s+",
    r"^fix\s+(?:the|this)\s+",
    r"^update\s+(?:the|this)\s+",
    r"^rename\s+",
    r"^set\s+(?:the|this)\s+",
    r"^replace\s+",
    r"^move\s+(?:the|this)\s+",
    r"^delete\s+(?:the|this)\s+",
    r"^hide\s+(?:the|this)\s+",
    r"^show\s+(?:the|this)\s+",
    r"^increase\s+",
    r"^decrease\s+",
    r"^swap\s+",
]


def is_minor_edit(message: str) -> bool:
    """Determine if a chat message is a minor edit request.

    Returns True for messages like:
    - "change the button color to blue"
    - "make the font bigger"
    - "add a border to the card"
    - "remove the shadow"
    - "fix the alignment"
    - "rename the header"

    These can be handled with a diff-only response to save tokens.
    """
    msg_lower = message.strip().lower()

    # Short messages (under 80 chars) that match edit patterns
    if len(msg_lower) > 120:
        return False

    for pattern in MINOR_EDIT_PATTERNS:
        if re.match(pattern, msg_lower):
            return True

    return False


def is_complaint(message: str) -> bool:
    """Detect if user is complaining about the previous output."""
    msg_lower = message.strip().lower()
    for pattern in COMPLAINT_PATTERNS:
        if re.search(pattern, msg_lower):
            return True
    return False


def sse_event(data: dict) -> str:
    """Format a dict as an SSE event."""
    return f"data: {json.dumps(data)}\n\n"


@router.post("/chat")
async def chat(request: Request, body: ChatRequest):
    """Multi-turn conversation on an existing session.

    Loads chat history from storage, appends the new message,
    streams the response from Bedrock, then saves everything.

    For minor edits, uses diff mode to save tokens.
    """
    # Rate limiting
    client_ip = request.client.host if request.client else "unknown"
    allowed = await redis_store.check_rate_limit(client_ip)
    if not allowed:
        return StreamingResponse(
            iter([sse_event({"type": "error", "text": "Rate limit exceeded."})]),
            media_type="text/event-stream",
        )

    # Load session
    session = await dynamo.get_session(body.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    async def event_stream() -> AsyncGenerator[str, None]:
        try:
            yield sse_event({"type": "status", "text": "Loading conversation..."})

            # Load history
            history = await dynamo.get_history(body.session_id)

            # Build messages for Bedrock
            messages = []
            last_code = None
            for msg in history:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                messages.append({"role": role, "content": content})
                if msg.get("code"):
                    last_code = msg["code"]

            # Add new user message
            if body.attach_image_b64:
                user_content_payload = [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": body.attach_image_b64,
                        },
                    },
                    {"type": "text", "text": body.message},
                ]
                messages.append({"role": "user", "content": user_content_payload})
            else:
                messages.append({"role": "user", "content": body.message})

            # Determine if this is a minor edit
            minor_edit = is_minor_edit(body.message) and last_code is not None
            framework = session.get("framework", "react")
            complexity = session.get("complexity", 3)
            intent = session.get("intent", "")

            # Detect user complaints — record them for future lessons
            if is_complaint(body.message):
                agent_memory.record_failure(
                    session_id=body.session_id,
                    intent=intent,
                    framework=framework,
                    tier=complexity,
                    failure_type="user_complaint",
                    details=body.message[:300],
                )
                logger.info(f"Recorded user complaint as lesson: {body.message[:80]}")

            # Build system prompt — all through prompt_builder, no static strings
            if minor_edit:
                system_prompt = prompt_builder.build_diff_system_prompt(
                    framework=framework,
                    complexity_tier=complexity,
                    last_code=last_code,
                )
                yield sse_event({"type": "status", "text": "Applying edit (diff mode)..."})
            else:
                system_prompt = prompt_builder.build_chat_system_prompt(
                    framework=framework,
                    complexity_tier=complexity,
                    last_code=last_code,
                    intent=intent,
                )
                yield sse_event({"type": "status", "text": "Generating response..."})

            # Save user message
            await dynamo.append_message(
                session_id=body.session_id,
                role="user",
                content=body.message,
            )

            # Stream from Bedrock
            full_response = ""
            event_type = "patch" if minor_edit else "token"

            async for token in bedrock.stream(
                messages, system_prompt,
                task_type="diff" if minor_edit else "chat_refinement",
            ):
                full_response += token
                yield sse_event({"type": event_type, "text": token})

            # Extract code and save
            code = _extract_code(full_response)

            # Validate
            if code:
                validation = validate_output(code, framework)
                if validation.is_valid:
                    yield sse_event({"type": "validated", "text": "Code passes validation ✓"})
                elif validation.is_broken:
                    yield sse_event({
                        "type": "warning",
                        "text": f"Output may have issues: {validation.error}",
                    })

            await dynamo.append_message(
                session_id=body.session_id,
                role="assistant",
                content=full_response,
                code=code if code else None,
            )

            snapshot_url = ""
            if code:
                snapshot_url = await s3.save_snapshot(
                    session_id=body.session_id,
                    code=code,
                    framework=framework,
                    target="frontend",
                )

            yield sse_event({
                "type": "done",
                "session_id": body.session_id,
                "snapshot_url": snapshot_url,
                "is_patch": minor_edit,
            })

        except Exception as e:
            logger.error(f"Chat error: {e}", exc_info=True)
            yield sse_event({"type": "error", "text": f"Chat failed: {str(e)}"})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """Returns full chat history and last generated code snapshot."""
    session = await dynamo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    history = await dynamo.get_history(session_id)

    # Find last code in history
    last_code = None
    for msg in reversed(history):
        if msg.get("code"):
            last_code = msg["code"]
            break

    return {
        "session_id": session_id,
        "framework": session.get("framework"),
        "complexity": session.get("complexity"),
        "intent": session.get("intent"),
        "messages": [
            {"role": msg["role"], "content": msg["content"], "has_code": bool(msg.get("code"))}
            for msg in history
        ],
        "last_code": last_code,
    }


@router.get("/memory/stats")
async def memory_stats():
    """Get agent memory statistics — what the agent has learned."""
    return agent_memory.get_stats()


@router.get("/memory/lessons")
async def list_lessons(category: str = None, limit: int = 50):
    """List all lessons the agent has learned."""
    lessons = agent_memory._lessons
    if category:
        lessons = [l for l in lessons if l.category == category]
    return [
        {
            "id": l.id,
            "category": l.category,
            "rule": l.rule,
            "framework": l.framework,
            "tier": l.tier,
            "intent_keywords": l.intent_keywords,
            "examples": l.examples,
            "triggered_count": l.triggered_count,
            "created_at": l.created_at,
        }
        for l in lessons[:limit]
    ]


def _extract_code(response: str) -> str:
    """Extract code from fenced code blocks in the response."""
    # Strategy 1: Multiple code fences with // FILE: markers
    fence_pattern = r"```(?:\w*)\n(// FILE: .+?)```"
    file_blocks = re.findall(fence_pattern, response, re.DOTALL)

    if file_blocks and len(file_blocks) > 1:
        merged = "\n\n".join(block.strip() for block in file_blocks)
        return merged

    # Strategy 2: // FILE: markers in a single block or outside fences
    file_pattern = r"// FILE: (.+?)(?:\n)(.*?)(?=// FILE:|$)"
    files = re.findall(file_pattern, response, re.DOTALL)
    if files and len(files) > 1:
        multi_start = response.find("// FILE:")
        breakdown_start = response.find("## Breakdown")
        if multi_start != -1:
            end = breakdown_start if breakdown_start != -1 else len(response)
            extracted = response[multi_start:end].strip()
            extracted = re.sub(r"```\w*\n?", "", extracted)
            return extracted

    # Strategy 3: Single code fence
    pattern = r"```(?:\w+)?\n(.*?)```"
    match = re.search(pattern, response, re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""
