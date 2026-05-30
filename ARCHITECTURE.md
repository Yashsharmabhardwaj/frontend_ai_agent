# Frontend AI Agent — System Architecture

## Executive Summary

A production-grade AI-powered frontend code generation platform. Users describe what they want to build (via text, URL reference, or uploaded design screenshot), and the system generates complete, runnable frontend projects — from simple todo apps to cinematic Three.js experiences — with live preview and iterative refinement.

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE                                  │
│                     Next.js 14 (App Router)                               │
│                                                                          │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────┐                   │
│  │  Config   │    │  Chat + Code  │    │   Preview    │                   │
│  │  Sidebar  │    │    Panel      │    │   Panel      │                   │
│  │           │    │              │    │              │                   │
│  │ Framework │    │ SSE Stream   │    │ Sandboxed    │                   │
│  │ Complexity│    │ Syntax HL    │    │ iframe       │                   │
│  │ Features  │    │ Validation ✓ │    │ Viewport     │                   │
│  └──────────┘    └──────────────┘    └──────────────┘                   │
│                           │                                              │
└───────────────────────────┼──────────────────────────────────────────────┘
                            │ SSE (Server-Sent Events)
                            ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         PYTHON API (FastAPI)                              │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                      REQUEST PIPELINE                            │    │
│  │                                                                  │    │
│  │  POST /generate ──→ Reference Intake ──→ Complexity Analyser     │    │
│  │       │                                        │                 │    │
│  │       │              ┌─────────────────────────┘                 │    │
│  │       │              ▼                                           │    │
│  │       │         Prompt Builder (dynamic assembly)                │    │
│  │       │              │                                           │    │
│  │       │              ├── system_base.md (quality rules)          │    │
│  │       │              ├── tier template (tier0-5)                 │    │
│  │       │              ├── theme declaration (auto-generated)      │    │
│  │       │              ├── feature instructions                    │    │
│  │       │              └── constraints + visual DNA                │    │
│  │       │                        │                                 │    │
│  │       │                        ▼                                 │    │
│  │       │              Model Router (selects LLM)                  │    │
│  │       │              │                                           │    │
│  │       │              ├── DeepSeek V3.1 (tier 0-2, fast)         │    │
│  │       │              ├── Qwen3 Coder 480B (tier 3-5, code)      │    │
│  │       │              ├── DeepSeek R1 (shaders/physics)          │    │
│  │       │              └── Qwen3 VL 235B (image reference)        │    │
│  │       │                        │                                 │    │
│  │       │                        ▼                                 │    │
│  │       │              Stream tokens via OpenRouter API             │    │
│  │       │                        │                                 │    │
│  │       │                        ▼                                 │    │
│  │       │              Validator (bracket balance check)            │    │
│  │       │              │                                           │    │
│  │       │              ├── Valid → emit "validated" event          │    │
│  │       │              └── Broken → auto-continuation request      │    │
│  │       │                                                          │    │
│  │  POST /chat ───→ Load history ──→ Prompt Builder ──→ Stream      │    │
│  │       │              │                                           │    │
│  │       │              ├── Full refinement (complete code output)  │    │
│  │       │              └── Minor edit (diff-only mode)             │    │
│  │       │                                                          │    │
│  │  POST /preview ──→ Wrap code in HTML shell for iframe            │    │
│  │                                                                  │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                      STORAGE (Local Filesystem)                  │    │
│  │                                                                  │    │
│  │  data/sessions/{id}/meta.json      ← session metadata            │    │
│  │  data/sessions/{id}/messages.json  ← full chat history           │    │
│  │  data/snapshots/{id}/{ts}/         ← generated project files     │    │
│  │  data/cache/rate_limits/           ← per-IP request counters     │    │
│  │  data/cache/references/            ← scraped URL cache (24h TTL) │    │
│  │                                                                  │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      LLM PROVIDERS (AWS Bedrock Converse API)             │
│                                                                          │
│  ┌────────────────┐ ┌────────────────┐ ┌──────────────┐ ┌───────────┐  │
│  │ Kimi K2.5      │ │ GLM-5          │ │ DeepSeek V3.2│ │ Qwen3 VL  │  │
│  │ (Moonshot)     │ │ (ZhipuAI)      │ │              │ │ 235B A22B │  │
│  │                │ │                │ │              │ │           │  │
│  │ Tier 4-5       │ │ Tier 2-3       │ │ Tier 0-1     │ │ Vision +  │  │
│  │ Planning       │ │ Workers        │ │ Fast, cheap  │ │ Code      │  │
│  │ Best reasoning │ │ Fast structured│ │              │ │           │  │
│  └────────────────┘ └────────────────┘ └──────────────┘ └───────────┘  │
│                                                                          │
│  Fallback: Qwen3 Coder Next (code specialist)                            │
│  API: Bedrock ConverseStream (unified format, all providers)             │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
frontend-ai-agent/
├── api/                              # Python FastAPI backend
│   ├── main.py                       # App entrypoint, CORS, health check
│   ├── Dockerfile                    # Multi-stage build with Playwright
│   ├── requirements.txt              # Python dependencies
│   │
│   ├── models/                       # Pydantic request/response schemas
│   │   ├── request.py                # GenerateRequest, ChatRequest
│   │   └── response.py              # StreamEvent, SessionResponse
│   │
│   ├── routers/                      # API endpoints
│   │   ├── generate.py               # POST /generate (SSE streaming)
│   │   ├── chat.py                   # POST /chat (multi-turn refinement)
│   │   └── preview.py               # POST /preview (sandbox prep)
│   │
│   ├── services/                     # Core business logic
│   │   ├── bedrock.py                # Multi-model LLM client (OpenRouter)
│   │   ├── reference_intake.py       # URL scraper, image processor
│   │   ├── prompt_builder.py         # Dynamic prompt assembly engine
│   │   ├── complexity_analyser.py    # Tier 0-5 classification
│   │   ├── framework_router.py       # Per-framework output instructions
│   │   ├── validator.py              # Structural code validation
│   │   └── project_planner.py        # Multi-turn chunked generation
│   │
│   └── storage/                      # Persistence layer
│       ├── dynamo.py                 # Session + chat history (local JSON)
│       ├── s3.py                     # Code snapshots (local filesystem)
│       └── redis.py                  # Rate limiting + cache (local files)
│
├── ui/                               # Next.js 14 Chat UI
│   ├── app/
│   │   ├── page.tsx                  # Main 3-panel layout
│   │   ├── layout.tsx                # Root layout, fonts, metadata
│   │   ├── globals.css               # Design tokens, dark theme
│   │   └── api/proxy/route.ts        # API proxy (avoids CORS)
│   │
│   ├── components/
│   │   ├── Chat/
│   │   │   ├── ChatWindow.tsx        # Message list with auto-scroll
│   │   │   ├── InputBar.tsx          # Text + image upload + URL detection
│   │   │   └── Message.tsx           # User/agent message bubbles
│   │   ├── CodePanel/
│   │   │   ├── CodeViewer.tsx        # Streaming syntax highlight (shiki)
│   │   │   ├── CopyButton.tsx        # Clipboard copy
│   │   │   └── FrameworkBadge.tsx    # Framework indicator
│   │   ├── Preview/
│   │   │   ├── PreviewPanel.tsx      # Sandboxed iframe with srcdoc
│   │   │   └── PreviewToolbar.tsx    # Desktop/tablet/mobile viewport
│   │   └── Config/
│   │       ├── FrameworkSelector.tsx  # 8 framework options
│   │       ├── ComplexitySlider.tsx   # Auto/1-5 with labels
│   │       └── FeatureToggles.tsx    # Particles, shaders, GSAP, etc.
│   │
│   └── lib/
│       ├── stream.ts                 # SSE async generator reader
│       ├── session.ts                # localStorage session management
│       └── utils.ts                  # cn() utility (clsx + tailwind-merge)
│
├── prompts/                          # System prompt templates (editable)
│   ├── system_base.md                # Core identity + quality bar + tokens
│   ├── tier0_utility.md              # Simple apps (no animations)
│   ├── tier1_standard.md             # Standard UI (CSS transitions)
│   ├── tier2_immersive.md            # GSAP + ScrollTrigger
│   ├── tier3_cinematic.md            # Three.js + WebGL + shaders
│   └── breakdown_explainer.md        # Post-generation explanation format
│
├── data/                             # Runtime data (gitignored)
│   ├── sessions/                     # Chat history per session
│   ├── snapshots/                    # Generated project files
│   └── cache/                        # Rate limits + URL scrape cache
│
├── docker-compose.yml                # Single-service deployment
├── .env                              # Runtime configuration
└── README.md                         # Setup + usage guide
```

---

## Core Subsystems

### 1. Complexity Analyser

Classifies every request into a tier (0-5) which determines the entire generation strategy.

```
Input: intent string + features array + reference signals
Output: tier (0-5) + label + reasoning

Decision tree:
  Features selected (particles, shaders, etc.)?
    → Feature-based tier (particles=4, shaders=5, animations=2)
  No features + intent contains "todo/form/login/simple"?
    → Tier 0 (utility — no animation libraries)
  No features + reference has GSAP/Three.js detected?
    → Tier 3-5 (from reference signals)
  Default?
    → Tier 2 (interactive)
```

| Tier | Label | Template | What it produces |
|------|-------|----------|-----------------|
| 0 | Utility | tier0_utility.md | Clean HTML/CSS, no libraries, minimal files |
| 1 | Standard | tier1_standard.md | Component-based, CSS transitions, accessible |
| 2 | Interactive | tier2_immersive.md | GSAP, smooth scroll, hover effects |
| 3 | Immersive | tier2_immersive.md | ScrollTrigger, parallax, video BG |
| 4 | Cinematic | tier3_cinematic.md | Three.js scenes, particles, custom cursor |
| 5 | WebGL Heavy | tier3_cinematic.md | Custom shaders, post-processing, GPU particles |

### 2. Prompt Builder (Dynamic Assembly Engine)

Every LLM call goes through `prompt_builder.py`. Nothing is hardcoded.

```python
# Assembled per-request from:
final_prompt = join([
    system_base.md,              # Static template (editable file)
    tier_template,               # Selected by complexity analyser
    theme_declaration,           # GENERATED from intent keywords
    reference_context,           # From URL scrape / image analysis
    visual_dna,                  # User's palette/font/spacing choices
    tech_config + features,      # Framework + mandatory feature instructions
    constraints,                 # FPS, mobile-first, WCAG, etc.
    extra_instructions,          # Free-text from user
])
```

The **theme declaration** is the key innovation — it auto-generates a complete CSS custom property system based on the intent:
- "portfolio" → dark bg, indigo accent, Clash Display font
- "gaming" → near-black, neon green, Bebas Neue
- "saas" → slate dark, blue primary, Inter
- "agency" → pure black, white + red accent, Syne

This ensures every component in the output uses the same design tokens.

### 3. Multi-Model Router

Routes each request to the optimal LLM based on task requirements via the **Bedrock Converse API** (unified, provider-agnostic):

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Model Selection (Bedrock Converse API)                 │
│                                                                          │
│  Has image reference?                                                    │
│    YES → Qwen3 VL 235B (only vision-capable model)                      │
│                                                                          │
│  Tier 4-5 (cinematic, WebGL, 3D, shaders)?                              │
│    YES → Kimi K2.5 (top reasoning + structured multi-file output)       │
│                                                                          │
│  Tier 2-3 (immersive, GSAP, ScrollTrigger, interactive)?                │
│    YES → GLM-5 (fast, excellent structured output)                       │
│                                                                          │
│  Tier 0-1 (utility, standard React/Vue/Next.js)?                        │
│    YES → DeepSeek V3.2 (fastest, cheapest, reliable)                    │
│                                                                          │
│  Architecture planning (chunked generation)?                             │
│    → Kimi K2.5 (best at reasoning through file dependencies)            │
│                                                                          │
│  Parallel chunk workers?                                                 │
│    → GLM-5 (fast throughput for concurrent generation)                   │
│                                                                          │
│  Fallback chain: kimi_k2 → qwen3_coder → glm5 → deepseek_v3           │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

All models accessed via AWS Bedrock Converse API (single unified format, no provider-specific code). No Claude. No OpenRouter.

### 4. Project Planner (Chunked Generation)

For large apps (e-commerce, SaaS platforms), a single LLM call can't produce 25+ files within token limits. The planner splits generation into multiple passes:

```
Pass 1: Architecture Plan (file list only, no code)
    → "List every file needed for a Flipkart clone"
    → Output: 28 files with descriptions

Pass 2: Foundation (config + types + utils)
    → Generates: package.json, tsconfig, types, utils, tokens.css

Pass 3: Core Components
    → Generates: Navbar, ProductCard, FilterSidebar, CartDrawer

Pass 4: Pages
    → Generates: Home, ProductList, ProductDetail, Cart, Checkout

Pass 5: State + Hooks
    → Generates: useCart, useAuth, useFilters, context providers
```

Each chunk receives the full system prompt + list of already-generated files (so imports are correct).

### 5. Output Validator

After generation completes, validates structural integrity:

```python
validate_output(code, framework)
    → For JS/TSX: count { vs }, ( vs ), < vs </
    → For HTML: parse with html.parser, check tag balance
    → If broken: emit "warning" event + auto-continuation request
    → If valid: emit "validated" event (green checkmark in UI)
```

### 6. Chat Refinement Loop

Two modes for iterating on generated code:

**Full refinement** (complex changes):
- Sends full chat history + current code to LLM
- Gets complete updated code back

**Diff mode** (minor edits like "make the button blue"):
- Detected by pattern matching on the message
- Sends code + asks for unified diff only
- Saves ~90% tokens on small changes

---

## Data Flow

### Generation Request

```
1. User types "build a portfolio website" + selects [Particles, Dark Mode]
2. UI sends POST /generate with intent, framework, features, complexity=0 (auto)
3. API processes:
   a. Reference intake → no URL/image → text passthrough
   b. Complexity analyser → "portfolio" = tier 2, but Particles feature → tier 4
   c. Prompt builder assembles:
      - system_base.md (quality rules)
      - tier3_cinematic.md (Three.js rules)
      - Theme: dark, #0a0a0f bg, #6366f1 accent, Clash Display
      - Features: "YOU MUST include particle system..."
   d. Model router → tier 4 + particles → Qwen3 Coder 480B
   e. Stream tokens via OpenRouter
   f. Validator checks bracket balance → valid ✓
   g. Save to data/snapshots/{session_id}/{timestamp}/
4. UI receives SSE events:
   - status: "Generating with qwen3_coder..."
   - token: (streaming code)
   - validated: "Code passes validation ✓"
   - done: {session_id, snapshot_url}
5. CodeViewer shows syntax-highlighted output
6. PreviewPanel renders in sandboxed iframe
```

### Chat Refinement

```
1. User types "make the particles smaller and change accent to green"
2. UI sends POST /chat with session_id + message
3. API:
   a. Loads session meta (framework=react, complexity=4, intent="portfolio")
   b. Loads full message history
   c. is_minor_edit("make the particles smaller...") → False (too complex)
   d. build_chat_system_prompt() with theme context + last code
   e. Streams full updated code
4. UI replaces code in CodeViewer, refreshes preview
```

---

## Technology Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| UI Framework | Next.js 14 (App Router) | SSR, streaming, edge-ready |
| UI Styling | Tailwind CSS + shadcn patterns | Rapid, consistent, dark-mode |
| Syntax Highlighting | Shiki | Streaming-safe, accurate |
| Preview | Sandboxed iframe (srcdoc) | Secure, instant |
| API Framework | FastAPI (Python) | Async, streaming SSE, Pydantic |
| LLM Access | AWS Bedrock Converse API | Multi-model, unified format, no provider-specific code |
| LLM Fallback | Automatic model chain | kimi_k2 → qwen3_coder → glm5 → deepseek_v3 |
| URL Scraping | httpx + BeautifulSoup + Playwright | Headless screenshots, DOM analysis |
| Storage | Local filesystem (JSON + files) | Zero infrastructure, Docker-portable |
| Containerization | Docker Compose | Single command deployment |

---

## API Specification

### POST /generate
Stream frontend code generation.

**Request:**
```json
{
  "intent": "build a portfolio website for a software developer",
  "framework": "react",
  "features": ["particles", "dark-mode"],
  "complexity": 0,
  "reference_type": "text",
  "reference_value": null,
  "visual_dna": {"palette": [], "spacing": "airy", "animation_character": "drift"},
  "constraints": {"target_fps": 60, "mobile_first": true}
}
```

**Response:** `text/event-stream`
```
data: {"type": "status", "text": "Determining complexity..."}
data: {"type": "status", "text": "Using model: qwen3_coder..."}
data: {"type": "token", "text": "// FILE: package.json\n{"}
data: {"type": "token", "text": "..."}
data: {"type": "validated", "text": "Code passes validation ✓"}
data: {"type": "done", "session_id": "abc-123", "snapshot_url": "/data/snapshots/..."}
```

### POST /chat
Multi-turn refinement on existing session.

### GET /session/{id}
Returns full chat history + last generated code.

### POST /preview
Wraps code in HTML shell for iframe rendering.

---

## Deployment

```bash
# Development
docker-compose up --build    # API on :8000
cd ui && npm run dev         # UI on :3000

# Production
# API: ECS Fargate or any Docker host
# UI: Vercel (edge SSR) or Amplify
# Storage: swap local files for DynamoDB + S3 (code already supports both)
```

---

## Cost Model

| Request Type | Model Used | Approx Cost |
|---|---|---|
| Simple todo/form (tier 0) | DeepSeek V3.2 | ~$0.01 |
| React dashboard (tier 1) | DeepSeek V3.2 | ~$0.02 |
| GSAP landing page (tier 2-3) | GLM-5 | ~$0.02 |
| Three.js portfolio (tier 4) | Kimi K2.5 | ~$0.04 |
| WebGL + shaders (tier 5) | Kimi K2.5 | ~$0.06 |
| Image reference analysis | Qwen3 VL | ~$0.04 |
| Large app (chunked, 4 passes) | Mixed (Kimi + GLM workers) | ~$0.12 |

All via AWS Bedrock on-demand pricing. No external API keys needed.

---

## Key Design Decisions

1. **Dynamic prompt assembly over static templates** — Every request gets a unique prompt built from 8 composable sections. Theme colors, font choices, and feature instructions are generated from the intent, not hardcoded.

2. **Multi-model routing over single-model** — Different tasks need different strengths. A todo app doesn't need a 480B parameter model. A shader scene doesn't need a fast-but-shallow model.

3. **Tier-based complexity classification** — Instead of letting the LLM decide how complex to make something, we classify first and constrain the output. "todo app" = tier 0 = no GSAP, no particles, period.

4. **Chunked generation for large projects** — Plan first, generate in passes. Each chunk gets the full quality rules + knowledge of what's already been generated.

5. **Structural validation + auto-continuation** — If the output is truncated (unclosed brackets), automatically request a continuation instead of serving broken code.

6. **Design token enforcement** — Every output must define CSS custom properties. Every component must reference them. This ensures visual uniformity across 20+ files.
