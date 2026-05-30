from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class ReferenceType(str, Enum):
    TEXT = "text"
    URL = "url"
    DRIBBBLE = "dribbble"
    IMAGE = "image"


class Framework(str, Enum):
    REACT = "react"
    VUE = "vue"
    ANGULAR = "angular"
    NEXTJS = "nextjs"
    THREEJS = "threejs"
    WEBGL = "webgl"
    GSAP = "gsap"
    VANILLA = "vanilla"


class Spacing(str, Enum):
    TIGHT = "tight"
    AIRY = "airy"
    EDITORIAL = "editorial"


class AnimationCharacter(str, Enum):
    SNAP = "snap"
    DRIFT = "drift"
    GLITCH = "glitch"
    ORGANIC = "organic"


class VisualDNA(BaseModel):
    palette: list[str] = Field(default_factory=list, description="Hex color codes")
    font_heading: Optional[str] = None
    spacing: Spacing = Spacing.AIRY
    animation_character: AnimationCharacter = AnimationCharacter.DRIFT


class Constraints(BaseModel):
    target_fps: int = 60
    mobile_first: bool = True
    single_file: bool = False
    no_external_images: bool = False
    wcag_aa: bool = False


class GenerateRequest(BaseModel):
    session_id: Optional[str] = None
    intent: str = Field(..., description="What to build, mood, industry")
    reference_type: ReferenceType = ReferenceType.TEXT
    reference_value: Optional[str] = None
    reference_image_b64: Optional[str] = None
    framework: Framework = Framework.REACT
    features: list[str] = Field(default_factory=list)
    complexity: int = Field(default=0, ge=0, le=5)
    visual_dna: VisualDNA = Field(default_factory=VisualDNA)
    constraints: Constraints = Field(default_factory=Constraints)
    extra_instructions: Optional[str] = None


class ChatRequest(BaseModel):
    session_id: str
    message: str
    attach_image_b64: Optional[str] = None
