# Frontend AI Agent

AI-powered frontend code generation with live preview. Powered by AWS Bedrock (Claude 3.5 Sonnet).

The agent accepts text descriptions, URLs, Dribbble links, and uploaded images as references, then generates complete, runnable frontend code across React, Vue, Angular, Next.js, Three.js, and raw WebGL — with live preview and iterative chat-based refinement.

## Architecture

- **Python FastAPI backend** — streaming code generation via AWS Bedrock
- **Next.js 14 Chat UI** — conversational interface with live code preview
- **AWS infrastructure** — DynamoDB (sessions), S3 (snapshots), Redis (rate limiting)

## Setup

### Prerequisites

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose
- AWS account with Bedrock access (Claude 3.5 Sonnet enabled in us-east-1)

### Environment Variables

```bash
cp .env.example .env
# Fill in your AWS credentials and configuration
```

### Run with Docker

```bash
docker-compose up --build
```

This starts:
- API on `http://localhost:8000`
- Redis on `localhost:6379`

### Run the UI

```bash
cd ui
npm install
npm run dev
```

UI available at `http://localhost:3000`

### Run API locally (without Docker)

```bash
cd api
pip install -r requirements.txt
python -m playwright install chromium
uvicorn api.main:app --reload --port 8000
```

## The 5-Part Input Formula

For best results, provide all 5 parts:

### 1. INTENT
- **What**: One sentence — what you're building
- **Industry**: e.g. agency, e-commerce, SaaS, portfolio, gaming
- **Mood**: e.g. dark & cinematic, minimal & editorial, bold & energetic
- **Scroll**: free scroll | snap sections | scroll-jacked

### 2. REFERENCE
- **Primary layout reference**: URL or "see attached image"
- **Visual/vibe reference**: URL or "see attached image"
- **What to take from each**: layout only | vibe only | full recreation

### 3. VISUAL DNA
- **Palette**: hex codes OR "extract from reference"
- **Heading font**: e.g. "Clash Display" or "extract from reference"
- **Spacing**: tight | airy | editorial
- **Animation character**: snap | drift | glitch | organic | none

### 4. TECH CONFIG
- **Framework**: react | vue | nextjs | angular | vanilla
- **3D / animation lib**: threejs | gsap | framer-motion | css | none
- **Output format**: single HTML file | component folder | full Next.js page
- **State management**: zustand | pinia | none

### 5. CONSTRAINTS
- **Target devices**: desktop only | mobile-first | both
- **Performance budget**: 60fps desktop | 30fps mobile acceptable
- **No external image assets**: yes | no
- **Accessibility**: WCAG AA required | not required
- **Extra**: any other specific requirements

## API Usage

### Generate Code (Streaming)

```bash
curl -N -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "intent": "Hero section for a gaming company with particle effects",
    "reference_type": "text",
    "framework": "vanilla",
    "features": ["particles", "mouse-interaction"],
    "complexity": 4,
    "constraints": {"single_file": true}
  }'
```

### Chat Refinement

```bash
curl -N -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "message": "Make the particles blue and increase density by 50%"
  }'
```

### Get Session History

```bash
curl http://localhost:8000/session/your-session-id
```

## Example Prompts

### Example A — ZeroGravity-style Cinematic (Tier 5)

```
## 1. INTENT
What: Full-screen hero section for a gaming/esports company
Industry: Gaming / esports
Mood: Dark, cinematic, aggressive energy
Scroll: Scroll-jacked sections

## 2. REFERENCE
Primary layout reference: https://zerogravity.gg
What to take: Full recreation of the scroll-jacked layout and particle energy

## 3. VISUAL DNA
Palette: #0a0a0a background, #ffffff text, #00ff88 accent
Heading font: Bebas Neue
Spacing: tight
Animation character: snap with slight drift on camera

## 4. TECH CONFIG
Framework: vanilla (single HTML file)
3D lib: Three.js r128
Output format: single HTML file, all inline

## 5. CONSTRAINTS
Target devices: desktop first, mobile fallback
Performance: 60fps desktop target
No external images: yes, procedural only
Extra: Three.js particle field reacting to mouse, scroll-jacked camera, custom cursor
```

### Example B — Montfort-style Immersive Corporate (Tier 3)

```
## 1. INTENT
What: Landing page for a global commodity trading company
Industry: Finance / commodity trading
Mood: Refined, serious, globally authoritative, dark navy
Scroll: Smooth scroll with scroll-triggered section reveals

## 2. REFERENCE
Primary layout reference: https://mont-fort.com
What to take: Full layout structure, typography weight, colour palette

## 3. VISUAL DNA
Palette: #2d628c primary, #0a1628 dark bg, #f0ede8 light text, #e8c97a gold accent
Heading font: Cormorant Garamond
Spacing: editorial
Animation character: slow drift, staggered fade-up reveals

## 4. TECH CONFIG
Framework: react
3D lib: gsap + ScrollTrigger
Output format: single React component file

## 5. CONSTRAINTS
Target devices: mobile-first, responsive
Performance: smooth 60fps scrolling
Accessibility: WCAG AA required
Extra: Horizontal text marquee, video background on hero, split-text animation
```

### Example C — Standard E-commerce Dashboard (Tier 1)

```
## 1. INTENT
What: Product listing page with filters and grid
Industry: E-commerce
Mood: Clean, fast, trust-building
Scroll: free scroll

## 2. REFERENCE
Primary layout reference: https://www.flipkart.com (product search results)
What to take: Grid layout, filter sidebar, product card structure

## 3. VISUAL DNA
Palette: #2874f0 primary, #ffffff bg, #212121 text
Heading font: system-ui
Spacing: tight, dense grid
Animation character: subtle hover lift on cards only

## 4. TECH CONFIG
Framework: nextjs
3D lib: none
Output format: Next.js 14 App Router page
State management: zustand

## 5. CONSTRAINTS
Target devices: mobile-first
Performance: LCP < 2.5s
Accessibility: WCAG AA required
Extra: Filter sidebar with URL state, infinite scroll, skeleton loading
```

## Complexity Tiers

| Tier | Label | Description |
|------|-------|-------------|
| 1 | Standard | Data-heavy, component grids, SSR |
| 2 | Interactive | Smooth transitions, hover FX |
| 3 | Immersive | GSAP scroll, parallax, video BG |
| 4 | Cinematic | Three.js scene, scroll-jacked nav |
| 5 | WebGL Heavy | Full WebGL, custom shaders, GPU particles |

## Adding a New Framework Template

1. Add a scaffold entry in `api/services/framework_router.py`
2. Add the framework to the `Framework` enum in `api/models/request.py`
3. Add preview wrapping logic in `api/routers/preview.py`
4. Add UI support in `ui/components/Config/FrameworkSelector.tsx`
