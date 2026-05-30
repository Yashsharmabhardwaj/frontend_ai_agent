import base64
import logging
import re
from dataclasses import dataclass, field
from typing import Optional

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


@dataclass
class ReferenceContext:
    """Structured output from reference analysis."""

    raw_text: str = ""
    image_b64: Optional[str] = None
    detected_palette: list[str] = field(default_factory=list)
    detected_fonts: list[str] = field(default_factory=list)
    layout_type: str = "grid"
    animation_lib: str = "unknown"
    complexity_hint: int = 2


class ReferenceIntake:
    """Handles all reference types: URL, Dribbble, image, and text."""

    ANIMATION_PATTERNS = {
        "gsap": [r"gsap", r"ScrollTrigger", r"greensock"],
        "framer": [r"framer-motion", r"motion\.div"],
        "threejs": [r"three\.js", r"THREE\.", r"three\.module"],
        "css": [r"@keyframes", r"animation:", r"transition:"],
    }

    LAYOUT_PATTERNS = {
        "scroll-jacked": [r"scroll-snap", r"fullpage", r"scroll-jacking"],
        "grid": [r"display:\s*grid", r"grid-template"],
        "editorial": [r"max-width:\s*(1[0-2]00|900)px", r"article"],
        "immersive": [r"100vh", r"100dvh", r"fullscreen"],
    }

    async def process(
        self,
        reference_type: str,
        reference_value: Optional[str] = None,
        reference_image_b64: Optional[str] = None,
    ) -> ReferenceContext:
        """Process any reference type and return structured context."""
        if reference_type == "url" and reference_value:
            return await self._process_url(reference_value)
        elif reference_type == "dribbble" and reference_value:
            return await self._process_dribbble(reference_value)
        elif reference_type == "image" and reference_image_b64:
            return self._process_image(reference_image_b64)
        elif reference_type == "text" and reference_value:
            return self._process_text(reference_value)
        else:
            return ReferenceContext(raw_text="No reference provided")

    async def _process_url(self, url: str) -> ReferenceContext:
        """Scrape URL for design signals: palette, fonts, layout, animation lib."""
        context = ReferenceContext(raw_text=f"Reference URL: {url}")

        try:
            async with httpx.AsyncClient(
                timeout=15.0, follow_redirects=True
            ) as client:
                response = await client.get(url)
                response.raise_for_status()
                html = response.text

            soup = BeautifulSoup(html, "html.parser")

            context.detected_palette = self._extract_colors(html)
            context.detected_fonts = self._extract_fonts(soup, html)
            context.layout_type = self._detect_layout(html)
            context.animation_lib = self._detect_animation_lib(soup, html)
            context.complexity_hint = self._estimate_complexity(context)

            meta_desc = soup.find("meta", attrs={"name": "description"})
            title = soup.find("title")
            context.raw_text = (
                f"Reference URL: {url}\n"
                f"Title: {title.text.strip() if title else 'N/A'}\n"
                f"Description: {meta_desc['content'] if meta_desc and meta_desc.get('content') else 'N/A'}\n"
                f"Layout: {context.layout_type}\n"
                f"Animation: {context.animation_lib}\n"
                f"Fonts: {', '.join(context.detected_fonts)}\n"
                f"Palette: {', '.join(context.detected_palette[:6])}"
            )

            # Try to take screenshot with playwright if available
            context.image_b64 = await self._screenshot_url(url)

        except Exception as e:
            logger.warning(f"Failed to scrape URL {url}: {e}")
            context.raw_text = f"Reference URL: {url} (could not scrape: {str(e)})"

        return context

    async def _process_dribbble(self, url: str) -> ReferenceContext:
        """Extract shot image from Dribbble via og:image meta tag."""
        context = ReferenceContext(raw_text=f"Dribbble reference: {url}")

        try:
            async with httpx.AsyncClient(
                timeout=15.0, follow_redirects=True
            ) as client:
                response = await client.get(url)
                response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            og_image = soup.find("meta", property="og:image")
            if og_image and og_image.get("content"):
                image_url = og_image["content"]
                async with httpx.AsyncClient(timeout=15.0) as client:
                    img_response = await client.get(image_url)
                    if img_response.status_code == 200:
                        context.image_b64 = base64.b64encode(
                            img_response.content
                        ).decode("utf-8")

            og_title = soup.find("meta", property="og:title")
            og_desc = soup.find("meta", property="og:description")
            context.raw_text = (
                f"Dribbble shot: {url}\n"
                f"Title: {og_title['content'] if og_title and og_title.get('content') else 'N/A'}\n"
                f"Description: {og_desc['content'] if og_desc and og_desc.get('content') else 'N/A'}"
            )
            context.complexity_hint = 2

        except Exception as e:
            logger.warning(f"Failed to process Dribbble URL {url}: {e}")
            context.raw_text = f"Dribbble reference: {url} (could not fetch)"

        return context

    def _process_image(self, image_b64: str) -> ReferenceContext:
        """Validate and pass through base64 image."""
        try:
            decoded = base64.b64decode(image_b64)
            # Check for common image magic bytes
            is_png = decoded[:8] == b"\x89PNG\r\n\x1a\n"
            is_jpeg = decoded[:2] == b"\xff\xd8"
            is_webp = decoded[8:12] == b"WEBP"

            if not (is_png or is_jpeg or is_webp):
                logger.warning("Image does not match PNG, JPEG, or WebP signatures")

            return ReferenceContext(
                raw_text="Visual reference image provided (see attached image)",
                image_b64=image_b64,
                complexity_hint=3,
            )
        except Exception as e:
            logger.warning(f"Invalid base64 image: {e}")
            return ReferenceContext(
                raw_text="Image reference provided but could not be decoded"
            )

    def _process_text(self, text: str) -> ReferenceContext:
        """Pass through text description."""
        return ReferenceContext(
            raw_text=text,
            complexity_hint=2,
        )

    def _extract_colors(self, html: str) -> list[str]:
        """Extract hex colors from CSS custom properties and inline styles."""
        hex_pattern = r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"
        colors = re.findall(hex_pattern, html)
        # Deduplicate while preserving order
        seen = set()
        unique = []
        for c in colors:
            lower = c.lower()
            if lower not in seen:
                seen.add(lower)
                unique.append(lower)
        return unique[:10]

    def _extract_fonts(self, soup: BeautifulSoup, html: str) -> list[str]:
        """Extract font families from link tags and CSS."""
        fonts = set()

        # Google Fonts links
        for link in soup.find_all("link", href=True):
            href = link["href"]
            if "fonts.googleapis.com" in href:
                family_match = re.findall(r"family=([^&:]+)", href)
                for f in family_match:
                    fonts.add(f.replace("+", " "))

        # font-family declarations
        font_family_pattern = r"font-family:\s*['\"]?([^;'\"]+)"
        for match in re.findall(font_family_pattern, html):
            clean = match.strip().split(",")[0].strip("'\" ")
            if clean and clean not in ("inherit", "initial", "unset"):
                fonts.add(clean)

        return list(fonts)[:5]

    def _detect_layout(self, html: str) -> str:
        """Detect dominant layout pattern."""
        for layout_type, patterns in self.LAYOUT_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, html, re.IGNORECASE):
                    return layout_type
        return "grid"

    def _detect_animation_lib(self, soup: BeautifulSoup, html: str) -> str:
        """Detect animation library from script tags and CSS."""
        # Check script src attributes
        for script in soup.find_all("script", src=True):
            src = script["src"].lower()
            if "gsap" in src or "greensock" in src:
                return "gsap"
            if "three" in src:
                return "threejs"
            if "framer" in src:
                return "framer"

        # Check inline content
        for lib, patterns in self.ANIMATION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, html, re.IGNORECASE):
                    return lib

        return "css"

    def _estimate_complexity(self, context: ReferenceContext) -> int:
        """Estimate complexity from detected signals."""
        score = 2
        if context.animation_lib == "threejs":
            score = 5
        elif context.animation_lib == "gsap":
            score = 3
        elif context.animation_lib == "framer":
            score = 3

        if context.layout_type == "scroll-jacked":
            score = max(score, 4)
        elif context.layout_type == "immersive":
            score = max(score, 3)

        return min(score, 5)

    async def _screenshot_url(self, url: str) -> Optional[str]:
        """Take a screenshot of the URL using playwright if available."""
        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page(viewport={"width": 1440, "height": 900})
                await page.goto(url, wait_until="networkidle", timeout=15000)
                screenshot_bytes = await page.screenshot(type="png")
                await browser.close()
                return base64.b64encode(screenshot_bytes).decode("utf-8")
        except ImportError:
            logger.info("Playwright not available for screenshots")
            return None
        except Exception as e:
            logger.warning(f"Screenshot failed for {url}: {e}")
            return None
