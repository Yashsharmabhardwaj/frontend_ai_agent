"""
Agent memory system — learns from mistakes across generations.

Records:
1. Validation failures (truncated output, broken brackets)
2. User feedback signals (when the user says "fix the X", "the Y is broken")
3. Pattern repetition (model using same color/font across requests)
4. Common errors (missing imports, wrong package names)

Before each generation, retrieves relevant lessons and injects them
into the system prompt so the model avoids repeating mistakes.
"""

import os
import json
import time
import hashlib
import logging
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import Optional

logger = logging.getLogger(__name__)

MEMORY_DIR = Path(os.environ.get("LOCAL_STORAGE_DIR", "/app/data")) / "memory"
LESSONS_FILE = MEMORY_DIR / "lessons.json"
PATTERNS_FILE = MEMORY_DIR / "patterns.json"
FEEDBACK_FILE = MEMORY_DIR / "feedback.json"


@dataclass
class Lesson:
    """A lesson learned from a past generation."""

    id: str
    category: str  # validation | user_feedback | pattern | error
    intent_keywords: list[str]  # what kinds of requests this applies to
    framework: str
    tier: int
    rule: str  # the lesson itself
    examples: list[str] = field(default_factory=list)  # specific examples
    created_at: int = 0
    triggered_count: int = 0  # how often this lesson has been used
    last_triggered: int = 0


@dataclass
class FailureRecord:
    """A specific failure to learn from."""

    session_id: str
    timestamp: int
    intent: str
    framework: str
    tier: int
    failure_type: str  # truncation | broken_brackets | missing_import | user_complaint
    details: str
    fix_applied: Optional[str] = None


class AgentMemory:
    """Persistent learning system across generations."""

    def __init__(self):
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        self._lessons: list[Lesson] = self._load_lessons()
        logger.info(f"Agent memory initialized with {len(self._lessons)} lessons")

    def _load_lessons(self) -> list[Lesson]:
        """Load lessons from disk."""
        if not LESSONS_FILE.exists():
            return self._seed_lessons()
        try:
            data = json.loads(LESSONS_FILE.read_text())
            return [Lesson(**item) for item in data]
        except (json.JSONDecodeError, OSError) as e:
            logger.warning(f"Failed to load lessons: {e}")
            return self._seed_lessons()

    def _seed_lessons(self) -> list[Lesson]:
        """Seed initial lessons that the agent already knows are common pitfalls."""
        seed = [
            Lesson(
                id="seed-1",
                category="error",
                intent_keywords=["react", "vite"],
                framework="react",
                tier=2,
                rule="Use Vite, NOT create-react-app/react-scripts. CRA is deprecated and slow.",
                examples=["package.json must have 'dev: vite' not 'start: react-scripts start'"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-2",
                category="pattern",
                intent_keywords=["portfolio", "developer"],
                framework="*",
                tier=2,
                rule="Reject indigo/purple as accent for portfolios — overused AI default. Pick warm coral, electric teal, acid lime, or deep rose.",
                examples=["#6366f1 indigo BANNED for portfolios"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-3",
                category="error",
                intent_keywords=["webgl", "canvas", "three.js"],
                framework="*",
                tier=4,
                rule="WebGL canvas opacity must be ≤ 0.5. Content sections need backdrop-filter: blur(12px) or text becomes unreadable.",
                examples=["Canvas at full opacity with text on top = unreadable"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-4",
                category="validation",
                intent_keywords=["large", "ecommerce", "clone"],
                framework="*",
                tier=3,
                rule="Large projects (>20K tokens) should use chunked generation, not single-shot. Single-shot truncates at the SVG icon paths.",
                examples=["Flipkart clone single-shot → TrashIcon SVG path cut off mid-stroke"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-5",
                category="pattern",
                intent_keywords=["todo", "form", "simple"],
                framework="*",
                tier=0,
                rule="Tier 0 utility apps must NOT include GSAP, Three.js, particles, or custom cursor. 3D/WebGL intents always use tier 4+.",
                examples=["'Build a todo app' should be 5 files max, not 15"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-8",
                category="error",
                intent_keywords=["3d", "webgl", "three.js", "gltf", "glb", "react three"],
                framework="*",
                tier=4,
                rule="Never emit placeholder .glb/.jpg/.mp3 text files. Use CDN model URLs (Khronos samples) or procedural @react-three/drei geometry.",
                examples=["watch.glb containing '<This is a binary GLB' breaks useGLTF"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-6",
                category="error",
                intent_keywords=["multi-file", "react", "vue"],
                framework="*",
                tier=2,
                rule="Multi-file output: ALL files in ONE code fence with '// FILE: path' markers. Do NOT wrap each file in its own ``` fence.",
                examples=["```jsx\\n// FILE: ...\\n```\\n```jsx\\n// FILE: ...\\n``` is WRONG"],
                created_at=int(time.time() * 1000),
            ),
            Lesson(
                id="seed-7",
                category="pattern",
                intent_keywords=["serif", "premium", "luxury"],
                framework="*",
                tier=2,
                rule="Reject Fraunces and Instrument_Serif as default serif (AI-tell). Use PP Editorial New, GT Sectra, Cormorant Garamond, or Reckless Neue instead.",
                examples=["Every premium brief defaulting to Fraunces = AI slop"],
                created_at=int(time.time() * 1000),
            ),
        ]
        # Save the seed
        try:
            LESSONS_FILE.write_text(json.dumps([asdict(l) for l in seed], indent=2))
        except OSError as e:
            logger.warning(f"Failed to seed lessons: {e}")
        return seed

    def save(self):
        """Persist lessons to disk."""
        try:
            LESSONS_FILE.write_text(
                json.dumps([asdict(l) for l in self._lessons], indent=2)
            )
        except OSError as e:
            logger.error(f"Failed to save lessons: {e}")

    def add_lesson(
        self,
        category: str,
        intent_keywords: list[str],
        framework: str,
        tier: int,
        rule: str,
        examples: list[str] | None = None,
    ) -> Lesson:
        """Record a new lesson."""
        # Check if a similar lesson already exists
        rule_hash = hashlib.md5(rule.lower().encode()).hexdigest()[:8]
        lesson_id = f"learned-{rule_hash}"

        existing = next((l for l in self._lessons if l.id == lesson_id), None)
        if existing:
            # Reinforce existing lesson
            existing.triggered_count += 1
            existing.last_triggered = int(time.time() * 1000)
            if examples:
                for ex in examples:
                    if ex not in existing.examples:
                        existing.examples.append(ex)
            self.save()
            return existing

        lesson = Lesson(
            id=lesson_id,
            category=category,
            intent_keywords=intent_keywords,
            framework=framework,
            tier=tier,
            rule=rule,
            examples=examples or [],
            created_at=int(time.time() * 1000),
        )
        self._lessons.append(lesson)
        self.save()
        logger.info(f"Recorded new lesson: {rule[:80]}")
        return lesson

    def record_failure(
        self,
        session_id: str,
        intent: str,
        framework: str,
        tier: int,
        failure_type: str,
        details: str,
        fix_applied: Optional[str] = None,
    ):
        """Record a specific failure for analysis."""
        record = FailureRecord(
            session_id=session_id,
            timestamp=int(time.time() * 1000),
            intent=intent,
            framework=framework,
            tier=tier,
            failure_type=failure_type,
            details=details,
            fix_applied=fix_applied,
        )

        # Append to failures log
        try:
            failures_file = MEMORY_DIR / "failures.jsonl"
            with failures_file.open("a") as f:
                f.write(json.dumps(asdict(record)) + "\n")
        except OSError as e:
            logger.error(f"Failed to record failure: {e}")

        # Auto-derive a lesson from common failures
        self._derive_lesson_from_failure(record)

    def _derive_lesson_from_failure(self, failure: FailureRecord):
        """Convert a failure record into a generalized lesson."""
        intent_words = [
            w for w in failure.intent.lower().split()
            if len(w) > 3 and w not in {"build", "create", "make", "with", "that", "have", "this"}
        ][:5]

        if failure.failure_type == "truncation":
            self.add_lesson(
                category="validation",
                intent_keywords=intent_words,
                framework=failure.framework,
                tier=failure.tier,
                rule=f"Output for '{failure.intent[:60]}' tends to truncate. Use chunked generation OR keep output under 25K tokens.",
                examples=[failure.details[:200]],
            )

        elif failure.failure_type == "broken_brackets":
            self.add_lesson(
                category="error",
                intent_keywords=intent_words,
                framework=failure.framework,
                tier=failure.tier,
                rule="Always validate bracket/brace balance before completing output. Common cause: unclosed JSX or template literal.",
                examples=[failure.details[:200]],
            )

        elif failure.failure_type == "user_complaint":
            self.add_lesson(
                category="user_feedback",
                intent_keywords=intent_words,
                framework=failure.framework,
                tier=failure.tier,
                rule=f"User reported issue with '{failure.intent[:60]}': {failure.details[:150]}",
                examples=[failure.fix_applied or "see fix in chat history"],
            )

    def retrieve_relevant_lessons(
        self,
        intent: str,
        framework: str,
        tier: int,
        max_lessons: int = 8,
    ) -> list[Lesson]:
        """Retrieve lessons relevant to the current request.

        Scoring:
        - +3 if any intent keyword matches
        - +2 if framework matches (or lesson framework is "*")
        - +2 if tier matches (within ±1)
        - +1 for each previous trigger (reinforcement bias)
        """
        intent_lower = intent.lower()
        scored = []

        for lesson in self._lessons:
            score = 0

            # Keyword match
            keyword_hits = sum(
                1 for kw in lesson.intent_keywords
                if kw.lower() in intent_lower
            )
            if keyword_hits > 0:
                score += 3 * keyword_hits

            # Framework match
            if lesson.framework == "*" or lesson.framework == framework:
                score += 2

            # Tier match
            if abs(lesson.tier - tier) <= 1:
                score += 2

            # Reinforcement bias (lessons triggered often are more important)
            score += min(lesson.triggered_count, 5)

            if score >= 3:  # threshold to be relevant
                scored.append((score, lesson))

        # Sort by score, take top N
        scored.sort(key=lambda x: x[0], reverse=True)
        relevant = [l for _, l in scored[:max_lessons]]

        # Mark as triggered
        for lesson in relevant:
            lesson.triggered_count += 1
            lesson.last_triggered = int(time.time() * 1000)

        if relevant:
            self.save()

        return relevant

    def format_lessons_for_prompt(self, lessons: list[Lesson]) -> str:
        """Format lessons as a prompt section."""
        if not lessons:
            return ""

        lines = ["## Lessons from Previous Generations (DO NOT REPEAT THESE MISTAKES)\n"]
        for i, lesson in enumerate(lessons, 1):
            lines.append(f"{i}. **{lesson.category.upper()}**: {lesson.rule}")
            if lesson.examples:
                for ex in lesson.examples[:2]:  # limit to 2 examples
                    lines.append(f"   - Example: {ex}")
        lines.append("\nThese lessons came from real failures in past generations. Apply them to the current request.")
        return "\n".join(lines)

    def get_stats(self) -> dict:
        """Get memory stats for monitoring."""
        return {
            "total_lessons": len(self._lessons),
            "by_category": {
                cat: sum(1 for l in self._lessons if l.category == cat)
                for cat in ["validation", "user_feedback", "pattern", "error"]
            },
            "most_triggered": sorted(
                [{"rule": l.rule[:80], "count": l.triggered_count} for l in self._lessons],
                key=lambda x: x["count"],
                reverse=True,
            )[:5],
        }
