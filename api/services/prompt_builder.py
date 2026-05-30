import os
import logging
from pathlib import Path
from typing import Optional

from ..models.request import GenerateRequest, VisualDNA, Constraints
from .reference_intake import ReferenceContext
from .complexity_analyser import ComplexityResult
from .memory import AgentMemory

logger = logging.getLogger(__name__)

# Singleton memory instance
_agent_memory = AgentMemory()

PROMPTS_DIR = Path(__file__).parent.parent.parent / "prompts"
FEATURES_DIR = PROMPTS_DIR / "features"

TIER_TEMPLATE_MAP = {
    0: "tier0_utility.md",
    1: "tier1_standard.md",
    2: "tier2_immersive.md",
    3: "tier2_immersive.md",
    4: "tier3_cinematic.md",
    5: "tier3_cinematic.md",
}

# Map feature IDs to sub-prompt files
FEATURE_PROMPT_MAP = {
    "particles": "feature_particles.md",
    "mouse-interaction": None,  # covered in system_base.md
    "animations": "feature_motion.md",  # Motion (Framer Motion) for React
    "shaders": "feature_shaders.md",
    "post-processing": None,  # covered in tier3_cinematic.md
    "physics": None,  # covered in tier3_cinematic.md
    "scroll-trigger": None,  # covered in tier2_immersive.md
    "responsive": None,  # always required
    "dark-mode": None,  # handled by theme declaration
    "custom-cursor": "feature_cursor.md",
}


class PromptBuilder:
    """Assembles the final system prompt from templates and request context."""

    def __init__(self):
        self._templates: dict[str, str] = {}
        self._load_templates()

    def _load_templates(self):
        """Load all prompt templates from the prompts/ directory."""
        if not PROMPTS_DIR.exists():
            logger.warning(f"Prompts directory not found: {PROMPTS_DIR}")
            return

        for md_file in PROMPTS_DIR.glob("*.md"):
            self._templates[md_file.stem] = md_file.read_text(encoding="utf-8")
            logger.info(f"Loaded prompt template: {md_file.name}")

        # Load feature sub-prompts
        if FEATURES_DIR.exists():
            for md_file in FEATURES_DIR.glob("*.md"):
                self._templates[f"features/{md_file.stem}"] = md_file.read_text(encoding="utf-8")
                logger.info(f"Loaded feature prompt: {md_file.name}")

    def build_system_prompt(
        self,
        request: GenerateRequest,
        reference: ReferenceContext,
        complexity: ComplexityResult,
    ) -> str:
        """Assemble the complete system prompt.

        Structure:
        1. Base identity + quality bar + design token rules
        2. Tier-specific instructions
        3. Theme declaration (generated from intent + visual DNA)
        4. Reference context
        5. Visual DNA
        6. Tech config
        7. Constraints
        8. Extra instructions
        9. Creative authority block (what user specified vs what model decides)
        """
        sections = []

        # 1. Base identity
        base = self._templates.get("system_base", "")
        if base:
            sections.append(base)

        # 1.5 Lessons from past generations (RAG-style memory)
        lessons = _agent_memory.retrieve_relevant_lessons(
            intent=request.intent,
            framework=request.framework.value,
            tier=complexity.tier,
            max_lessons=8,
        )
        if lessons:
            lessons_block = _agent_memory.format_lessons_for_prompt(lessons)
            if lessons_block:
                sections.append(lessons_block)
                logger.info(f"Injected {len(lessons)} lessons into prompt")

        # 2. Tier-specific template
        tier_file = TIER_TEMPLATE_MAP.get(complexity.tier, "tier1_standard.md")
        tier_key = tier_file.replace(".md", "")
        tier_prompt = self._templates.get(tier_key, "")
        if tier_prompt:
            sections.append(f"\n## Tier Instructions (Level {complexity.tier}: {complexity.label})\n\n{tier_prompt}")

        # 2.5 Feature sub-prompts (injected BEFORE theme so agent knows what to build)
        if request.features:
            for feature in request.features:
                feature_file = FEATURE_PROMPT_MAP.get(feature)
                if feature_file:
                    feature_key = f"features/{feature_file.replace('.md', '')}"
                    feature_prompt = self._templates.get(feature_key, "")
                    if feature_prompt:
                        sections.append(feature_prompt)

        # 2.6 Animation library reference (tells model what's available, based on motion dial)
        sections.append(self._build_animation_reference(request, complexity))

        # 3. Theme declaration — generated from intent + visual DNA
        sections.append(self._build_theme_section(request, complexity))

        # 4. Reference context
        sections.append(self._build_reference_section(reference))

        # 5. Visual DNA
        sections.append(self._build_visual_dna_section(request.visual_dna))

        # 6. Tech config
        sections.append(self._build_tech_config_section(request))

        # 7. Constraints
        sections.append(self._build_constraints_section(request.constraints))

        # 8. Extra instructions
        if request.extra_instructions:
            sections.append(
                f"\n## Additional Instructions\n\n{request.extra_instructions}"
            )

        # 9. Creative authority block — tells model what user specified vs what model decides
        sections.append(self._build_creative_authority_section(request, reference))

        return "\n\n---\n\n".join(sections)

    def build_chat_system_prompt(
        self,
        framework: str,
        complexity_tier: int,
        last_code: Optional[str] = None,
        intent: str = "",
    ) -> str:
        """Build system prompt for chat/refinement turns.

        Uses the full system_base + tier template, not a static string.
        """
        base = self._templates.get("system_base", "")
        tier_file = TIER_TEMPLATE_MAP.get(complexity_tier, "tier1_standard.md")
        tier_key = tier_file.replace(".md", "")
        tier_prompt = self._templates.get(tier_key, "")

        # Build theme section from intent if available
        theme_section = ""
        if intent:
            from ..models.request import GenerateRequest, VisualDNA, Constraints, Framework, ReferenceType
            from .complexity_analyser import ComplexityResult
            # Create a minimal request just for theme generation
            try:
                mock_request = GenerateRequest(
                    intent=intent,
                    framework=Framework(framework) if framework in [f.value for f in Framework] else Framework.REACT,
                )
                mock_complexity = ComplexityResult(
                    tier=complexity_tier,
                    label=TIER_TEMPLATE_MAP.get(complexity_tier, "standard").replace(".md", ""),
                    reasoning="chat refinement",
                )
                theme_section = self._build_theme_section(mock_request, mock_complexity)
            except Exception:
                pass

        sections = [base]
        if tier_prompt:
            sections.append(f"\n## Tier Instructions (Level {complexity_tier})\n\n{tier_prompt}")
        if theme_section:
            sections.append(theme_section)

        sections.append(f"""
## Refinement Context

You are in a refinement conversation. The user has already generated code and wants to iterate on it.
Framework: {framework}
Complexity tier: {complexity_tier}

## Rules for Refinement

- Output the COMPLETE updated code using the same multi-file format as the original
- Maintain all existing design tokens and theme — do NOT change colors or fonts unless asked
- Maintain all existing functionality unless explicitly asked to remove it
- Keep the same framework, file structure, and naming conventions
- Apply the requested changes precisely and completely
- Every file that changes must be output in full — no partial files
""")

        if last_code:
            # Truncate very long code to avoid context overflow
            code_preview = last_code[:8000] + "\n... (truncated)" if len(last_code) > 8000 else last_code
            sections.append(f"\n## Current Code State\n\n```\n{code_preview}\n```\n")

        return "\n\n---\n\n".join(sections)

    def build_diff_system_prompt(
        self,
        framework: str,
        complexity_tier: int,
        last_code: str,
    ) -> str:
        """Build system prompt for minor edits (diff mode).

        Uses system_base for quality rules, then diff-specific instructions.
        """
        base = self._templates.get("system_base", "")

        # Truncate code if too long
        code_preview = last_code[:6000] + "\n... (truncated)" if len(last_code) > 6000 else last_code

        return f"""{base}

---

## Diff Mode — Minor Edit

You are making a small, targeted edit to existing code.

Framework: {framework}
Complexity tier: {complexity_tier}

## Rules

- Output ONLY the changed lines in unified diff format
- Format: `--- a/filename` / `+++ b/filename` / `@@ -line,count +line,count @@`
- Include 3 lines of context around each change
- Do NOT output unchanged files
- Do NOT repeat the entire codebase
- Do NOT add explanations — only the diff

## Current Code

```
{code_preview}
```

Apply the user's requested change and output ONLY the unified diff.
"""

    def build_plan_prompt(
        self,
        intent: str,
        framework: str,
        user_content: str,
        complexity_tier: int = 2,
    ) -> str:
        """Build the architecture planning prompt for large projects.

        Asks the model to produce a file list only — no code.
        Includes framework and tier context so the plan is accurate.
        """
        tier_file = TIER_TEMPLATE_MAP.get(complexity_tier, "tier1_standard.md")
        tier_label = tier_file.replace(".md", "").replace("_", " ")

        return f"""You are an expert software architect planning a large frontend project.

## Project Brief
{user_content}

## Technical Context
- Framework: {framework}
- Complexity tier: {complexity_tier} ({tier_label})
- Build tool: Vite

## Your Task

Output ONLY a structured file list — no code, no explanations, no markdown prose.

For each file, use EXACTLY this format:
- FILE: src/components/Header.tsx | component | Top navigation with logo, search, and user menu
- FILE: src/pages/Home.tsx | page | Landing page with hero, features, and CTA sections
- FILE: src/hooks/useAuth.ts | hook | Authentication state and JWT token management
- FILE: src/utils/api.ts | util | Axios client with interceptors for auth and error handling
- FILE: src/types/index.ts | type | TypeScript interfaces for all data models
- FILE: src/styles/tokens.css | style | CSS custom properties — colors, spacing, typography
- FILE: package.json | config | Dependencies and Vite scripts
- FILE: vite.config.ts | config | Vite configuration with React plugin
- FILE: index.html | config | HTML entry point

## Rules for the file list

1. Be comprehensive — every component, page, hook, util, type, and style file
2. Group related files (e.g., a page + its sub-components)
3. Include a `src/styles/tokens.css` for the design token system
4. Include `package.json`, `vite.config.ts`, `tsconfig.json`, `index.html`
5. For e-commerce: include cart, product, auth, checkout, order components
6. For portfolios: include hero, about, projects, skills, contact sections
7. Do NOT generate any code — only the file list
"""

    def build_chunk_prompt(
        self,
        chunk: list[dict],
        chunk_index: int,
        total_chunks: int,
        project_context: str,
        already_generated: list[str],
        framework: str = "react",
        complexity_tier: int = 2,
    ) -> str:
        """Build the prompt for generating a specific chunk of files.

        Includes the full system_base quality rules and design token context.
        """
        base = self._templates.get("system_base", "")
        tier_file = TIER_TEMPLATE_MAP.get(complexity_tier, "tier1_standard.md")
        tier_key = tier_file.replace(".md", "")
        tier_prompt = self._templates.get(tier_key, "")

        file_list = "\n".join(
            f"- {f['path']} ({f['type']}): {f['description']}"
            for f in chunk
        )
        already_done = "\n".join(f"- {p}" for p in already_generated) if already_generated else "None yet"

        return f"""{base}

---

{tier_prompt}

---

## Chunked Generation — Pass {chunk_index + 1} of {total_chunks}

### Project Context
{project_context}

### Already Generated (DO NOT regenerate these files)
{already_done}

### Files to Generate in This Pass
{file_list}

## Instructions

1. Generate ONLY the files listed above — nothing else
2. Use the EXACT design tokens defined in the project context (tokens.css)
3. Import from already-generated files using correct relative paths
4. Every component must use CSS variables from tokens.css — no hardcoded colors
5. Use the multi-file format:

```
// FILE: path/to/file.ext
<complete file contents>

// FILE: path/to/another.ext
<complete file contents>
```

All files in ONE code fence. No separate fences per file.
"""

    def _build_animation_reference(self, request: GenerateRequest, complexity: ComplexityResult) -> str:
        """Inject a concise animation reference based on motion intensity.

        Instead of injecting the full 935-line library, we tell the model
        which categories are available and which to use for this project.
        """
        intent_lower = request.intent.lower()
        _, motion, _ = self._infer_dials(intent_lower, complexity.tier)

        if motion <= 2:
            return """
## Animation Reference (MOTION 1-2: Minimal)
Available techniques: CSS transitions only (150-200ms). Button :active scale. Focus rings. Skeleton loaders.
Refer to animation_library.md Categories: 1 (CSS-only reveals), 8 (loaders), 11 (micro-interactions).
Pick MAX 3 animation techniques total. Less is more at this level.
"""
        elif motion <= 5:
            return """
## Animation Reference (MOTION 3-5: Standard)
Available techniques: CSS transitions, Intersection Observer reveals, stagger, hover effects, text animations.
Refer to animation_library.md Categories: 1 (reveals), 2 (text), 3 (hover), 5 (buttons), 8 (loaders), 11 (micro).
Pick 5-8 animation techniques. Every animation needs a purpose — no decoration for decoration's sake.
"""
        elif motion <= 7:
            return """
## Animation Reference (MOTION 6-7: Immersive)
Available techniques: GSAP + ScrollTrigger, parallax, pinned sections, marquee, split text, magnetic buttons, smooth scroll.
Refer to animation_library.md Categories: 1-6 (all except WebGL), 7 (page transitions), 8, 11.
Pick 8-12 animation techniques. Stagger everything. Parallax on backgrounds. Pin at least one section.
"""
        else:
            return """
## Animation Reference (MOTION 8-10: Cinematic)
Available techniques: Three.js, custom shaders, particles, scroll-jacked camera, post-processing, GSAP, gestures, page transitions.
Refer to animation_library.md ALL Categories (1-11). Full creative freedom.
Pick 10-15 animation techniques. This should feel like an Awwwards site. Every section has unique motion.
WebGL background + GSAP scroll reveals + custom cursor + split text + parallax layers minimum.
"""

    def _build_creative_authority_section(self, request: GenerateRequest, reference: ReferenceContext) -> str:
        """Tell the model exactly what the user specified vs what the model must decide itself.

        This is the most important section — it gives the model creative authority
        when the user is sparse, and locks down user choices when they're explicit.
        """
        intent = request.intent.strip()
        visual_dna = request.visual_dna

        # Detect what the user specified
        user_specified_palette = bool(visual_dna.palette and len(visual_dna.palette) > 0)
        user_specified_font = bool(visual_dna.font_heading)
        user_specified_features = bool(request.features)
        user_specified_extra = bool(request.extra_instructions)
        user_specified_reference = reference and (reference.image_b64 or (reference.detected_palette and len(reference.detected_palette) > 0))

        # Build the locked-in (user choice) section
        locked = []
        if user_specified_palette:
            locked.append(f"- **Palette**: User provided {visual_dna.palette}. USE THESE EXACT COLORS.")
        if user_specified_font:
            locked.append(f"- **Heading font**: User specified '{visual_dna.font_heading}'. USE THIS FONT.")
        if request.framework:
            locked.append(f"- **Framework**: User chose {request.framework.value}. Build with this.")
        if user_specified_features:
            locked.append(f"- **Features**: User selected {request.features}. Implement ALL of these per their specs.")
        if visual_dna.spacing:
            locked.append(f"- **Spacing**: User chose '{visual_dna.spacing.value}'. Use this rhythm.")
        if visual_dna.animation_character:
            locked.append(f"- **Animation character**: User chose '{visual_dna.animation_character.value}'. Match this energy.")
        if user_specified_reference:
            locked.append(f"- **Reference**: User provided a reference. Match its vibe and palette signals.")
        if user_specified_extra:
            locked.append(f"- **Extra instructions**: User said: \"{request.extra_instructions[:200]}\". Follow precisely.")
        if request.constraints:
            c = request.constraints
            if c.wcag_aa:
                locked.append("- **Accessibility**: WCAG AA compliance required.")
            if c.no_external_images:
                locked.append("- **No external images**: Use procedural/CSS only.")
            if c.single_file:
                locked.append("- **Single file**: Output one HTML file with everything inline.")

        # Build the "your decision" section
        creative_freedom = []
        if not user_specified_palette:
            creative_freedom.append("- **Palette**: YOU choose. Pick OKLCH values that fit the brief. Reject category defaults.")
        if not user_specified_font:
            creative_freedom.append("- **Heading font**: YOU choose. Pick a display font with character. Avoid Poppins/Roboto/Lato/Inter-as-heading/Fraunces/Instrument_Serif.")
            creative_freedom.append("- **Body font**: YOU choose. Inter, DM Sans, Plus Jakarta Sans, Outfit, or Geist.")
        if not user_specified_features:
            creative_freedom.append("- **Features**: YOU choose what's appropriate for this tier. Don't over-engineer.")

        # Always free
        creative_freedom.extend([
            "- **Aesthetic identity**: YOU name the aesthetic (e.g. 'editorial brutalism', 'warm minimalism').",
            "- **Library stack**: YOU choose the animation library, icons, etc. Commit to ONE primary tool — don't mix GSAP and Motion.",
            "- **Layout system**: YOU decide grid type, spacing rhythm, container width.",
            "- **Component patterns**: YOU define button style, card pattern, form treatment.",
            "- **Animation philosophy**: YOU decide what moves, what stays still, easing curves, stagger timing.",
            "- **Distinctive choices**: YOU pick at least 3 things that break AI-default patterns.",
        ])

        return f"""
## CREATIVE AUTHORITY MAP

This tells you EXACTLY what is locked-in by the user vs what you must decide.

### LOCKED-IN (user specified — DO NOT change these):

{chr(10).join(locked) if locked else "- (Nothing locked. User gave a sparse brief — full creative authority is yours.)"}

### YOUR DECISIONS (commit to these in your CREATIVE BRIEF):

{chr(10).join(creative_freedom)}

### How to use this:

1. Read the user's intent: "{intent[:300]}{'...' if len(intent) > 300 else ''}"
2. Output a complete CREATIVE BRIEF (per the format in system_base.md) BEFORE any code
3. Every decision in the brief must be intentional and justified
4. Code must follow the brief — every color, font, library, and pattern referenced
5. If you discover mid-generation that something doesn't fit, update the brief, don't silently deviate
"""

    def _build_theme_section(self, request: GenerateRequest, complexity: ComplexityResult) -> str:
        """Generate theme direction that lets the LLM choose its own unique palette.

        Gives creative direction + constraints. The LLM picks actual colors.
        Includes the Three Dials configuration based on intent analysis.
        """
        intent_lower = request.intent.lower()
        visual_dna = request.visual_dna

        # If user provided explicit palette, lock those in
        if visual_dna.palette and len(visual_dna.palette) >= 2:
            return f"""
## Theme (User-Specified Palette)

Use EXACTLY these colors:
- Primary accent: {visual_dna.palette[0]}
- Secondary: {visual_dna.palette[1]}
{"- Background: " + visual_dna.palette[2] if len(visual_dna.palette) > 2 else ""}

Define them as CSS custom properties. All components reference these variables.
Font: {visual_dna.font_heading or "choose a display font that complements this palette"}.
"""

        # Infer the Three Dials from intent
        variance, motion, density = self._infer_dials(intent_lower, complexity.tier)

        # Infer color strategy level
        color_strategy = self._infer_color_strategy(intent_lower, complexity.tier)

        # Get creative direction (NOT specific hex values)
        palette_direction = self._get_palette_direction(intent_lower, complexity.tier)
        font_direction = self._get_font_direction(intent_lower, visual_dna, complexity.tier)

        return f"""
## Design Configuration

### Three Dials (drive ALL layout, motion, and density decisions):
```
DESIGN_VARIANCE:  {variance}/10
MOTION_INTENSITY: {motion}/10
VISUAL_DENSITY:   {density}/10
```

### Color Strategy: Level {color_strategy[0]} — {color_strategy[1]}

{palette_direction}

### Font Direction

{font_direction}

### Required CSS Custom Properties (YOU choose the values — make them unique):

```css
:root {{
  --color-bg:         /* your chosen background */
  --color-bg-2:       /* secondary surface */
  --color-text:       /* primary text */
  --color-text-muted: /* secondary text */
  --color-accent:     /* ONE strong accent */
  --color-accent-2:   /* optional secondary */
  --color-border:     /* subtle, semi-transparent */
}}
```

Remember: pass the AI Slop Test. If your first color instinct matches the category default, REJECT it.
"""

    def _infer_dials(self, intent_lower: str, tier: int) -> tuple[int, int, int]:
        """Infer the Three Dials from intent and tier."""
        # Defaults
        variance, motion, density = 7, 6, 4

        if any(k in intent_lower for k in ["minimalist", "clean", "calm", "simple", "basic"]):
            variance, motion, density = 5, 3, 3
        elif any(k in intent_lower for k in ["agency", "studio", "experimental", "wild", "awwwards"]):
            variance, motion, density = 9, 9, 3
        elif any(k in intent_lower for k in ["gaming", "esports", "neon"]):
            variance, motion, density = 8, 9, 4
        elif any(k in intent_lower for k in ["dashboard", "admin", "crud", "table"]):
            variance, motion, density = 3, 2, 7
        elif any(k in intent_lower for k in ["todo", "form", "login", "calculator", "counter"]):
            variance, motion, density = 3, 2, 5
        elif any(k in intent_lower for k in ["portfolio", "personal"]):
            variance, motion, density = 7, 6, 3
        elif any(k in intent_lower for k in ["saas", "startup", "platform"]):
            variance, motion, density = 6, 5, 4
        elif any(k in intent_lower for k in ["luxury", "premium", "apple"]):
            variance, motion, density = 7, 6, 3

        # Tier overrides motion
        if tier >= 4:
            motion = max(motion, 8)
        elif tier <= 1:
            motion = min(motion, 3)

        return variance, motion, density

    def _infer_color_strategy(self, intent_lower: str, tier: int) -> tuple[int, str]:
        """Infer color strategy level."""
        if tier == 0 or any(k in intent_lower for k in ["dashboard", "admin", "utility", "todo", "form"]):
            return (1, "Restrained — tinted neutrals + one accent ≤10%")
        elif any(k in intent_lower for k in ["agency", "campaign", "event", "launch"]):
            return (3, "Full Palette — 3-4 named color roles, each deliberate")
        elif any(k in intent_lower for k in ["brand", "identity", "landing"]):
            return (2, "Committed — one saturated color carries 30-60% of surface")
        elif tier >= 4:
            return (2, "Committed — accent drives the visual identity")
        else:
            return (2, "Committed — one strong accent, used with intent")

    def _get_palette_direction(self, intent_lower: str, tier: int) -> str:
        """Creative direction for palette — NOT specific hex values."""
        if any(k in intent_lower for k in ["portfolio", "personal", "developer", "designer"]):
            return """**Direction:** Dark canvas with a DISTINCTIVE accent. Reject purple/indigo (AI default).
Consider: warm coral, electric teal, acid lime, deep rose, burnt orange, mint green.
The accent should feel like a signature — something a real designer would choose for their own brand.
Background: tinted dark (not pure grey — lean warm, cool, or slightly chromatic)."""

        elif any(k in intent_lower for k in ["saas", "startup", "product", "platform"]):
            return """**Direction:** Professional but not boring. Reject generic blue-500.
Consider: deep violet, warm indigo, electric cyan, forest green, rich amber.
Can be dark or light mode — choose based on the product's personality.
The palette should feel premium and intentional, not template-default."""

        elif any(k in intent_lower for k in ["agency", "studio", "creative"]):
            return """**Direction:** HIGH CONTRAST. Near-black background. ONE loud accent.
Consider: electric red, acid yellow, hot magenta, neon orange, pure white as accent.
Typography does the heavy lifting. The accent is a punctuation mark, not a flood.
This should feel like a real agency's site — bold, opinionated, memorable."""

        elif any(k in intent_lower for k in ["gaming", "esports"]):
            return """**Direction:** Dark + electric. Reject the default neon-green-on-black.
Consider: hot pink + cyan, electric blue + orange, magenta + lime, violet + gold.
The palette should feel like RGB lighting — vibrant, energetic, slightly aggressive.
Background: very dark with a subtle color tint (not pure black)."""

        elif any(k in intent_lower for k in ["shop", "store", "ecommerce"]):
            return """**Direction:** Warm and inviting OR cool and premium — pick a lane.
Reject: generic orange CTA. Consider the product category.
Tech products → cool palette. Food/lifestyle → warm palette. Fashion → monochrome + pop.
The accent must work as a button color that converts."""

        elif any(k in intent_lower for k in ["todo", "form", "login", "dashboard", "admin"]):
            return """**Direction:** Restrained. Neutral base + one subtle accent for interactive states.
The UI should feel professional and calm. No visual noise.
Accent used ONLY on: active states, focus rings, primary buttons. Max 10% of surface."""

        else:
            return """**Direction:** Choose a palette that feels UNIQUE to this specific project.
Reject the 5 most common web accents (blue-500, indigo-500, purple-500, green-500, red-500).
Ask yourself: if someone saw just the color palette, would they think "that's distinctive"?
If not, choose again."""

    def _get_font_direction(self, intent_lower: str, visual_dna, tier: int) -> str:
        """Font direction."""
        if visual_dna.font_heading:
            return f"Use **{visual_dna.font_heading}** for headings (user specified). Pair with a clean body font."

        if tier == 0:
            return "Use a clean, readable font. Inter, Plus Jakarta Sans, DM Sans, or Outfit. No display fonts for utility apps."

        return """Choose a DISPLAY font for headings — something with character.
BANNED: Poppins, Roboto, Lato, Open Sans, Inter-as-heading, Fraunces, Instrument_Serif.
Good options: Clash Display, Syne, Space Grotesk, DM Serif Display, Cabinet Grotesk, Satoshi, PP Editorial New, GT Sectra, Cormorant Garamond.
Pick ONE that matches the project's personality. Load via @import.
Pair with Inter, DM Sans, Plus Jakarta Sans, Outfit, or Geist for body."""

    def _lighten_hex(self, hex_color: str, amount: int) -> str:
        """Lighten a hex color by a fixed amount (0-255)."""
        hex_color = hex_color.lstrip("#")
        r = min(255, int(hex_color[0:2], 16) + amount)
        g = min(255, int(hex_color[2:4], 16) + amount)
        b = min(255, int(hex_color[4:6], 16) + amount)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _build_reference_section(self, reference: ReferenceContext) -> str:
        """Format reference context for the prompt."""
        section = "\n## Reference Context\n\n"
        section += f"{reference.raw_text}\n"

        if reference.detected_palette:
            section += f"\nDetected palette: {', '.join(reference.detected_palette)}"
        if reference.detected_fonts:
            section += f"\nDetected fonts: {', '.join(reference.detected_fonts)}"
        if reference.layout_type:
            section += f"\nLayout type: {reference.layout_type}"
        if reference.animation_lib:
            section += f"\nAnimation library: {reference.animation_lib}"

        return section

    def _build_visual_dna_section(self, visual_dna: VisualDNA) -> str:
        """Format visual DNA for the prompt."""
        section = "\n## Visual DNA\n\n"
        if visual_dna.palette:
            section += f"Color palette: {', '.join(visual_dna.palette)}\n"
        if visual_dna.font_heading:
            section += f"Heading font: {visual_dna.font_heading}\n"
        section += f"Spacing: {visual_dna.spacing.value}\n"
        section += f"Animation character: {visual_dna.animation_character.value}\n"
        return section

    def _build_tech_config_section(self, request: GenerateRequest) -> str:
        """Format tech configuration for the prompt."""
        section = "\n## Tech Configuration\n\n"
        section += f"Framework: {request.framework.value}\n"
        section += f"Complexity level: {request.complexity}\n"

        # Component specification — tell the model exactly what to build
        section += self._get_component_spec(request.intent, request.framework.value)

        if request.features:
            section += f"\n### MANDATORY Features — YOU MUST IMPLEMENT ALL OF THESE:\n\n"
            feature_instructions = {
                "particles": "- **Particles**: Include a particle system (canvas-based or Three.js). Particles must react to mouse movement or scroll position.",
                "mouse-interaction": "- **Mouse Interaction**: Elements must respond to mouse position — parallax, magnetic buttons, cursor-following effects, or pointer-tracking.",
                "animations": "- **Animations**: Use GSAP or Framer Motion for entrance animations, staggered reveals, and smooth transitions between states.",
                "shaders": "- **Shaders**: Include at least one custom GLSL shader (vertex + fragment). Use for background effects, distortion, or post-processing.",
                "post-processing": "- **Post-Processing**: Add bloom, chromatic aberration, or noise grain as a post-processing pass over the scene.",
                "physics": "- **Physics**: Implement physics-based interactions — spring animations, gravity, collision detection, or ragdoll effects.",
                "scroll-trigger": "- **Scroll Trigger**: Use GSAP ScrollTrigger for scroll-driven animations. Pin sections, animate on scroll progress, parallax layers.",
                "responsive": "- **Responsive**: Full mobile-first responsive design with breakpoints at 320px, 768px, 1024px, 1440px.",
                "dark-mode": "- **Dark Mode**: Implement a dark/light mode toggle with CSS custom properties. Persist preference in localStorage.",
            }
            for feature in request.features:
                instruction = feature_instructions.get(feature, f"- **{feature}**: Implement this feature fully.")
                section += f"{instruction}\n"

            section += "\nDo NOT skip any of the above features. Each one must be visibly present and functional in the output.\n"

        return section

    def _get_component_spec(self, intent: str, framework: str) -> str:
        """Generate a specific component list based on the intent.

        This tells the model EXACTLY what sections/components to build,
        so it doesn't guess or skip things.
        """
        intent_lower = intent.lower()

        # Portfolio
        if any(k in intent_lower for k in ["portfolio", "personal site", "developer site"]):
            return """
### Required Sections (build ALL of these — do not skip any):

1. **Navigation** — sticky/fixed, logo + nav links + CTA button
2. **Hero** — full viewport, name, title, tagline, scroll indicator
3. **About** — short bio, photo placeholder (use a gradient/shape), key stats
4. **Projects/Work** — grid or list of 3-4 project cards with title, description, tech stack, links
5. **Skills/Tech** — visual representation of skills (not just a list — use bars, tags, or a creative layout)
6. **Experience** — timeline or card-based work history (2-3 entries)
7. **Contact** — form (name, email, message) + social links
8. **Footer** — copyright, back-to-top, social icons

Each section must be a separate component. Total: 8 sections minimum.
"""

        # Landing page
        elif any(k in intent_lower for k in ["landing", "homepage", "marketing"]):
            return """
### Required Sections (build ALL of these):

1. **Navigation** — logo + links + CTA
2. **Hero** — headline, subheadline, CTA buttons (primary + secondary), visual element
3. **Social proof** — logos bar or testimonial snippet
4. **Features** — 3-4 feature cards with icons, titles, descriptions
5. **How it works** — 3-step process with numbered steps
6. **Testimonials** — 2-3 testimonial cards with quote, name, role, avatar
7. **Pricing** (optional) — 2-3 tier cards
8. **CTA section** — final call-to-action with headline + button
9. **Footer** — links, social, copyright

Each section must be a separate component.
"""

        # E-commerce
        elif any(k in intent_lower for k in ["shop", "store", "ecommerce", "e-commerce", "product"]):
            return """
### Required Sections/Components (build ALL of these):

1. **Navbar** — logo, search bar, cart icon with count, user menu
2. **Hero/Banner** — promotional banner with CTA
3. **Category grid** — 4-6 category cards with images
4. **Product grid** — 6-8 product cards (image, title, price, rating, add-to-cart)
5. **Filter sidebar** — price range, categories, ratings filter
6. **Product card component** — reusable, with hover effect
7. **Cart drawer/modal** — slide-out cart with items, quantities, total
8. **Footer** — links, newsletter signup, payment icons

Include mock product data (at least 6 items with varied prices and names).
"""

        # Dashboard
        elif any(k in intent_lower for k in ["dashboard", "admin", "analytics"]):
            return """
### Required Sections/Components (build ALL of these):

1. **Sidebar navigation** — collapsible, with icons + labels + active state
2. **Top bar** — search, notifications bell, user avatar dropdown
3. **Stats cards row** — 4 metric cards (number, label, trend arrow, sparkline)
4. **Main chart** — area or bar chart (use CSS/SVG, no chart library needed)
5. **Recent activity table** — 5-6 rows with status badges
6. **Quick actions panel** — 3-4 action buttons
7. **Responsive**: sidebar collapses to icons on tablet, bottom nav on mobile
"""

        # Blog/Magazine
        elif any(k in intent_lower for k in ["blog", "magazine", "editorial"]):
            return """
### Required Sections/Components:

1. **Header** — logo, nav, search, dark mode toggle
2. **Featured post** — large hero card with image, title, excerpt, author
3. **Post grid** — 4-6 article cards (image, category tag, title, date, read time)
4. **Sidebar** — categories, popular posts, newsletter signup
5. **Footer** — about, links, social
"""

        # SaaS
        elif any(k in intent_lower for k in ["saas", "startup", "platform", "app"]):
            return """
### Required Sections (build ALL of these):

1. **Navigation** — logo, product links, login/signup buttons
2. **Hero** — headline, subheadline, email capture or CTA, product screenshot/mockup
3. **Logos bar** — "Trusted by" with 5-6 company logos (use text placeholders)
4. **Features grid** — 4-6 features with icons, titles, descriptions
5. **Product showcase** — screenshot/mockup with feature callouts
6. **Testimonials** — 3 cards with quotes
7. **Pricing** — 3 tiers (free, pro, enterprise) with feature comparison
8. **FAQ** — 4-5 accordion items
9. **CTA** — final conversion section
10. **Footer** — product links, company links, social, legal
"""

        # Default — generic but specific
        else:
            return """
### Required Output:

Build a COMPLETE, multi-section website. Do not output just a hero section.
Include at minimum:
1. Navigation
2. Hero/header section
3. At least 2 content sections relevant to the intent
4. A call-to-action or contact section
5. Footer

Each section must be visually distinct and contain real content (not lorem ipsum).
"""

    def _build_constraints_section(self, constraints: Constraints) -> str:
        """Format constraints for the prompt."""
        section = "\n## Constraints\n\n"
        section += f"Target FPS: {constraints.target_fps}\n"
        section += f"Mobile first: {constraints.mobile_first}\n"
        section += f"Single file output: {constraints.single_file}\n"
        section += f"No external images: {constraints.no_external_images}\n"
        section += f"WCAG AA compliance: {constraints.wcag_aa}\n"
        return section
