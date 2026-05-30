import re
from dataclasses import dataclass

from .reference_intake import ReferenceContext
from .intent_signals import (
    analyze_3d_intent,
    intent_is_simple_utility,
    matched_simple_keywords,
)

TIER_MAP = {
    0: "utility",
    1: "standard",
    2: "interactive",
    3: "immersive",
    4: "cinematic",
    5: "webgl_heavy",
}

ANIMATION_LIB_TIER = {
    "css": 1,
    "framer": 2,
    "gsap": 3,
    "threejs": 4,
    "unknown": 2,
}

LAYOUT_TIER_BOOST = {
    "scroll-jacked": 4,
    "immersive": 3,
    "editorial": 2,
    "grid": 1,
}


@dataclass
class ComplexityResult:
    """Result of complexity analysis."""

    tier: int
    label: str
    reasoning: str
    is_3d: bool = False


class ComplexityAnalyser:
    """Classify project complexity into tiers 0-5 based on reference and user input."""

    def analyse(
        self,
        reference: ReferenceContext,
        user_complexity: int,
        intent: str = "",
        features: list[str] | None = None,
    ) -> ComplexityResult:
        """Determine final complexity tier.

        Priority order:
        1. 3D/WebGL intent → minimum tier 4 (or 5 with shaders)
        2. Advanced features → minimum tier from feature map
        3. User slider 1-5 → max(user, detected) when 3D is detected
        4. Simple utility keywords → tier 0 (never when 3D)
        5. Reference signals (animation lib, layout)
        """
        features = features or []
        three_d = analyze_3d_intent(intent)
        detected_tier = self._detect_tier(reference, intent, features)

        # User explicitly overrides (slider dragged to 1-5)
        if user_complexity and 1 <= user_complexity <= 5:
            final_tier = user_complexity
            if three_d.detected:
                final_tier = max(final_tier, three_d.minimum_tier)
            return ComplexityResult(
                tier=final_tier,
                label=TIER_MAP.get(final_tier, "standard"),
                reasoning=(
                    f"User set complexity to {user_complexity}; "
                    f"auto-detected {detected_tier} ({TIER_MAP.get(detected_tier, 'unknown')}). "
                    f"{'3D intent raised tier to ' + str(final_tier) + '.' if three_d.detected and final_tier > user_complexity else ''}"
                ).strip(),
                is_3d=three_d.detected,
            )

        final_tier = detected_tier
        reasoning = self._build_reasoning(reference, intent, features, final_tier, three_d)

        return ComplexityResult(
            tier=final_tier,
            label=TIER_MAP.get(final_tier, "standard"),
            reasoning=reasoning,
            is_3d=three_d.detected,
        )

    def _detect_tier(self, reference: ReferenceContext, intent: str, features: list[str]) -> int:
        """Detect tier from 3D intent, features, simple keywords, then reference."""
        three_d = analyze_3d_intent(intent)

        # Step 1: 3D / WebGL always wins over simple-keyword false positives
        if three_d.detected:
            tier = three_d.minimum_tier
            feature_tier = self._tier_from_features(features)
            if feature_tier > tier:
                tier = feature_tier
            if reference.animation_lib == "threejs":
                tier = max(tier, 4)
            if reference.layout_type == "scroll-jacked":
                tier = max(tier, 5)
            return min(max(tier, 4), 5)

        # Step 2: Feature-selected minimums
        feature_tier = self._tier_from_features(features)
        if feature_tier > 0:
            return feature_tier

        # Step 3: Genuine simple utility apps
        if intent_is_simple_utility(intent):
            return 0

        # Step 4: Reference-based detection
        anim_tier = ANIMATION_LIB_TIER.get(reference.animation_lib, 2)
        layout_tier = LAYOUT_TIER_BOOST.get(reference.layout_type, 1)
        detected = max(anim_tier, layout_tier)

        if reference.complexity_hint > detected:
            detected = reference.complexity_hint

        return min(max(detected, 1), 5)

    def _tier_from_features(self, features: list[str]) -> int:
        """Determine minimum tier based on selected features."""
        if not features:
            return 0

        FEATURE_TIER_MAP = {
            "particles": 4,
            "shaders": 5,
            "post-processing": 5,
            "physics": 4,
            "mouse-interaction": 3,
            "scroll-trigger": 3,
            "animations": 2,
            "responsive": 0,
            "dark-mode": 0,
        }

        max_tier = 0
        for feature in features:
            tier = FEATURE_TIER_MAP.get(feature, 0)
            max_tier = max(max_tier, tier)

        return max_tier

    def _build_reasoning(
        self,
        reference: ReferenceContext,
        intent: str,
        features: list[str],
        final_tier: int,
        three_d,
    ) -> str:
        """Build human-readable reasoning string."""
        if three_d.detected:
            return (
                f"Auto-detected tier {final_tier} ({TIER_MAP.get(final_tier, 'unknown')}) "
                f"for 3D/WebGL project. Signals: {', '.join(three_d.matched[:8])}"
                f"{'…' if len(three_d.matched) > 8 else ''}."
            )

        feature_tier = self._tier_from_features(features)
        if feature_tier > 0:
            return (
                f"Auto-detected tier {final_tier} ({TIER_MAP.get(final_tier, 'unknown')}) "
                f"because advanced features were selected: {', '.join(features)}."
            )

        matched = matched_simple_keywords(intent)
        if matched:
            return (
                f"Auto-detected tier 0 (utility) because intent is a simple utility app: "
                f"{', '.join(matched)}."
            )

        return (
            f"Auto-detected tier {final_tier} based on: "
            f"animation_lib={reference.animation_lib}, "
            f"layout_type={reference.layout_type}, "
            f"complexity_hint={reference.complexity_hint}."
        )
