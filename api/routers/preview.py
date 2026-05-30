import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..storage.dynamo import DynamoStorage

logger = logging.getLogger(__name__)
router = APIRouter()

dynamo = DynamoStorage()


class PreviewRequest(BaseModel):
    session_id: str
    code: Optional[str] = None


class PreviewResponse(BaseModel):
    html: str
    framework: str
    is_single_file: bool


@router.post("/preview")
async def prepare_preview(body: PreviewRequest) -> PreviewResponse:
    """Prepare code for sandboxed preview.

    If code is provided directly, use it. Otherwise, load the last
    code snapshot from the session history.
    """
    code = body.code

    if not code:
        # Load from session history
        session = await dynamo.get_session(body.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        history = await dynamo.get_history(body.session_id)
        for msg in reversed(history):
            if msg.get("code"):
                code = msg["code"]
                break

    if not code:
        raise HTTPException(status_code=404, detail="No code found for preview")

    framework = "vanilla"
    session = await dynamo.get_session(body.session_id)
    if session:
        framework = session.get("framework", "vanilla")

    # Determine if it's a single-file HTML output
    is_single_file = framework in ("vanilla", "webgl") or (
        code.strip().startswith("<!DOCTYPE") or code.strip().startswith("<html")
    )

    # For single-file outputs, return as-is
    if is_single_file:
        return PreviewResponse(
            html=code,
            framework=framework,
            is_single_file=True,
        )

    # For component-based frameworks, wrap in a minimal HTML shell
    html = _wrap_component(code, framework)
    return PreviewResponse(
        html=html,
        framework=framework,
        is_single_file=False,
    )


def _wrap_component(code: str, framework: str) -> str:
    """Wrap a component in a minimal HTML shell for iframe preview."""
    if framework in ("react", "nextjs"):
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }}</style>
</head>
<body>
    <div id="root"></div>
    <script type="text/babel">
{code}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(React.createElement(App || (() => null)));
    </script>
</body>
</html>"""

    elif framework == "vue":
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://unpkg.com/vue@3/dist/vue.global.js"></script>
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }}</style>
</head>
<body>
    <div id="app"></div>
    <script>
{code}
    </script>
</body>
</html>"""

    elif framework == "threejs":
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
    <style>body {{ margin: 0; overflow: hidden; }} canvas {{ display: block; }}</style>
</head>
<body>
    <script>
{code}
    </script>
</body>
</html>"""

    elif framework == "gsap":
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://unpkg.com/gsap@3/dist/gsap.min.js"></script>
    <script src="https://unpkg.com/gsap@3/dist/ScrollTrigger.min.js"></script>
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }}</style>
</head>
<body>
    <script>
{code}
    </script>
</body>
</html>"""

    # Default: wrap as plain HTML
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }}</style>
</head>
<body>
    <script>
{code}
    </script>
</body>
</html>"""
