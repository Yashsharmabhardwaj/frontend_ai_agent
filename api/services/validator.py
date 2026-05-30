"""Code output validator — checks for structural completeness."""

import re
import logging
from dataclasses import dataclass, field
from html.parser import HTMLParser

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """Result of code validation."""

    is_valid: bool = True
    is_broken: bool = False
    error: str = ""
    warnings: list[str] = field(default_factory=list)


class _TagCounter(HTMLParser):
    """Count open/close HTML tags."""

    def __init__(self):
        super().__init__()
        self.open_tags: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag, attrs):
        # Void elements don't need closing
        void_elements = {
            "area", "base", "br", "col", "embed", "hr", "img",
            "input", "link", "meta", "param", "source", "track", "wbr",
        }
        if tag.lower() not in void_elements:
            self.open_tags.append(tag)

    def handle_endtag(self, tag):
        if self.open_tags and self.open_tags[-1] == tag:
            self.open_tags.pop()
        elif tag in self.open_tags:
            # Mismatched but exists somewhere in stack
            idx = len(self.open_tags) - 1 - self.open_tags[::-1].index(tag)
            self.open_tags.pop(idx)
        else:
            self.errors.append(f"Unexpected closing tag </{tag}>")


def validate_output(code: str, framework: str) -> ValidationResult:
    """Validate generated code for structural completeness.

    For JS/JSX/TSX: checks bracket/brace/paren balance.
    For HTML: uses Python's html.parser to check tag balance.

    Args:
        code: The generated code string.
        framework: Framework identifier for choosing validation strategy.

    Returns:
        ValidationResult with is_valid, is_broken, error, and warnings.
    """
    if not code or not code.strip():
        return ValidationResult(is_valid=False, is_broken=True, error="Empty output")

    if framework in ("vanilla", "webgl"):
        return _validate_html(code)
    else:
        return _validate_js(code)


def _validate_js(code: str) -> ValidationResult:
    """Validate JS/JSX/TSX code by checking bracket balance."""
    result = ValidationResult()

    # Strip string literals and comments to avoid false positives
    cleaned = _strip_strings_and_comments(code)

    # Count brackets
    open_braces = cleaned.count("{")
    close_braces = cleaned.count("}")
    open_parens = cleaned.count("(")
    close_parens = cleaned.count(")")
    open_brackets = cleaned.count("[")
    close_brackets = cleaned.count("]")

    # Check JSX self-closing and opening/closing tags
    jsx_open = len(re.findall(r"<[A-Z][a-zA-Z]*[\s>]", cleaned))
    jsx_close = len(re.findall(r"</[A-Z][a-zA-Z]*>", cleaned))
    jsx_self_close = len(re.findall(r"/\s*>", cleaned))

    errors = []

    brace_diff = open_braces - close_braces
    if brace_diff > 0:
        # Find approximate line of last unclosed brace
        line_num = _find_unclosed_line(code, "{", "}")
        errors.append(f"Unclosed braces ({brace_diff} extra open) near line {line_num}")
    elif brace_diff < 0:
        errors.append(f"Extra closing braces ({abs(brace_diff)} extra close)")

    paren_diff = open_parens - close_parens
    if paren_diff > 0:
        line_num = _find_unclosed_line(code, "(", ")")
        errors.append(f"Unclosed parentheses ({paren_diff} extra open) near line {line_num}")
    elif paren_diff < 0:
        errors.append(f"Extra closing parentheses ({abs(paren_diff)} extra close)")

    bracket_diff = open_brackets - close_brackets
    if bracket_diff > 0:
        errors.append(f"Unclosed brackets ({bracket_diff} extra open)")
    elif bracket_diff < 0:
        errors.append(f"Extra closing brackets ({abs(bracket_diff)} extra close)")

    if errors:
        result.is_valid = False
        result.is_broken = True
        result.error = "; ".join(errors)

    # Warnings (non-breaking)
    if jsx_open > jsx_close + jsx_self_close + 2:
        result.warnings.append(
            f"Possible unclosed JSX tags ({jsx_open} open vs {jsx_close} close + {jsx_self_close} self-closing)"
        )

    return result


def _validate_html(code: str) -> ValidationResult:
    """Validate HTML code using Python's html.parser."""
    result = ValidationResult()

    parser = _TagCounter()
    try:
        parser.feed(code)
    except Exception as e:
        result.warnings.append(f"HTML parse error: {e}")
        return result

    if parser.open_tags:
        result.is_valid = False
        result.is_broken = True
        result.error = f"Unclosed HTML tags: {', '.join(parser.open_tags[-5:])}"

    if parser.errors:
        result.warnings.extend(parser.errors[:5])

    return result


def _strip_strings_and_comments(code: str) -> str:
    """Remove string literals and comments to avoid false bracket counts."""
    # Remove single-line comments
    code = re.sub(r"//[^\n]*", "", code)
    # Remove multi-line comments
    code = re.sub(r"/\*[\s\S]*?\*/", "", code)
    # Remove template literals (simplified — doesn't handle nested)
    code = re.sub(r"`[^`]*`", '""', code)
    # Remove double-quoted strings
    code = re.sub(r'"(?:[^"\\]|\\.)*"', '""', code)
    # Remove single-quoted strings
    code = re.sub(r"'(?:[^'\\]|\\.)*'", "''", code)
    return code


def _find_unclosed_line(code: str, open_char: str, close_char: str) -> int:
    """Find the approximate line number of the last unclosed bracket."""
    depth = 0
    last_open_line = 1
    for i, line in enumerate(code.split("\n"), 1):
        for ch in line:
            if ch == open_char:
                depth += 1
                last_open_line = i
            elif ch == close_char:
                depth -= 1
    return last_open_line


def is_code_incomplete(code: str, framework: str) -> bool:
    """Quick check if code appears truncated.

    Returns True if brackets are unbalanced, suggesting truncation.
    """
    result = validate_output(code, framework)
    return result.is_broken
