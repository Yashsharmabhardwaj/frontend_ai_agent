"""Tests for 3D intent detection and tier routing (no heavy api deps)."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


def _load_module(name: str, rel_path: str):
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


intent_signals = _load_module("intent_signals", "api/services/intent_signals.py")

WATCH_INTENT = json.loads(
    (ROOT / "data/5e2141e1-59d3-42af-959a-1a0adf9f3adb/meta.json").read_text()
)["intent"]


def test_luxury_watch_is_3d_not_simple():
    assert intent_signals.intent_is_3d(WATCH_INTENT)
    assert not intent_signals.intent_is_simple_utility(WATCH_INTENT)


def test_newsletter_signup_with_threejs_not_simple():
    brief = "Luxury site with Three.js hero and newsletter signup section"
    assert intent_signals.intent_is_3d(brief)
    assert not intent_signals.intent_is_simple_utility(brief)


def test_todo_still_simple():
    assert intent_signals.intent_is_simple_utility("Build a todo app with local storage")
    assert not intent_signals.intent_is_3d("Build a todo app with local storage")


def test_watch_should_use_chunked_strategy():
    three_d = intent_signals.analyze_3d_intent(WATCH_INTENT)
    assert three_d.requires_chunked
    assert len(WATCH_INTENT) > 600


def test_shader_bumps_tier_to_5():
    three_d = intent_signals.analyze_3d_intent(
        "Portfolio with Three.js and custom shader materials"
    )
    assert three_d.minimum_tier == 5
