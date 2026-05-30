"""
Backend Planner — decides if a project needs a backend and what stack.

Detects backend requirements from intent keywords, then chooses
the optimal stack based on the autonomous decision tree.
"""

import re
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class BackendStack:
    """Decided backend architecture."""

    project_type: str           # e-commerce | real-time | cms | saas | internal | data | simple
    language: str = "python"
    framework: str = "fastapi"
    database: str = "postgresql"
    secondary_db: str = ""      # redis if cache, etc.
    cache_layer: str = ""
    queue_system: str = ""
    auth_strategy: str = "jwt"  # jwt | oauth2 | session | api_key
    file_storage: str = "s3"    # s3 | local
    api_type: str = "rest"      # rest | graphql | grpc | websocket
    deploy_target: str = "docker"
    justification: dict = field(default_factory=dict)


# Keywords that signal a backend is needed
BACKEND_TRIGGERS = {
    "auth": ["auth", "login", "signup", "register", "user account", "sign in", "sign up", "oauth", "jwt"],
    "data_persistence": ["save", "store", "database", "persist", "history", "records"],
    "ecommerce": ["cart", "checkout", "payment", "order", "product catalog", "shop", "store", "ecommerce", "marketplace", "stripe"],
    "social": ["social", "chat", "message", "comment", "like", "follow", "post", "feed"],
    "realtime": ["real-time", "realtime", "live", "websocket", "chat", "notification", "presence"],
    "admin": ["admin panel", "admin dashboard", "cms", "content management"],
    "saas": ["saas", "subscription", "tenant", "multi-tenant", "billing", "plan"],
    "api": ["api", "rest api", "graphql", "endpoint", "backend"],
    "file": ["upload", "download", "file storage", "image upload", "media"],
    "search": ["search", "elasticsearch", "full-text"],
    "analytics": ["analytics", "tracking", "metrics", "dashboard", "reports"],
}


def needs_backend(intent: str, features: list[str] | None = None) -> tuple[bool, list[str]]:
    """Determine if this project requires a backend.

    Returns:
        (needs_backend, list of detected backend categories)
    """
    intent_lower = intent.lower()
    features = features or []

    detected = []
    for category, keywords in BACKEND_TRIGGERS.items():
        if any(kw in intent_lower for kw in keywords):
            detected.append(category)

    return (len(detected) > 0, detected)


def plan_backend_stack(intent: str, frontend_framework: str = "react") -> BackendStack:
    """Plan the backend stack based on intent analysis.

    Implements the decision tree from the autonomous backend agent spec.
    """
    intent_lower = intent.lower()
    _, categories = needs_backend(intent_lower)

    # Decision tree
    project_type = _detect_project_type(intent_lower, categories)

    stack = BackendStack(project_type=project_type)

    # Apply decision tree
    if project_type == "ecommerce":
        stack.framework = "fastapi"
        stack.database = "postgresql"
        stack.cache_layer = "redis"
        stack.queue_system = "celery"
        stack.file_storage = "s3"
        stack.auth_strategy = "jwt"
        stack.api_type = "rest"
        stack.justification = {
            "framework": "FastAPI for async perf and OpenAPI auto-docs",
            "database": "PostgreSQL for ACID transactions on orders/payments",
            "cache": "Redis for product catalog and session caching",
            "queue": "Celery for order emails, payment webhooks, inventory sync",
            "auth": "JWT for stateless API auth across clients",
        }

    elif project_type == "realtime":
        stack.framework = "fastapi"
        stack.database = "postgresql"
        stack.cache_layer = "redis"  # for pub/sub
        stack.auth_strategy = "jwt"
        stack.api_type = "rest+websocket"
        stack.justification = {
            "framework": "FastAPI native WebSocket support",
            "database": "PostgreSQL for message persistence",
            "cache": "Redis pub/sub for cross-instance message broadcasting",
            "auth": "JWT validated on WebSocket connect",
        }

    elif project_type == "cms":
        stack.framework = "django"
        stack.database = "postgresql"
        stack.file_storage = "s3"
        stack.auth_strategy = "session"
        stack.api_type = "rest"
        stack.justification = {
            "framework": "Django for admin interface and content modeling",
            "database": "PostgreSQL for relational content + full-text search",
            "auth": "Session-based for admin UX, JWT for public API",
        }

    elif project_type == "saas":
        stack.framework = "fastapi"
        stack.database = "postgresql"
        stack.cache_layer = "redis"
        stack.queue_system = "celery"
        stack.auth_strategy = "oauth2"
        stack.api_type = "rest"
        stack.justification = {
            "framework": "FastAPI for type-safe APIs with OpenAPI",
            "database": "PostgreSQL with row-level security for multi-tenancy",
            "cache": "Redis for rate limiting per tenant",
            "queue": "Celery for billing cycles, usage aggregation",
            "auth": "OAuth2 for SSO and workspace identity",
        }

    elif project_type == "internal":
        stack.framework = "fastapi"
        stack.database = "postgresql"
        stack.auth_strategy = "api_key"
        stack.api_type = "rest"
        stack.justification = {
            "framework": "FastAPI for internal team productivity",
            "database": "PostgreSQL for reliability",
            "auth": "API key for service-to-service auth",
        }

    elif project_type == "data":
        stack.framework = "fastapi"
        stack.database = "postgresql"
        stack.cache_layer = "redis"
        stack.queue_system = "background"
        stack.auth_strategy = "jwt"
        stack.api_type = "rest"
        stack.justification = {
            "framework": "FastAPI for streaming responses",
            "database": "PostgreSQL with materialized views for aggregates",
            "cache": "Redis for query result caching",
            "queue": "Background jobs for ETL pipelines",
        }

    else:  # simple
        stack.framework = "fastapi"
        stack.database = "sqlite"
        stack.auth_strategy = "jwt"
        stack.api_type = "rest"
        stack.justification = {
            "framework": "FastAPI for fast startup, low boilerplate",
            "database": "SQLite for zero-config dev, easy migration to Postgres later",
            "auth": "JWT for stateless API",
        }

    # Match Next.js frontend with Next.js API routes if simple enough
    if frontend_framework == "nextjs" and project_type == "simple":
        stack.framework = "nextjs-api"
        stack.justification["framework"] = "Next.js API routes — colocated with frontend, single deploy"

    return stack


def _detect_project_type(intent_lower: str, categories: list[str]) -> str:
    """Map detected categories to a project type."""
    # Order matters — check most specific first
    if "ecommerce" in categories:
        return "ecommerce"
    if "realtime" in categories:
        return "realtime"
    if "saas" in categories:
        return "saas"
    if "admin" in categories or any(k in intent_lower for k in ["cms", "blog", "content"]):
        return "cms"
    if "analytics" in categories:
        return "data"
    if "api" in categories and not any(c in categories for c in ["auth", "data_persistence"]):
        return "internal"
    return "simple"


def build_backend_intent(frontend_intent: str, stack: BackendStack) -> str:
    """Build a backend-specific intent from the original user request."""
    return f"""Backend for: {frontend_intent}

## Decided Stack (DO NOT change these)
- Project type: {stack.project_type}
- Framework: {stack.framework}
- Database: {stack.database}{f' + {stack.secondary_db}' if stack.secondary_db else ''}
- Cache: {stack.cache_layer or 'none'}
- Queue: {stack.queue_system or 'none'}
- Auth: {stack.auth_strategy}
- File storage: {stack.file_storage}
- API type: {stack.api_type}

## Justification
{chr(10).join(f'- {k}: {v}' for k, v in stack.justification.items())}

Generate the complete backend codebase per the rules in backend_base.md.
The output MUST end with an `## API Contract` section listing every endpoint
with its method, path, request schema, and response schema — this will be
consumed by the frontend code generator to wire up API calls correctly.
"""
