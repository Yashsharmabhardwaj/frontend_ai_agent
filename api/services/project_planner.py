"""
Project planner — elastic generation strategy.

Handles everything from "build a todo" (1 call, 1000 tokens)
to a full 50-component app spec (10+ calls, 100K+ tokens).

The strategy is:
1. Estimate scope from the intent/prompt length
2. Choose strategy: single-shot, continuation, or chunked
3. Execute with automatic scaling
"""

import re
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class GenerationStrategy:
    """Describes how to generate this project."""

    mode: str  # "single" | "chunked"
    estimated_files: int
    estimated_tokens: int
    max_tokens_per_call: int
    num_passes: int
    reason: str


def plan_strategy(intent: str, features: list[str], tier: int, max_tokens: int = 32768) -> GenerationStrategy:
    """Determine the optimal generation strategy based on scope.

    This is the core decision function. It looks at:
    1. Intent length (longer = more detailed = more to build)
    2. Keywords that indicate scope
    3. Feature count (more features = more code)
    4. Tier (higher tier = more code per component)

    Returns a strategy that tells the generator how to proceed.
    """
    intent_lower = intent.lower()
    intent_length = len(intent)

    # Estimate file count
    estimated_files = _estimate_file_count(intent_lower, features, tier)

    # Estimate tokens needed
    tokens_per_file = _tokens_per_file_by_tier(tier)
    estimated_tokens = estimated_files * tokens_per_file

    # Add overhead for features
    feature_overhead = len(features) * 800  # each feature adds ~800 tokens
    estimated_tokens += feature_overhead

    # Decision: can it fit in one call?
    usable_tokens = int(max_tokens * 0.85)  # leave 15% buffer

    if estimated_tokens <= usable_tokens:
        return GenerationStrategy(
            mode="single",
            estimated_files=estimated_files,
            estimated_tokens=estimated_tokens,
            max_tokens_per_call=max_tokens,
            num_passes=1,
            reason=f"Fits in single call ({estimated_tokens} tokens estimated, {usable_tokens} available)",
        )
    else:
        # Calculate how many passes needed
        num_passes = max(2, (estimated_tokens // usable_tokens) + 1)
        return GenerationStrategy(
            mode="chunked",
            estimated_files=estimated_files,
            estimated_tokens=estimated_tokens,
            max_tokens_per_call=max_tokens,
            num_passes=num_passes,
            reason=f"Too large for single call ({estimated_tokens} tokens > {usable_tokens}). Using {num_passes} passes.",
        )


def _estimate_file_count(intent_lower: str, features: list[str], tier: int) -> int:
    """Estimate how many files this project needs."""

    # Base count from tier
    base = {0: 5, 1: 8, 2: 12, 3: 15, 4: 18, 5: 20}.get(tier, 10)

    # Intent-based multipliers
    if _is_minimal(intent_lower):
        base = min(base, 6)
    elif _is_large_app(intent_lower):
        base = max(base, 25)
    elif _is_multi_page(intent_lower):
        base = max(base, 15)

    # Long detailed prompts usually mean more components
    if len(intent_lower) > 500:
        base = max(base, 20)
    elif len(intent_lower) > 1000:
        base = max(base, 30)

    # Features add files
    heavy_features = {"particles", "shaders", "post-processing", "physics"}
    base += sum(2 for f in features if f in heavy_features)

    # Count explicit section/component mentions in the intent
    section_keywords = re.findall(
        r'\b(section|page|component|screen|view|panel|modal|drawer|sidebar|navbar|footer|header|form|card|grid|table|chart)\b',
        intent_lower
    )
    if len(section_keywords) > 5:
        base = max(base, len(section_keywords) * 2)

    return base


def _tokens_per_file_by_tier(tier: int) -> int:
    """Average tokens per file based on complexity tier."""
    return {
        0: 300,   # utility: simple components
        1: 400,   # standard: CSS + logic
        2: 500,   # immersive: GSAP animations
        3: 600,   # immersive+: complex animations
        4: 700,   # cinematic: Three.js components
        5: 800,   # webgl: shaders + scene management
    }.get(tier, 500)


def _is_minimal(intent_lower: str) -> bool:
    """Check if this is a minimal/simple request."""
    minimal_patterns = [
        r"^build\s+(a|an)\s+\w+\s*(app|page|form|component)?$",
        r"^(simple|basic|minimal)\s+",
        r"^(todo|calculator|counter|timer|clock)\s*",
    ]
    for pattern in minimal_patterns:
        if re.match(pattern, intent_lower.strip()):
            return True
    # Very short intents are usually simple
    return len(intent_lower) < 40


def _is_large_app(intent_lower: str) -> bool:
    """Check if this is a large multi-component app."""
    large_keywords = [
        "amazon", "flipkart", "shopify", "ebay", "clone",
        "full app", "full website", "complete website", "complete app",
        "e-commerce", "ecommerce", "marketplace",
        "with authentication", "with auth", "with login",
        "with cart", "with checkout", "with payment",
        "saas platform", "admin panel with",
        "multiple pages", "multi-page",
    ]
    return any(kw in intent_lower for kw in large_keywords)


def _is_multi_page(intent_lower: str) -> bool:
    """Check if this needs multiple pages/routes."""
    multi_keywords = [
        "pages", "routes", "navigation between",
        "home page", "about page", "contact page",
        "product page", "detail page", "list page",
    ]
    return any(kw in intent_lower for kw in multi_keywords)


def parse_architecture_plan(plan_text: str) -> list[dict]:
    """Parse the LLM's architecture plan into a structured file list."""
    files = []

    # Try structured format: - FILE: path | type | description
    pattern = r"[-*]\s*FILE:\s*([^\|]+)\|([^\|]+)\|(.+)"
    matches = re.findall(pattern, plan_text)

    for path, file_type, description in matches:
        files.append({
            "path": path.strip(),
            "type": file_type.strip().lower(),
            "description": description.strip(),
        })

    # Fallback: extract file paths
    if not files:
        path_pattern = r"(?:src/|app/|components/|pages/|hooks/|utils/|lib/|styles/)\S+\.\w+"
        paths = re.findall(path_pattern, plan_text)
        for path in paths:
            files.append({
                "path": path,
                "type": "component",
                "description": f"File: {path}",
            })

    return files


def split_into_chunks(files: list[dict], tokens_per_chunk: int = 20_000, tier: int = 2) -> list[list[dict]]:
    """Split file list into chunks that fit within token limits."""
    if not files:
        return []

    tpf = _tokens_per_file_by_tier(tier)
    files_per_chunk = max(3, tokens_per_chunk // tpf)

    chunks = []
    # First chunk: always config + types + utils (foundation)
    config_files = [f for f in files if f["type"] in ("config", "type", "util", "style")]
    component_files = [f for f in files if f not in config_files]

    if config_files:
        chunks.append(config_files)

    # Remaining chunks
    current_chunk = []
    for f in component_files:
        current_chunk.append(f)
        if len(current_chunk) >= files_per_chunk:
            chunks.append(current_chunk)
            current_chunk = []

    if current_chunk:
        chunks.append(current_chunk)

    return chunks
