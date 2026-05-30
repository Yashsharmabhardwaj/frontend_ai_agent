"""
Multi-model LLM client using AWS Bedrock Converse API.

Uses the UNIFIED Converse/ConverseStream API — works across ALL providers
(DeepSeek, Qwen, Kimi, GLM, Mistral) without provider-specific request formats.

Model Pipeline (optimized for FAANG-quality frontend generation):

┌─────────────────────────────────────────────────────────────────────────┐
│                        MODEL ROUTING STRATEGY                            │
│                                                                          │
│  TIER 4-5 (Cinematic / WebGL / 3D / Shaders):                          │
│    PRIMARY:   moonshotai.kimi-k2.5  — best reasoning + code quality     │
│    FALLBACK:  qwen.qwen3-coder-next — code specialist                   │
│                                                                          │
│  TIER 2-3 (Immersive / GSAP / ScrollTrigger / Interactive):             │
│    PRIMARY:   zai.glm-5             — fast, excellent structured output  │
│    FALLBACK:  moonshotai.kimi-k2.5  — reasoning fallback                │
│                                                                          │
│  TIER 0-1 (Utility / Standard React/Vue/Next.js):                       │
│    PRIMARY:   deepseek.v3.2         — fastest, cheapest, reliable        │
│    FALLBACK:  zai.glm-5             — quality fallback                   │
│                                                                          │
│  VISION (image reference provided):                                      │
│    PRIMARY:   qwen.qwen3-vl-235b-a22b — only vision model available     │
│    FALLBACK:  zai.glm-5 (text-only, skip image)                         │
│                                                                          │
│  LARGE PROJECTS (chunked generation, parallel workers):                  │
│    PLANNER:   moonshotai.kimi-k2.5  — architecture planning             │
│    WORKERS:   zai.glm-5             — fast parallel chunk generation     │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘

Why these models:
- kimi-k2.5: Top-tier reasoning, follows complex multi-file format instructions
  perfectly, produces the most creative and complete cinematic code.
- glm-5: Extremely fast (sub-1s TTFB), excellent at structured output,
  perfect for parallel workers and mid-tier generation.
- deepseek.v3.2: Fastest model, great for simple apps where speed > creativity.
- qwen3-coder-next: Strong code specialist, good fallback for complex tasks.
- qwen3-vl: Only vision-capable model — used exclusively for image references.

NO Claude. NO OpenRouter. AWS Bedrock Converse API only.
"""

import os
import asyncio
import logging
from typing import AsyncGenerator

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
BASE_BACKOFF = 1.5

# ─── Model Registry ───────────────────────────────────────────────────────────

MODELS = {
    "kimi_k2": "moonshotai.kimi-k2.5",
    "glm5": "zai.glm-5",
    "deepseek_v3": "deepseek.v3.2",
    "qwen3_coder": "qwen.qwen3-coder-next",
    "qwen3_vl": "qwen.qwen3-vl-235b-a22b",
    "mistral_large": "mistral.mistral-large-3-675b-instruct",
}

# Fallback chains: if primary fails, try these in order
MODEL_FALLBACK_CHAIN = {
    "kimi_k2": ["qwen3_coder", "glm5", "deepseek_v3"],
    "glm5": ["kimi_k2", "qwen3_coder", "deepseek_v3"],
    "deepseek_v3": ["glm5", "qwen3_coder", "kimi_k2"],
    "qwen3_coder": ["kimi_k2", "glm5", "deepseek_v3"],
    "qwen3_vl": ["glm5", "kimi_k2", "qwen3_coder"],
    "mistral_large": ["kimi_k2", "glm5", "qwen3_coder"],
}

MODEL_DISPLAY_NAMES = {
    "kimi_k2": "Kimi K2.5 — reasoning + cinematic code",
    "glm5": "GLM-5 — fast structured generation",
    "deepseek_v3": "DeepSeek V3.2 — fast standard apps",
    "qwen3_coder": "Qwen3 Coder Next — code specialist",
    "qwen3_vl": "Qwen3 VL 235B — vision + code",
    "mistral_large": "Mistral Large 3 675B — instruction following",
}

MODEL_REASONS = {
    "kimi_k2": "top reasoning for cinematic/3D/complex multi-file projects",
    "glm5": "fast structured output for immersive/interactive projects",
    "deepseek_v3": "fastest model for standard utility/React/Vue apps",
    "qwen3_coder": "code generation specialist (fallback for complex tasks)",
    "qwen3_vl": "vision-capable model for image reference analysis",
    "mistral_large": "strong instruction following (alternative fallback)",
}

# ─── Temperature profiles per task type ───────────────────────────────────────

TEMPERATURE_PROFILES = {
    "generation": 0.7,       # Creative code generation
    "planning": 0.4,         # Architecture planning (more deterministic)
    "continuation": 0.3,     # Continuation of truncated output (stay consistent)
    "chat_refinement": 0.5,  # Chat refinement (balanced)
    "diff": 0.3,             # Minor edits (precise)
}


class BedrockClient:
    """Multi-model LLM client via AWS Bedrock Converse API.

    Uses the unified ConverseStream API which works across ALL model providers
    without needing provider-specific request/response formats.
    """

    def __init__(self):
        self.region = os.environ.get("AWS_REGION", "us-east-1")
        self.max_tokens = int(os.environ.get("BEDROCK_MAX_TOKENS", "65536"))
        self.default_model = os.environ.get("DEFAULT_MODEL", "glm5")

        self.client = boto3.client(
            "bedrock-runtime",
            region_name=self.region,
            config=Config(
                read_timeout=600,
                connect_timeout=15,
                retries={"max_attempts": 0},
            ),
        )

        logger.info(
            f"BedrockClient initialized (Converse API). "
            f"Region: {self.region}. Default: {self.default_model}. "
            f"Max tokens: {self.max_tokens}"
        )

    def select_model(
        self,
        tier: int = 2,
        has_image: bool = False,
        features: list[str] | None = None,
        task_type: str = "generation",
    ) -> str:
        """Select the optimal model based on task requirements.

        Routing strategy:
        - Vision tasks → qwen3_vl (only option)
        - Tier 4-5 (cinematic/WebGL/3D) → kimi_k2 (best reasoning)
        - Tier 2-3 (immersive/interactive) → glm5 (fast + structured)
        - Tier 0-1 (utility/standard) → deepseek_v3 (fastest)
        - Planning tasks → kimi_k2 (best at architecture)
        - Parallel workers → glm5 (fast throughput)
        """
        features = features or []

        # Vision: only qwen3_vl handles images
        if has_image:
            logger.info("Model: qwen3_vl (image reference)")
            return "qwen3_vl"

        # Planning tasks always use the strongest reasoner
        if task_type == "planning":
            logger.info("Model: kimi_k2 (architecture planning)")
            return "kimi_k2"

        # Parallel chunk workers need speed
        if task_type == "worker":
            logger.info("Model: glm5 (parallel worker — fast throughput)")
            return "glm5"

        # Tier 4-5: cinematic, WebGL, shaders, Three.js, complex 3D
        if tier >= 4:
            logger.info(f"Model: kimi_k2 (tier {tier} — cinematic/3D reasoning)")
            return "kimi_k2"

        # Tier 3: immersive GSAP, ScrollTrigger, parallax
        if tier == 3:
            logger.info(f"Model: glm5 (tier 3 — immersive structured output)")
            return "glm5"

        # Tier 2: interactive, hover effects, transitions
        if tier == 2:
            logger.info(f"Model: glm5 (tier 2 — interactive)")
            return "glm5"

        # Tier 0-1: utility, standard React/Vue/Next.js
        logger.info(f"Model: deepseek_v3 (tier {tier} — standard/fast)")
        return "deepseek_v3"

    async def stream(
        self,
        messages: list[dict],
        system: str,
        model_key: str | None = None,
        tier: int = 2,
        has_image: bool = False,
        features: list[str] | None = None,
        task_type: str = "generation",
        max_tokens_override: int | None = None,
    ) -> AsyncGenerator[str, None]:
        """Stream tokens from the selected model via Bedrock ConverseStream API.

        This is the core streaming method. It:
        1. Selects the model (or uses the provided key)
        2. Injects format enforcement into the system prompt
        3. Converts messages to Converse API format
        4. Streams tokens with automatic fallback on failure

        Args:
            messages: List of {"role": "user"|"assistant", "content": str|list}
            system: System prompt string
            model_key: Override model selection (e.g., "kimi_k2")
            tier: Complexity tier (0-5) for model routing
            has_image: Whether an image reference is attached
            features: List of feature IDs for routing decisions
            task_type: "generation"|"planning"|"worker"|"continuation"|"chat_refinement"|"diff"
            max_tokens_override: Override default max tokens
        """
        if not model_key:
            model_key = self.select_model(tier, has_image, features, task_type)

        # Inject format enforcement
        enhanced_system = self._inject_format_enforcement(system, model_key)

        # Build Converse API parameters
        converse_messages = self._build_converse_messages(messages, has_image)
        system_blocks = [{"text": enhanced_system}]
        max_tokens = max_tokens_override or self.max_tokens
        temperature = TEMPERATURE_PROFILES.get(task_type, 0.7)

        # Try primary model, then fallbacks
        models_to_try = [model_key] + MODEL_FALLBACK_CHAIN.get(model_key, [])
        last_error = None

        for attempt_key in models_to_try:
            model_id = MODELS.get(attempt_key, MODELS["glm5"])

            # Skip vision model for non-vision tasks (it's slower)
            if attempt_key == "qwen3_vl" and not has_image:
                continue

            for retry in range(MAX_RETRIES):
                try:
                    logger.info(
                        f"Streaming: model={attempt_key} ({model_id}), "
                        f"max_tokens={max_tokens}, temp={temperature}"
                    )

                    response = await asyncio.to_thread(
                        self.client.converse_stream,
                        modelId=model_id,
                        messages=converse_messages,
                        system=system_blocks,
                        inferenceConfig={
                            "maxTokens": max_tokens,
                            "temperature": temperature,
                        },
                    )

                    stream = response.get("stream")
                    if not stream:
                        logger.warning(f"No stream returned from {attempt_key}")
                        break

                    token_count = 0
                    for event in stream:
                        # Content tokens
                        if "contentBlockDelta" in event:
                            delta = event["contentBlockDelta"].get("delta", {})
                            text = delta.get("text", "")
                            if text:
                                token_count += 1
                                yield text

                        # Stream end
                        elif "messageStop" in event:
                            stop_reason = event["messageStop"].get("stopReason", "")
                            if stop_reason == "max_tokens":
                                logger.warning(
                                    f"Output truncated (max_tokens reached) on {attempt_key}"
                                )
                            return

                        # Metadata (usage stats)
                        elif "metadata" in event:
                            usage = event["metadata"].get("usage", {})
                            if usage:
                                logger.info(
                                    f"Usage: input={usage.get('inputTokens', '?')}, "
                                    f"output={usage.get('outputTokens', '?')}"
                                )

                    # If we got tokens, we're done
                    if token_count > 0:
                        return

                    # No tokens — try fallback
                    logger.warning(f"Zero tokens from {attempt_key}, trying fallback...")
                    break

                except ClientError as e:
                    error_code = e.response["Error"]["Code"]
                    error_msg = e.response["Error"].get("Message", "")
                    last_error = e

                    if error_code == "ThrottlingException":
                        wait_time = BASE_BACKOFF * (2 ** retry)
                        logger.warning(
                            f"Throttled ({attempt_key}), retry {retry + 1}/{MAX_RETRIES} "
                            f"in {wait_time:.1f}s"
                        )
                        await asyncio.sleep(wait_time)
                        continue

                    elif error_code in (
                        "ModelNotReadyException",
                        "ServiceUnavailableException",
                        "ModelTimeoutException",
                    ):
                        logger.warning(f"{attempt_key} unavailable ({error_code}), trying fallback...")
                        break

                    elif error_code == "ValidationException":
                        logger.error(f"Validation error on {attempt_key}: {error_msg}")
                        break  # Skip to fallback — this model can't handle the request

                    else:
                        logger.error(f"Bedrock error ({attempt_key}): {error_code} — {error_msg}")
                        break

                except Exception as e:
                    last_error = e
                    if retry < MAX_RETRIES - 1:
                        wait_time = BASE_BACKOFF * (2 ** retry)
                        logger.warning(
                            f"Stream error ({attempt_key}), retry {retry + 1}/{MAX_RETRIES}: {e}"
                        )
                        await asyncio.sleep(wait_time)
                        continue
                    logger.warning(f"All retries exhausted for {attempt_key}, trying fallback...")
                    break

            # Current model failed — log and try next
            if attempt_key != models_to_try[-1]:
                logger.info(f"Falling back from {attempt_key} to next model...")

        # All models exhausted
        error_msg = str(last_error) if last_error else "Unknown error"
        raise RuntimeError(
            f"All models exhausted. Last error: {error_msg}"
        )

    def _build_converse_messages(
        self, messages: list[dict], has_image: bool = False
    ) -> list[dict]:
        """Convert internal message format to Bedrock Converse API format.

        Converse API format:
        [
            {
                "role": "user",
                "content": [
                    {"text": "..."},
                    {"image": {"format": "png", "source": {"bytes": b"..."}}}
                ]
            }
        ]
        """
        converse_messages = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if isinstance(content, str):
                converse_messages.append({
                    "role": role,
                    "content": [{"text": content}],
                })

            elif isinstance(content, list):
                # Multi-part content (text + image)
                blocks = []
                for part in content:
                    if part.get("type") == "text":
                        blocks.append({"text": part.get("text", "")})
                    elif part.get("type") == "image":
                        # Convert from Anthropic image format to Converse format
                        source = part.get("source", {})
                        image_b64 = source.get("data", "")
                        media_type = source.get("media_type", "image/png")

                        # Determine format from media type
                        fmt_map = {
                            "image/png": "png",
                            "image/jpeg": "jpeg",
                            "image/webp": "webp",
                            "image/gif": "gif",
                        }
                        fmt = fmt_map.get(media_type, "png")

                        import base64
                        try:
                            image_bytes = base64.b64decode(image_b64)
                            blocks.append({
                                "image": {
                                    "format": fmt,
                                    "source": {"bytes": image_bytes},
                                }
                            })
                        except Exception as e:
                            logger.warning(f"Failed to decode image: {e}")
                            blocks.append({"text": "[Image could not be decoded]"})

                if not blocks:
                    blocks = [{"text": str(content)}]

                converse_messages.append({"role": role, "content": blocks})

            else:
                # Fallback: stringify
                converse_messages.append({
                    "role": role,
                    "content": [{"text": str(content)}],
                })

        return converse_messages

    def _inject_format_enforcement(self, system: str, model_key: str) -> str:
        """Inject strict format enforcement rules.

        All models on Bedrock (DeepSeek, Qwen, Kimi, GLM, Mistral) sometimes
        deviate from the // FILE: format. This block ensures compliance.
        """
        format_block = """

─────────────────────────────────────────────────────────────────────────
## CRITICAL: OUTPUT FORMAT (MUST FOLLOW EXACTLY)

Your multi-file output MUST use this EXACT format — no exceptions:

```
// FILE: package.json
{
  "name": "project-name",
  ...
}

// FILE: src/App.tsx
import React from 'react';
...

// FILE: src/components/Hero.tsx
import React from 'react';
...
```

FORMAT RULES:
1. ALL files go inside ONE single code fence (``` ... ```)
2. Each file starts with EXACTLY `// FILE: path/to/file.ext`
3. Do NOT use `# FILE:` or `### FILE:` or markdown headers for file markers
4. Do NOT put each file in its own separate code fence
5. Do NOT add prose/explanation between files — just the marker and code
6. The first line after the opening ``` must be `// FILE: package.json`
7. Every file must be COMPLETE — no truncation, no "// ... rest", no placeholders
8. Do NOT wrap the output in ```json or ```typescript — use plain ```

WRONG: `# FILE: src/App.tsx` or `### src/App.tsx` or separate fences per file
CORRECT: `// FILE: src/App.tsx` inside one unified fence
─────────────────────────────────────────────────────────────────────────
"""
        return system + format_block

    async def stream_continuation(
        self,
        messages: list[dict],
        system: str,
        partial_response: str,
        model_key: str | None = None,
    ) -> AsyncGenerator[str, None]:
        """Request a continuation of a truncated response.

        Appends the partial output as an assistant message, then asks
        the model to continue from exactly where it stopped.
        """
        continuation_messages = messages + [
            {"role": "assistant", "content": partial_response},
            {
                "role": "user",
                "content": (
                    "Your previous response was truncated mid-file. "
                    "Continue EXACTLY from where you stopped. "
                    "Do NOT repeat any code already written. "
                    "Do NOT add preamble or explanation — just continue the code. "
                    "Maintain the same // FILE: format."
                ),
            },
        ]

        async for token in self.stream(
            continuation_messages,
            system,
            model_key=model_key,
            task_type="continuation",
        ):
            yield token
