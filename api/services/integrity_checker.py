"""
Post-generation integrity checker.

Runs AFTER code generation, BEFORE saving to disk.
Catches and auto-fixes the most common issues that prevent generated code from building:

1. Missing critical files (index.html, tailwind.config.js, tsconfig.json)
2. Corrupted config files (markdown prose leaked into JS/JSON)
3. Mismatched import paths (main.tsx imports a CSS file that doesn't exist)
4. Missing Tailwind directives in CSS
5. Truncated files (incomplete JSON, unclosed functions)

This is the quality gate that ensures "it builds on first try".
"""

import re
import json
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class IntegrityReport:
    """Result of integrity check."""
    is_valid: bool = True
    issues_found: int = 0
    issues_fixed: int = 0
    issues: list[str] = field(default_factory=list)
    fixes_applied: list[str] = field(default_factory=list)


# ─── Required files per framework ─────────────────────────────────────────────

REQUIRED_FILES = {
    "react": {
        "package.json": True,
        "vite.config.ts": True,
        "index.html": True,
        "src/main.tsx": True,
        "src/App.tsx": True,
    },
    "nextjs": {
        "package.json": True,
        "app/page.tsx": True,
        "app/layout.tsx": True,
    },
    "vue": {
        "package.json": True,
        "vite.config.ts": True,
        "index.html": True,
        "src/main.ts": True,
        "src/App.vue": True,
    },
    "vanilla": {},
    "webgl": {},
    "threejs": {
        "package.json": True,
        "vite.config.ts": True,
        "index.html": True,
    },
    "gsap": {
        "package.json": True,
        "index.html": True,
    },
}

# ─── Template files for auto-generation ───────────────────────────────────────

INDEX_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>App</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""

TAILWIND_CONFIG_TEMPLATE = """/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
"""

POSTCSS_CONFIG_TEMPLATE = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""

TSCONFIG_TEMPLATE = """{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": false,
    "noUnusedParameters": false,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"]
}
"""

VITE_ENV_DTS = """/// <reference types="vite/client" />
"""


def check_and_fix(code: str, framework: str) -> tuple[str, IntegrityReport]:
    """Run all integrity checks and auto-fix issues.

    Args:
        code: The full multi-file code string (// FILE: format)
        framework: Framework identifier

    Returns:
        Tuple of (fixed_code, report)
    """
    report = IntegrityReport()

    if not code or "// FILE:" not in code:
        return code, report

    # Parse into file dict
    files = _parse_files(code)
    if not files:
        return code, report

    # ─── Check 1: Clean corrupted config files ────────────────────────────────
    files, r = _fix_corrupted_configs(files)
    _merge_report(report, r)

    # ─── Check 2: Fix CSS import mismatches ───────────────────────────────────
    files, r = _fix_css_imports(files, framework)
    _merge_report(report, r)

    # ─── Check 3: Ensure Tailwind setup is complete ───────────────────────────
    files, r = _ensure_tailwind_setup(files, framework)
    _merge_report(report, r)

    # ─── Check 4: Add missing critical files ──────────────────────────────────
    files, r = _add_missing_files(files, framework)
    _merge_report(report, r)

    # ─── Check 5: Fix package.json issues ─────────────────────────────────────
    files, r = _fix_package_json(files, framework)
    _merge_report(report, r)

    # ─── Check 6: Ensure tsconfig.json exists for TS projects ─────────────────
    files, r = _ensure_tsconfig(files, framework)
    _merge_report(report, r)

    # Rebuild code string
    report.is_valid = report.issues_found == 0 or report.issues_fixed == report.issues_found
    fixed_code = _rebuild_code(files)

    if report.issues_found > 0:
        logger.info(
            f"Integrity check: {report.issues_found} issues found, "
            f"{report.issues_fixed} auto-fixed. "
            f"{'✓ All fixed' if report.is_valid else '⚠ Some issues remain'}"
        )
        for fix in report.fixes_applied:
            logger.info(f"  🔧 {fix}")

    return fixed_code, report


def _parse_files(code: str) -> dict[str, str]:
    """Parse // FILE: format into a dict of {path: content}."""
    files = {}
    pattern = r"// FILE: (.+?)(?:\n)(.*?)(?=// FILE:|$)"
    matches = re.findall(pattern, code, re.DOTALL)
    for filepath, content in matches:
        filepath = filepath.strip()
        files[filepath] = content.rstrip()
    return files


def _rebuild_code(files: dict[str, str]) -> str:
    """Rebuild the // FILE: format from a dict."""
    parts = []
    for filepath, content in files.items():
        parts.append(f"// FILE: {filepath}\n{content}")
    return "\n\n".join(parts)


def _merge_report(main: IntegrityReport, sub: IntegrityReport):
    """Merge a sub-report into the main report."""
    main.issues_found += sub.issues_found
    main.issues_fixed += sub.issues_fixed
    main.issues.extend(sub.issues)
    main.fixes_applied.extend(sub.fixes_applied)


def _fix_corrupted_configs(files: dict[str, str]) -> tuple[dict[str, str], IntegrityReport]:
    """Fix config files that have markdown prose leaked into them.

    Common issue: postcss.config.js, vite.config.ts, tailwind.config.js
    get markdown explanations appended after the actual code.
    """
    report = IntegrityReport()
    config_files = [
        "postcss.config.js", "postcss.config.cjs", "postcss.config.mjs",
        "vite.config.ts", "vite.config.js",
        "tailwind.config.js", "tailwind.config.ts", "tailwind.config.cjs",
        "tsconfig.json", "tsconfig.node.json",
    ]

    for filepath in config_files:
        if filepath not in files:
            continue

        content = files[filepath]
        original = content

        # Remove markdown prose after the config (common: model adds explanation)
        # Look for patterns like "\n\nThis production-grade..." or "\n\n**Key Features..."
        # or "\n\n## " that indicate markdown leaked in
        prose_patterns = [
            r"\n\n(?:This|The|Here|Note|Key|Features|Architecture|Styling|##|\*\*|---)[^\n]*(?:\n.*)*$",
            r"\n\n```\w*\n.*$",  # Trailing code fence
        ]
        for pattern in prose_patterns:
            content = re.sub(pattern, "", content, flags=re.DOTALL)

        # For JS config files: ensure they end with a proper export
        if filepath.endswith((".js", ".cjs", ".mjs", ".ts")):
            # Find the last complete statement (ends with } or ; or ))
            lines = content.split("\n")
            last_code_line = len(lines) - 1
            for i in range(len(lines) - 1, -1, -1):
                stripped = lines[i].strip()
                if stripped and (stripped.endswith("}") or stripped.endswith(";") or stripped.endswith(")")):
                    last_code_line = i
                    break
            content = "\n".join(lines[:last_code_line + 1])

        # For JSON files: find the outermost {} and discard everything after
        if filepath.endswith(".json"):
            brace_depth = 0
            end_idx = len(content)
            for i, ch in enumerate(content):
                if ch == "{":
                    brace_depth += 1
                elif ch == "}":
                    brace_depth -= 1
                    if brace_depth == 0:
                        end_idx = i + 1
                        break
            content = content[:end_idx]

        if content != original:
            files[filepath] = content
            report.issues_found += 1
            report.issues_fixed += 1
            report.fixes_applied.append(f"Cleaned corrupted config: {filepath}")

    return files, report


def _fix_css_imports(files: dict[str, str], framework: str) -> tuple[dict[str, str], IntegrityReport]:
    """Fix mismatched CSS import paths.

    Common issue: main.tsx imports './styles/globals.css' but the file is at './index.css'
    """
    report = IntegrityReport()

    # Find the main entry file
    main_files = ["src/main.tsx", "src/main.ts", "src/main.jsx", "src/main.js"]
    main_file = None
    for mf in main_files:
        if mf in files:
            main_file = mf
            break

    if not main_file:
        return files, report

    main_content = files[main_file]

    # Find CSS imports in main
    css_imports = re.findall(r"import\s+['\"](.+\.css)['\"]", main_content)

    for css_import in css_imports:
        # Resolve the import path relative to main file's directory
        if css_import.startswith("./"):
            resolved = "src/" + css_import[2:]
        elif css_import.startswith("../"):
            resolved = css_import[3:]
        else:
            resolved = "src/" + css_import

        # Check if the file exists
        if resolved not in files:
            # Try to find the actual CSS file
            css_files = [f for f in files if f.endswith(".css")]
            if css_files:
                # Use the first CSS file that looks like a global stylesheet
                global_css = None
                for cf in css_files:
                    if any(kw in cf for kw in ["global", "index", "main", "app", "style"]):
                        global_css = cf
                        break
                if not global_css:
                    global_css = css_files[0]

                # Fix the import in main
                # Convert file path to import path relative to src/
                if global_css.startswith("src/"):
                    new_import = "./" + global_css[4:]
                else:
                    new_import = "../" + global_css

                main_content = main_content.replace(css_import, new_import)
                files[main_file] = main_content

                report.issues_found += 1
                report.issues_fixed += 1
                report.fixes_applied.append(
                    f"Fixed CSS import: '{css_import}' → '{new_import}' in {main_file}"
                )
            else:
                # No CSS file exists — create a minimal one
                css_path = resolved
                files[css_path] = "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n"
                report.issues_found += 1
                report.issues_fixed += 1
                report.fixes_applied.append(f"Created missing CSS file: {css_path}")

    return files, report


def _ensure_tailwind_setup(files: dict[str, str], framework: str) -> tuple[dict[str, str], IntegrityReport]:
    """Ensure Tailwind CSS is properly configured when used.

    Checks:
    - If package.json has tailwindcss, ensure tailwind.config exists
    - If CSS has @tailwind directives, ensure postcss.config exists
    - If tailwind.config exists, ensure content paths are correct
    """
    report = IntegrityReport()

    # Check if Tailwind is being used
    uses_tailwind = False
    pkg = files.get("package.json", "")
    if "tailwindcss" in pkg:
        uses_tailwind = True

    # Also check CSS files for @tailwind directives
    for filepath, content in files.items():
        if filepath.endswith(".css") and "@tailwind" in content:
            uses_tailwind = True
            break

    if not uses_tailwind:
        return files, report

    # Ensure tailwind.config.js exists
    tw_configs = ["tailwind.config.js", "tailwind.config.ts", "tailwind.config.cjs"]
    has_tw_config = any(f in files for f in tw_configs)

    if not has_tw_config:
        files["tailwind.config.js"] = TAILWIND_CONFIG_TEMPLATE
        report.issues_found += 1
        report.issues_fixed += 1
        report.fixes_applied.append("Added missing tailwind.config.js")

    # Ensure postcss.config.js exists
    postcss_configs = ["postcss.config.js", "postcss.config.cjs", "postcss.config.mjs"]
    has_postcss = any(f in files for f in postcss_configs)

    if not has_postcss:
        files["postcss.config.js"] = POSTCSS_CONFIG_TEMPLATE
        report.issues_found += 1
        report.issues_fixed += 1
        report.fixes_applied.append("Added missing postcss.config.js")

    # Ensure at least one CSS file has @tailwind directives
    has_tailwind_css = False
    for filepath, content in files.items():
        if filepath.endswith(".css") and "@tailwind base" in content:
            has_tailwind_css = True
            break

    if not has_tailwind_css:
        # Find the CSS file imported by main and add directives
        css_files = [f for f in files if f.endswith(".css") and "src/" in f]
        if css_files:
            target_css = css_files[0]
            existing = files[target_css]
            if "@tailwind" not in existing:
                files[target_css] = "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n\n" + existing
                report.issues_found += 1
                report.issues_fixed += 1
                report.fixes_applied.append(f"Added @tailwind directives to {target_css}")

    return files, report


def _add_missing_files(files: dict[str, str], framework: str) -> tuple[dict[str, str], IntegrityReport]:
    """Add critical missing files that prevent the project from building."""
    report = IntegrityReport()

    required = REQUIRED_FILES.get(framework, {})

    for filepath, is_required in required.items():
        if not is_required:
            continue

        # Check if file exists (with some flexibility on extensions)
        exists = filepath in files
        if not exists:
            # Check variants (e.g., main.tsx vs main.ts)
            base = filepath.rsplit(".", 1)[0] if "." in filepath else filepath
            variants = [f for f in files if f.startswith(base)]
            if variants:
                exists = True

        if not exists:
            # Generate the missing file
            generated = _generate_missing_file(filepath, files, framework)
            if generated:
                files[filepath] = generated
                report.issues_found += 1
                report.issues_fixed += 1
                report.fixes_applied.append(f"Added missing required file: {filepath}")

    return files, report


def _generate_missing_file(filepath: str, existing_files: dict[str, str], framework: str) -> str:
    """Generate content for a missing required file."""
    if filepath == "index.html":
        # Determine the main entry script
        main_script = "/src/main.tsx"
        for f in existing_files:
            if f.startswith("src/main."):
                main_script = f"/{f}"
                break
        return INDEX_HTML_TEMPLATE.replace("/src/main.tsx", main_script)

    elif filepath == "vite.config.ts":
        return """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
"""

    elif filepath == "src/main.tsx":
        # Find the CSS file
        css_import = ""
        for f in existing_files:
            if f.endswith(".css") and "src/" in f:
                css_import = f"import './{f[4:]}'\n"
                break
        if not css_import:
            css_import = "import './index.css'\n"

        return f"""import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
{css_import}
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
"""

    elif filepath == "src/App.tsx":
        return """export default function App() {
  return <div>App</div>
}
"""

    return ""


def _fix_package_json(files: dict[str, str], framework: str) -> tuple[dict[str, str], IntegrityReport]:
    """Fix common package.json issues."""
    report = IntegrityReport()

    if "package.json" not in files:
        return files, report

    content = files["package.json"]

    try:
        pkg = json.loads(content)
    except json.JSONDecodeError:
        # Try to fix
        content = re.sub(r",\s*([}\]])", r"\1", content)
        content = re.sub(r"//[^\n]*\n", "\n", content)
        try:
            pkg = json.loads(content)
        except json.JSONDecodeError:
            report.issues_found += 1
            report.issues.append("package.json is invalid JSON and could not be auto-fixed")
            return files, report

    changed = False

    # Ensure scripts.dev exists
    if "scripts" not in pkg:
        pkg["scripts"] = {}
    if "dev" not in pkg["scripts"]:
        pkg["scripts"]["dev"] = "vite"
        changed = True
    if "build" not in pkg["scripts"]:
        pkg["scripts"]["build"] = "vite build"
        changed = True

    # Ensure vite is in devDependencies for React/Vue projects
    if framework in ("react", "vue", "nextjs", "threejs"):
        if "devDependencies" not in pkg:
            pkg["devDependencies"] = {}
        if "vite" not in pkg.get("devDependencies", {}):
            pkg["devDependencies"]["vite"] = "^5.0.0"
            changed = True
        if framework == "react" and "@vitejs/plugin-react" not in pkg.get("devDependencies", {}):
            pkg["devDependencies"]["@vitejs/plugin-react"] = "^4.2.0"
            changed = True

    if changed:
        files["package.json"] = json.dumps(pkg, indent=2, ensure_ascii=False)
        report.issues_found += 1
        report.issues_fixed += 1
        report.fixes_applied.append("Fixed package.json (added missing scripts/deps)")

    return files, report


def _ensure_tsconfig(files: dict[str, str], framework: str) -> tuple[dict[str, str], IntegrityReport]:
    """Ensure tsconfig.json exists for TypeScript projects."""
    report = IntegrityReport()

    # Check if any .ts or .tsx files exist
    has_typescript = any(f.endswith((".ts", ".tsx")) for f in files if "node_modules" not in f)

    if has_typescript and "tsconfig.json" not in files:
        files["tsconfig.json"] = TSCONFIG_TEMPLATE
        report.issues_found += 1
        report.issues_fixed += 1
        report.fixes_applied.append("Added missing tsconfig.json")

    # Also add vite-env.d.ts if missing
    if has_typescript and "src/vite-env.d.ts" not in files:
        files["src/vite-env.d.ts"] = VITE_ENV_DTS
        report.issues_found += 1
        report.issues_fixed += 1
        report.fixes_applied.append("Added missing src/vite-env.d.ts")

    return files, report
