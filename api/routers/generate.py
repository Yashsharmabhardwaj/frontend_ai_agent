import json
import re
import uuid
import logging
from typing import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from ..models.request import GenerateRequest
from ..services.bedrock import BedrockClient
from ..services.reference_intake import ReferenceIntake
from ..services.prompt_builder import PromptBuilder
from ..services.complexity_analyser import ComplexityAnalyser
from ..services.framework_router import FrameworkRouter
from ..services.validator import validate_output
from ..services.project_planner import (
    plan_strategy,
    parse_architecture_plan,
    split_into_chunks,
)
from ..services.backend_planner import (
    needs_backend,
    plan_backend_stack,
    build_backend_intent,
)
from ..services.memory import AgentMemory
from ..services.integrity_checker import check_and_fix as integrity_check
from ..storage.dynamo import DynamoStorage
from ..storage.s3 import S3Storage
from ..storage.redis import RedisStorage

logger = logging.getLogger(__name__)
router = APIRouter()

bedrock = BedrockClient()
intake = ReferenceIntake()
prompt_builder = PromptBuilder()
complexity_analyser = ComplexityAnalyser()
framework_router = FrameworkRouter()
dynamo = DynamoStorage()
s3 = S3Storage()
redis_store = RedisStorage()
agent_memory = AgentMemory()


def sse_event(data: dict) -> str:
    """Format a dict as an SSE event."""
    return f"data: {json.dumps(data)}\n\n"


@router.post("/generate")
async def generate(request: Request, body: GenerateRequest):
    """Stream frontend code generation via SSE.

    For small projects: single-shot generation.
    For large projects (Amazon/Flipkart clones, multi-page apps):
      1. Plan architecture (file list)
      2. Generate each chunk of files separately
      3. Assemble and stream tokens as they arrive
    """
    client_ip = request.client.host if request.client else "unknown"
    allowed = await redis_store.check_rate_limit(client_ip)
    if not allowed:
        return StreamingResponse(
            iter([sse_event({"type": "error", "text": "Rate limit exceeded. Try again later."})]),
            media_type="text/event-stream",
        )

    session_id = body.session_id or str(uuid.uuid4())

    async def event_stream() -> AsyncGenerator[str, None]:
        try:
            yield sse_event({"type": "status", "text": "Analysing reference..."})

            reference = await intake.process(
                reference_type=body.reference_type.value,
                reference_value=body.reference_value,
                reference_image_b64=body.reference_image_b64,
            )

            yield sse_event({"type": "status", "text": "Determining complexity..."})
            complexity = complexity_analyser.analyse(
                reference, body.complexity, body.intent, body.features
            )

            yield sse_event({"type": "status", "text": f"Building {complexity.label} tier prompt..."})
            system_prompt = prompt_builder.build_system_prompt(body, reference, complexity)

            output_instruction = framework_router.get_output_instruction(body.framework.value)
            user_content = _build_user_message(body, output_instruction)

            has_image = reference.image_b64 is not None
            model_key = bedrock.select_model(
                tier=complexity.tier,
                has_image=has_image,
                features=body.features,
            )

            await dynamo.put_session(
                session_id=session_id,
                framework=body.framework.value,
                complexity=complexity.tier,
                intent=body.intent,
            )
            await dynamo.append_message(
                session_id=session_id,
                role="user",
                content=body.intent,
            )

            # Decide generation strategy based on scope
            strategy = plan_strategy(
                intent=body.intent,
                features=body.features,
                tier=complexity.tier,
                max_tokens=bedrock.max_tokens,
            )

            yield sse_event({
                "type": "status",
                "text": f"Strategy: {strategy.mode} ({strategy.estimated_files} files, ~{strategy.estimated_tokens} tokens)",
            })

            # Detect if backend is needed
            backend_needed, backend_categories = needs_backend(body.intent, body.features)
            backend_contract = None

            if backend_needed:
                yield sse_event({
                    "type": "status",
                    "text": f"Backend detected ({', '.join(backend_categories)}) — generating backend first...",
                })

                # Plan backend stack
                backend_stack = plan_backend_stack(body.intent, body.framework.value)

                yield sse_event({
                    "type": "status",
                    "text": f"Backend stack: {backend_stack.framework} + {backend_stack.database} ({backend_stack.project_type})",
                })

                # Generate backend
                backend_contract = ""
                async for event in _generate_backend(
                    body=body,
                    backend_stack=backend_stack,
                    model_key=model_key,
                    session_id=session_id,
                ):
                    yield event
                    # Capture the contract from the done event
                    if isinstance(event, str) and '"backend_contract"' in event:
                        try:
                            data = json.loads(event.replace("data: ", "").strip())
                            backend_contract = data.get("backend_contract", "")
                        except Exception:
                            pass

            # Generate frontend (with backend contract if available)
            if strategy.mode == "chunked":
                async for event in _chunked_generation(
                    body=body,
                    system_prompt=system_prompt,
                    user_content=user_content,
                    model_key=model_key,
                    has_image=has_image,
                    reference=reference,
                    session_id=session_id,
                    complexity_tier=complexity.tier,
                ):
                    yield event
            else:
                async for event in _single_shot_generation(
                    body=body,
                    system_prompt=system_prompt,
                    user_content=user_content,
                    model_key=model_key,
                    has_image=has_image,
                    reference=reference,
                    session_id=session_id,
                    backend_contract=backend_contract,
                ):
                    yield event

        except Exception as e:
            logger.error(f"Generation error: {e}", exc_info=True)
            yield sse_event({"type": "error", "text": f"Generation failed: {str(e)}"})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


async def _single_shot_generation(
    body, system_prompt, user_content, model_key, has_image, reference, session_id,
    backend_contract: str = "",
) -> AsyncGenerator[str, None]:
    """Standard single-shot generation for small/medium projects.

    If backend_contract is provided, the frontend integration prompt and
    contract are appended so the frontend wires up to the backend correctly.
    """
    yield sse_event({"type": "status", "text": f"Generating with {model_key}..."})

    # If a backend exists, inject integration instructions into the system prompt
    if backend_contract:
        backend_integration = prompt_builder._templates.get("frontend_with_backend", "")
        if backend_integration:
            system_prompt = system_prompt + "\n\n---\n\n" + backend_integration + "\n\n---\n\n" + backend_contract

    messages = _build_messages(user_content, reference)

    full_response = ""
    current_file = ""
    async for token in bedrock.stream(
        messages, system_prompt,
        model_key=model_key,
        tier=0,
        has_image=has_image,
        features=body.features,
    ):
        full_response += token
        yield sse_event({"type": "token", "text": token})

        # Detect file boundaries for progress logging
        if "// FILE: " in token or (full_response.endswith("// FILE: ") or "// FILE:" in full_response[-50:]):
            # Extract the latest file path
            last_file_idx = full_response.rfind("// FILE: ")
            if last_file_idx != -1:
                line_end = full_response.find("\n", last_file_idx)
                if line_end != -1:
                    new_file = full_response[last_file_idx + 9:line_end].strip()
                    if new_file != current_file:
                        current_file = new_file
                        logger.info(f"  🔨 Generating: {current_file}")
                        yield sse_event({"type": "status", "text": f"Writing: {current_file}"})

    code = _extract_code(full_response)
    code = _normalize_code_output(code)

    # Run integrity check — fixes missing files, corrupted configs, import mismatches
    if code and "// FILE:" in code:
        code, integrity_report = integrity_check(code, body.framework.value)
        if integrity_report.fixes_applied:
            yield sse_event({
                "type": "status",
                "text": f"Auto-fixed {integrity_report.issues_fixed} build issues ✓",
            })

    # Validate and auto-fix if truncated
    if code:
        validation = validate_output(code, body.framework.value)
        if validation.is_broken:
            # Record this failure for future learning
            agent_memory.record_failure(
                session_id=session_id,
                intent=body.intent,
                framework=body.framework.value,
                tier=0,  # tier passed in body
                failure_type="broken_brackets" if "brace" in validation.error.lower() or "paren" in validation.error.lower() else "truncation",
                details=validation.error,
            )

            yield sse_event({
                "type": "warning",
                "text": f"Output incomplete — auto-fixing… ({validation.error})",
            })
            continuation = ""
            async for token in bedrock.stream_continuation(
                messages, system_prompt, full_response, model_key=model_key
            ):
                continuation += token
                yield sse_event({"type": "token", "text": token})
            full_response += continuation
            code = _extract_code(full_response)
            code = _normalize_code_output(code)

            revalidation = validate_output(code, body.framework.value)
            if revalidation.is_valid:
                yield sse_event({"type": "status", "text": "Auto-fix complete ✓"})
                # Record the fix
                agent_memory.record_failure(
                    session_id=session_id,
                    intent=body.intent,
                    framework=body.framework.value,
                    tier=0,
                    failure_type="truncation",
                    details=validation.error,
                    fix_applied="auto-continuation succeeded",
                )
        elif validation.is_valid:
            yield sse_event({"type": "validated", "text": "Code passes validation ✓"})

    await dynamo.append_message(
        session_id=session_id,
        role="assistant",
        content=full_response,
        code=code,
    )

    snapshot_url = ""
    if code:
        snapshot_url = await s3.save_snapshot(
            session_id=session_id,
            code=code,
            framework=body.framework.value,
            target="frontend",
        )

    yield sse_event({
        "type": "done",
        "session_id": session_id,
        "snapshot_url": snapshot_url,
    })


async def _generate_backend(
    body, backend_stack, model_key, session_id
) -> AsyncGenerator[str, None]:
    """Generate backend codebase with autonomous stack decisions.

    Builds a separate prompt for the backend, streams it, extracts the
    code AND the API contract, then yields a special event with the contract
    so the frontend generation can use it.
    """
    # Load backend system prompt
    backend_template = prompt_builder._templates.get("backend_base", "")
    if not backend_template:
        yield sse_event({
            "type": "warning",
            "text": "Backend template not loaded — skipping backend generation.",
        })
        return

    # Build backend-specific intent
    backend_intent = build_backend_intent(body.intent, backend_stack)

    # Backend system prompt
    backend_system = backend_template

    # Backend user message
    backend_messages = [{"role": "user", "content": backend_intent}]

    yield sse_event({"type": "status", "text": "Streaming backend code..."})

    full_backend = ""
    async for token in bedrock.stream(
        backend_messages,
        backend_system,
        model_key=model_key,
        tier=2,
        has_image=False,
        features=[],
    ):
        full_backend += token
        yield sse_event({"type": "token", "text": token, "target": "backend"})

    # Extract backend code
    backend_code = _extract_code(full_backend)
    backend_code = _normalize_code_output(backend_code)

    # Strip "backend/" prefix from file paths (S3 already saves to backend/ subfolder)
    backend_code = re.sub(r"// FILE: backend/", "// FILE: ", backend_code)

    # Extract API contract section
    contract = _extract_api_contract(full_backend)

    # Save backend separately
    if backend_code:
        await s3.save_snapshot(
            session_id=session_id,
            code=backend_code,
            framework=backend_stack.framework,
            target="backend",
        )

    yield sse_event({
        "type": "backend_done",
        "text": "Backend generated ✓",
        "backend_contract": contract,
    })


def _extract_api_contract(response: str) -> str:
    """Extract the ## API Contract section from backend output."""
    contract_start = response.find("## API Contract")
    if contract_start == -1:
        return ""

    # Find the end (next ## section or end of string)
    rest = response[contract_start:]
    next_section = re.search(r"\n## (?!API Contract)", rest[15:])
    if next_section:
        return rest[:next_section.start() + 15].strip()
    return rest.strip()


def _normalize_code_output(code: str) -> str:
    """Post-process extracted code to ensure consistent // FILE: format.

    Fixes common issues from DeepSeek/Qwen models:
    - Removes thinking/reasoning blocks (<think>...</think>)
    - Removes CREATIVE BRIEF blocks (they're useful context but not code)
    - Ensures every file marker is exactly `// FILE: path`
    - Removes empty files or duplicate markers
    - Strips trailing whitespace and normalizes line endings
    """
    if not code or not code.strip():
        return ""

    # Remove <think>...</think> blocks (DeepSeek R1 reasoning traces)
    code = re.sub(r"<think>[\s\S]*?</think>", "", code)

    # Remove CREATIVE BRIEF section if it leaked into code
    code = re.sub(r"## CREATIVE BRIEF[\s\S]*?(?=// FILE:)", "", code)

    # Remove any markdown prose that leaked before the first // FILE:
    first_file = code.find("// FILE:")
    if first_file > 0:
        # Check if there's actual code before the first marker (unlikely but possible)
        pre_content = code[:first_file].strip()
        if not pre_content or not any(c in pre_content for c in ["{", "(", "<", "import", "const", "function"]):
            code = code[first_file:]

    # Normalize line endings
    code = code.replace("\r\n", "\n")

    # Remove stray code fence markers that might have leaked through
    code = re.sub(r"^```\w*\s*$", "", code, flags=re.MULTILINE)

    # Remove ## Breakdown section if it leaked into code
    breakdown_idx = code.find("\n## Breakdown")
    if breakdown_idx != -1:
        code = code[:breakdown_idx]

    # Remove duplicate consecutive // FILE: markers for the same file
    lines = code.split("\n")
    cleaned_lines = []
    last_file_marker = ""
    for line in lines:
        if line.startswith("// FILE: "):
            if line == last_file_marker:
                continue  # Skip duplicate
            last_file_marker = line
        cleaned_lines.append(line)

    code = "\n".join(cleaned_lines).strip()

    # Final validation: ensure we have at least one // FILE: marker
    if "// FILE:" not in code and len(code) > 100:
        # The code might be a single file without markers — that's OK for vanilla/webgl
        pass

    return code


async def _chunked_generation(
    body, system_prompt, user_content, model_key, has_image, reference, session_id,
    complexity_tier: int = 2,
) -> AsyncGenerator[str, None]:
    """PARALLEL chunked generation for large projects.

    Flow:
    1. Plan architecture (file list)
    2. Split into chunks
    3. Fire ALL chunks in PARALLEL (like assigning tasks to a team)
    4. Collect results as they complete
    5. Assemble final project

    This is 3-5x faster than sequential generation.
    """
    yield sse_event({
        "type": "status",
        "text": "Large project — planning architecture...",
    })

    # Step 1: Get architecture plan
    plan_prompt = prompt_builder.build_plan_prompt(
        intent=body.intent,
        framework=body.framework.value,
        user_content=user_content,
        complexity_tier=complexity_tier,
    )
    messages = _build_messages(plan_prompt, reference)

    plan_text = ""
    async for token in bedrock.stream(
        messages, system_prompt,
        model_key=None,  # Let select_model choose based on task_type
        has_image=has_image,
        features=body.features,
        task_type="planning",
    ):
        plan_text += token

    # Parse the plan
    files = parse_architecture_plan(plan_text)

    if not files:
        yield sse_event({"type": "status", "text": "Plan parsing failed — falling back to single-shot..."})
        async for event in _single_shot_generation(
            body, system_prompt, user_content, model_key, has_image, reference, session_id
        ):
            yield event
        return

    chunks = split_into_chunks(files, tier=complexity_tier)
    total_chunks = len(chunks)

    yield sse_event({
        "type": "status",
        "text": f"Architecture planned: {len(files)} files, {total_chunks} workers assigned.",
    })
    yield sse_event({
        "type": "plan",
        "files": [f["path"] for f in files],
        "chunks": total_chunks,
    })

    # Build project context (shared across all workers)
    project_context = f"""Project: {body.intent}
Framework: {body.framework.value}
Total files: {len(files)}

Full file list:
{chr(10).join(f"- {f['path']}: {f['description']}" for f in files)}"""

    # Step 2: Determine parallelism strategy
    # First chunk (foundation: config, types, utils) must go first — others depend on it
    # Remaining chunks can run in parallel
    foundation_chunk = chunks[0] if chunks else []
    parallel_chunks = chunks[1:] if len(chunks) > 1 else []

    # Generate foundation first (other chunks import from these files)
    yield sse_event({
        "type": "status",
        "text": f"Worker 1/{total_chunks}: Foundation (config, types, utils)...",
    })

    foundation_paths = [f["path"] for f in foundation_chunk]
    foundation_prompt = prompt_builder.build_chunk_prompt(
        chunk=foundation_chunk,
        chunk_index=0,
        total_chunks=total_chunks,
        project_context=project_context,
        already_generated=[],
        framework=body.framework.value,
        complexity_tier=complexity_tier,
    )

    foundation_response = ""
    async for token in bedrock.stream(
        [{"role": "user", "content": foundation_prompt}],
        system_prompt,
        model_key=None,
        has_image=False,
        features=body.features,
        task_type="worker",
    ):
        foundation_response += token
        yield sse_event({"type": "token", "text": token})

    foundation_code = _extract_code(foundation_response)
    foundation_code = _normalize_code_output(foundation_code)
    all_code_parts = [foundation_code] if foundation_code else []
    all_generated_paths = list(foundation_paths)

    yield sse_event({"type": "status", "text": f"Foundation complete ✓ ({len(foundation_paths)} files)"})

    # Step 3: Fire remaining chunks IN PARALLEL
    if parallel_chunks:
        yield sse_event({
            "type": "status",
            "text": f"Launching {len(parallel_chunks)} parallel workers...",
        })

        # Create all chunk tasks
        async def generate_chunk(chunk, chunk_idx):
            """Worker function — generates one chunk independently."""
            chunk_prompt = prompt_builder.build_chunk_prompt(
                chunk=chunk,
                chunk_index=chunk_idx + 1,
                total_chunks=total_chunks,
                project_context=project_context,
                already_generated=all_generated_paths,  # foundation files
                framework=body.framework.value,
                complexity_tier=complexity_tier,
            )

            chunk_response = ""
            async for token in bedrock.stream(
                [{"role": "user", "content": chunk_prompt}],
                system_prompt,
                model_key=None,
                has_image=False,
                features=body.features,
                task_type="worker",
            ):
                chunk_response += token

            return _normalize_code_output(_extract_code(chunk_response)), [f["path"] for f in chunk]

        # Run all parallel chunks concurrently
        import asyncio
        tasks = [
            generate_chunk(chunk, idx)
            for idx, chunk in enumerate(parallel_chunks)
        ]

        # Use asyncio.as_completed to stream progress as workers finish
        completed = 0
        for coro in asyncio.as_completed(tasks):
            chunk_code, chunk_paths = await coro
            completed += 1

            if chunk_code:
                all_code_parts.append(chunk_code)
                all_generated_paths.extend(chunk_paths)

            yield sse_event({
                "type": "status",
                "text": f"Worker {completed + 1}/{total_chunks} complete ✓ ({', '.join(chunk_paths[:2])}{'...' if len(chunk_paths) > 2 else ''})",
            })
            # Stream a marker so the UI knows progress is happening
            yield sse_event({"type": "token", "text": f"\n\n// === Worker {completed + 1} output ===\n\n"})
            if chunk_code:
                yield sse_event({"type": "token", "text": chunk_code[:200] + "..."})

    # Step 4: Assemble all chunks
    if all_code_parts:
        full_code = "\n\n".join(all_code_parts)
        yield sse_event({
            "type": "status",
            "text": f"All {total_chunks} workers done. Assembling {len(all_generated_paths)} files...",
        })

        # Run integrity check on assembled output
        if "// FILE:" in full_code:
            full_code, integrity_report = integrity_check(full_code, body.framework.value)
            if integrity_report.fixes_applied:
                yield sse_event({
                    "type": "status",
                    "text": f"Auto-fixed {integrity_report.issues_fixed} build issues ✓",
                })

        yield sse_event({"type": "validated", "text": f"Project complete: {len(all_generated_paths)} files generated ✓"})
    else:
        full_code = ""
        yield sse_event({"type": "warning", "text": "No code was generated from workers."})

    # Save
    await dynamo.append_message(
        session_id=session_id,
        role="assistant",
        content=f"[Chunked generation: {len(files)} files]\n\n{full_code[:500]}...",
        code=full_code,
    )

    snapshot_url = ""
    if full_code:
        snapshot_url = await s3.save_snapshot(
            session_id=session_id,
            code=full_code,
            framework=body.framework.value,
            target="frontend",
        )

    yield sse_event({
        "type": "done",
        "session_id": session_id,
        "snapshot_url": snapshot_url,
    })


def _build_messages(user_content: str, reference) -> list[dict]:
    """Build the messages array for the LLM."""
    if reference and reference.image_b64:
        return [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": reference.image_b64,
                        },
                    },
                    {"type": "text", "text": user_content},
                ],
            }
        ]
    return [{"role": "user", "content": user_content}]


def _build_user_message(body: GenerateRequest, output_instruction: str) -> str:
    """Build the user message from the request."""
    parts = [
        f"## Intent\n{body.intent}",
        f"\n## Framework\n{body.framework.value}",
    ]

    if body.features:
        parts.append(f"\n## Features\n{', '.join(body.features)}")

    if body.reference_value:
        parts.append(f"\n## Reference\n{body.reference_value}")

    parts.append(f"\n## Output Format\n{output_instruction}")

    if body.extra_instructions:
        parts.append(f"\n## Extra Instructions\n{body.extra_instructions}")

    return "\n".join(parts)


def _extract_code(response: str) -> str:
    """Extract code from the response and normalize to // FILE: format.

    Handles ALL output formats from DeepSeek/Qwen models on Bedrock:
    1. // FILE: markers inside a single code fence (IDEAL — what we ask for)
    2. // FILE: markers scattered in response (no fence)
    3. # FILE: markers (markdown heading) + code fences per file (DeepSeek R1 format)
    4. ### 📁 filename or ### `filename` headers + code fences
    5. **filename** or `filename` bold/code markers + code fences
    6. Numbered file markers: 1. `src/App.tsx` + code fence
    7. Single code fence (vanilla/webgl single-file)

    All formats are normalized to the standard:
        // FILE: path/to/file.ext
        <code>

    This ensures the downstream parser (in the frontend) always gets consistent output.
    """
    if not response or not response.strip():
        return ""

    # ─── Strategy 1: Single code fence with // FILE: markers (ideal format) ───
    # Look for a single large code fence containing multiple // FILE: markers
    single_fence_pattern = r"```(?:\w*)\n((?:// FILE: .+\n[\s\S]*?))\s*```"
    single_fence_match = re.search(single_fence_pattern, response, re.DOTALL)
    if single_fence_match:
        content = single_fence_match.group(1).strip()
        file_count = content.count("// FILE: ")
        if file_count >= 2:
            return content

    # ─── Strategy 2: Multiple // FILE: markers anywhere in response ───
    file_marker_positions = [m.start() for m in re.finditer(r"// FILE: ", response)]
    if len(file_marker_positions) >= 2:
        # Extract from first marker to end (or to ## Breakdown section)
        start = file_marker_positions[0]
        breakdown_start = response.find("## Breakdown", start)
        creative_brief_end = response.find("## CREATIVE BRIEF", start)

        end = len(response)
        if breakdown_start != -1:
            end = min(end, breakdown_start)

        extracted = response[start:end].strip()
        # Clean out any stray code fence markers
        extracted = re.sub(r"```\w*\n?", "", extracted)
        extracted = re.sub(r"\n```\s*$", "", extracted)

        # Verify we got actual code (not just markers)
        if len(extracted) > 200:
            return extracted

    # ─── Strategy 3: # FILE: or ## FILE: markers + code fences (DeepSeek R1 format) ───
    md_file_pattern = r"^#{1,4}\s*(?:FILE:|file:)\s*(.+?)\s*$\n+```(?:\w*)\n(.*?)```"
    md_files = re.findall(md_file_pattern, response, re.MULTILINE | re.DOTALL)

    if md_files and len(md_files) >= 2:
        parts = []
        for filepath, content in md_files:
            filepath = filepath.strip().strip("`'\"")
            parts.append(f"// FILE: {filepath}\n{content.strip()}")
        return "\n\n".join(parts)

    # ─── Strategy 4: Markdown headers (### 📁 filename, ### `filename`, **filename**) ───
    md_header_patterns = [
        # ### 📁 src/App.tsx or ### 📁 `src/App.tsx`
        r"#{2,4}\s*(?:📁\s*)?[`']?([^\n`']+\.\w{1,5})[`']?\s*\n+```(?:\w*)\n(.*?)```",
        # **src/App.tsx** followed by code fence
        r"\*\*([^\n*]+\.\w{1,5})\*\*\s*\n+```(?:\w*)\n(.*?)```",
        # `src/App.tsx` (backtick-wrapped filename) followed by code fence
        r"^`([^`\n]+\.\w{1,5})`\s*\n+```(?:\w*)\n(.*?)```",
    ]

    for pattern in md_header_patterns:
        matches = re.findall(pattern, response, re.MULTILINE | re.DOTALL)
        if matches and len(matches) >= 2:
            parts = []
            for filepath, content in matches:
                filepath = filepath.strip().strip("`'\"")
                # Remove leading path noise (e.g., "File: " prefix)
                filepath = re.sub(r"^(?:File|file):\s*", "", filepath)
                parts.append(f"// FILE: {filepath}\n{content.strip()}")
            return "\n\n".join(parts)

    # ─── Strategy 5: Numbered file list (1. `src/App.tsx`) + code fences ───
    numbered_pattern = r"^\d+\.\s*[`']?([^\n`']+\.\w{1,5})[`']?\s*\n+```(?:\w*)\n(.*?)```"
    numbered_files = re.findall(numbered_pattern, response, re.MULTILINE | re.DOTALL)

    if numbered_files and len(numbered_files) >= 2:
        parts = []
        for filepath, content in numbered_files:
            filepath = filepath.strip().strip("`'\"")
            parts.append(f"// FILE: {filepath}\n{content.strip()}")
        return "\n\n".join(parts)

    # ─── Strategy 6: Multiple separate code fences with // FILE: inside each ───
    fence_pattern = r"```(?:\w*)\n(// FILE: .+?)```"
    file_blocks = re.findall(fence_pattern, response, re.DOTALL)

    if file_blocks and len(file_blocks) >= 2:
        merged = "\n\n".join(block.strip() for block in file_blocks)
        return merged

    # ─── Strategy 7: Python comment-style file markers (backend generation) ───
    # Pattern: `# path/to/file.ext` or `# filename.ext` followed by code
    # This handles the case where models use Python comments instead of // FILE:
    py_comment_pattern = r"^# ((?:app|tests|alembic|src|lib|config|utils|services|routers|models|schemas|middleware|core)/[^\n]+\.\w{1,5}|(?:requirements|Dockerfile|docker-compose|\.env|README|Makefile|setup|manage|wsgi|asgi)[^\n]*)\s*$"
    py_markers = list(re.finditer(py_comment_pattern, response, re.MULTILINE))

    if len(py_markers) >= 3:
        parts = []
        for i, match in enumerate(py_markers):
            filepath = match.group(1).strip()
            start = match.end()
            end = py_markers[i + 1].start() if i + 1 < len(py_markers) else len(response)
            content = response[start:end].strip()
            # Remove wrapping code fences if present
            content = re.sub(r'^```\w*\n', '', content)
            content = re.sub(r'\n```\s*$', '', content)
            # Remove leading/trailing triple-quote docstrings used as content markers
            content = re.sub(r'^"""[\s\S]*?"""\s*\n?', '', content)
            if content and len(content) > 10:
                parts.append(f"// FILE: {filepath}\n{content}")
        if len(parts) >= 3:
            return "\n\n".join(parts)

    # ─── Strategy 8: Multiple code fences — try to infer filenames from context ───
    # Look for patterns like "Here's the `package.json`:" followed by a code fence
    contextual_pattern = r"(?:(?:Here'?s?|Create|The)\s+(?:the\s+)?)?[`']([^`'\n]+\.\w{1,5})[`'](?:\s*(?:file)?:?)?\s*\n+```(?:\w*)\n(.*?)```"
    contextual_files = re.findall(contextual_pattern, response, re.MULTILINE | re.DOTALL)

    if contextual_files and len(contextual_files) >= 2:
        parts = []
        for filepath, content in contextual_files:
            filepath = filepath.strip()
            parts.append(f"// FILE: {filepath}\n{content.strip()}")
        return "\n\n".join(parts)

    # ─── Strategy 9: Single code fence (for vanilla/webgl single-file output) ───
    pattern = r"```(?:\w+)?\n(.*?)```"
    match = re.search(pattern, response, re.DOTALL)
    if match:
        return match.group(1).strip()

    # ─── Fallback: return raw response (let downstream handle it) ───
    return response
