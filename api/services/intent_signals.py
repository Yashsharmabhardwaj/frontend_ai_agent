"""
Shared intent analysis for tier routing, planning, and 3D pipelines.

Centralizes keyword detection so complexity, Bedrock pipelines, and planners
stay consistent.
"""

import re
from dataclasses import dataclass

# Minimum tier when user wants real-time 3D / WebGL (not CSS 3D transforms only)
THREE_D_INTENT_KEYWORDS = [
    "three.js",
    "threejs",
    "webgl",
    "react three fiber",
    "react-three-fiber",
    "@react-three/fiber",
    "@react-three/drei",
    "r3f",
    "drei",
    "glb",
    "gltf",
    "usdz",
    "3d model",
    "3d scene",
    "3d website",
    "3d experience",
    "3d product",
    "3d configurator",
    "3d showcase",
    "3d hero",
    "3d watch",
    "3d object",
    "hyper-realistic 3d",
    "webxr",
    "babylon.js",
    "babylonjs",
    "canvas texture",
    "shader material",
    "custom shader",
    "orbitcontrols",
    "usegltf",
    "useloadgltf",
]

# Whole-word simple-app signals — only downgrade tier when the app IS simple
SIMPLE_INTENT_KEYWORDS = [
    "todo",
    "to-do",
    "calculator",
    "counter",
    "timer",
    "crud",
    "dashboard",
    "admin panel",
    "login page",
    "sign in page",
    "sign-in page",
    "signup page",
    "sign-up page",
    "register page",
    "registration form",
    "contact form",
    "simple landing",
    "basic landing",
    "minimal landing",
]

# Phrases that contain simple keywords but are NOT simple apps
SIMPLE_KEYWORD_FALSE_POSITIVES = [
    r"newsletter\s+signup",
    r"email\s+signup",
    r"signup\s+form",
    r"sign[\s-]?up\s+cta",
    r"luxury\s+newsletter",
    r"data\s+table",
    r"pricing\s+table",
    r"comparison\s+table",
    r"tablet",
    r"tabletop",
    r"table\s+of\s+contents",
    r"clean\s+code",
    r"clean\s+architecture",
    r"list\s+of\s+",
    r"feature\s+list",
    r"bullet\s+list",
    r"basic\s+info",
    r"basic\s+plan",
]


@dataclass
class ThreeDIntent:
    """Result of 3D intent detection."""

    detected: bool
    minimum_tier: int
    matched: list[str]
    requires_chunked: bool


def intent_is_3d(intent: str) -> bool:
    """True when the brief requires WebGL / Three.js / R3F."""
    return analyze_3d_intent(intent).detected


def analyze_3d_intent(intent: str) -> ThreeDIntent:
    """Detect 3D/WebGL work and recommended minimum tier."""
    if not intent:
        return ThreeDIntent(False, 0, [], False)

    intent_lower = intent.lower()
    matched: list[str] = []

    for keyword in THREE_D_INTENT_KEYWORDS:
        if keyword in intent_lower:
            matched.append(keyword)

    # Word-boundary 3d (avoid matching unrelated tokens)
    if re.search(r"\b3d\b", intent_lower) and "3d" not in matched:
        matched.append("3d")

    detected = len(matched) > 0
    if not detected:
        return ThreeDIntent(False, 0, [], False)

    # Shaders / post-processing in brief → tier 5
    heavy = any(
        k in intent_lower
        for k in (
            "shader",
            "post-processing",
            "postprocessing",
            "raytracing",
            "ray tracing",
            "physics",
            "bloom",
            "ssao",
        )
    )
    minimum_tier = 5 if heavy else 4

    # Large cinematic 3D sites should use chunked generation
    requires_chunked = (
        len(intent) > 600
        or len(re.findall(r"\bsection\b", intent_lower)) >= 4
        or "configurator" in intent_lower
        or "showcase" in intent_lower
    )

    return ThreeDIntent(detected, minimum_tier, matched, requires_chunked)


def intent_is_simple_utility(intent: str) -> bool:
    """True only for genuinely simple utility apps (tier 0).

    3D intents never qualify. Compound phrases like 'newsletter signup' are excluded.
    """
    if not intent:
        return False

    if intent_is_3d(intent):
        return False

    intent_lower = intent.lower()

    for pattern in SIMPLE_KEYWORD_FALSE_POSITIVES:
        if re.search(pattern, intent_lower):
            # Still allow if the whole brief is clearly a tiny utility
            if len(intent_lower) > 200:
                continue

    for keyword in SIMPLE_INTENT_KEYWORDS:
        if " " in keyword:
            if keyword in intent_lower:
                return True
        elif re.search(r"\b" + re.escape(keyword) + r"\b", intent_lower):
            # Extra guard: bare "form" / "login" in long luxury briefs
            if keyword in ("form", "login", "register", "signup", "list", "table", "basic", "clean", "simple"):
                if len(intent_lower) > 250:
                    continue
            return True

    return False


def matched_simple_keywords(intent: str) -> list[str]:
    """Keywords that triggered simple-tier detection (for logging)."""
    if not intent or intent_is_3d(intent):
        return []

    intent_lower = intent.lower()
    matched = []
    for keyword in SIMPLE_INTENT_KEYWORDS:
        if " " in keyword:
            if keyword in intent_lower:
                matched.append(keyword)
        elif re.search(r"\b" + re.escape(keyword) + r"\b", intent_lower):
            if keyword in ("form", "login", "register", "signup", "list", "table", "basic", "clean", "simple"):
                if len(intent_lower) > 250:
                    continue
            matched.append(keyword)
    return matched
