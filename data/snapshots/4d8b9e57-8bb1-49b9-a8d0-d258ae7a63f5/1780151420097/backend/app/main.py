from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import engine, init_db, close_redis
from app.core.exceptions import (
    F1BaseException, f1_exception_handler,
    validation_exception_handler, http_exception_handler,
    general_exception_handler
)
from app.core.logging import setup_logging
from app.middleware.cors import setup_cors
from app.middleware.logging import LoggingMiddleware
from app.routers import auth, users, cars, drivers, races, telemetry, websocket
from app.services.websocket_manager import websocket_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    setup_logging(settings.DEBUG)
    
    # Start Redis pub/sub listener for WebSocket scaling
    import asyncio
    asyncio.create_task(websocket_manager.start_redis_listener())
    
    yield
    
    # Shutdown
    await close_redis()
    await websocket_manager.stop()


def create_app() -> FastAPI:
    """Application factory."""
    app = FastAPI(
        title=settings.APP_NAME,
        description="""
        # F1 Ultra Luxury API
        
        Premium Formula 1 experience backend with real-time WebSocket support.
        
        ## Features
        - JWT Authentication
        - Real-time race telemetry via WebSocket
        - 3D car configurator data
        - Driver profiles and statistics
        - Race schedules and results
        
        ## WebSocket
        Connect to `/ws?token=YOUR_JWT` for live updates.
        
        ## Authentication
        All protected endpoints require Bearer token in Authorization header.
        """,
        version="1.0.0",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        lifespan=lifespan
    )
    
    # CORS
    setup_cors(app)
    
    # Middleware
    app.add_middleware(LoggingMiddleware)
    
    # Exception handlers
    app.add_exception_handler(F1BaseException, f1_exception_handler)
    from fastapi.exceptions import RequestValidationError
    from fastapi import HTTPException
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
    
    # Routers
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(cars.router)
    app.include_router(drivers.router)
    app.include_router(races.router)
    app.include_router(telemetry.router)
    # WebSocket router is included for HTTP endpoints, WS endpoint registered separately
    app.include_router(websocket.router)
    
    # WebSocket endpoint
    from app.routers.websocket import websocket_endpoint
    app.add_api_websocket_route("/ws", websocket_endpoint)
    
    # Health check
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return JSONResponse(
            content={
                "status": "healthy",
                "service": settings.APP_NAME,
                "version": "1.0.0"
            },
            status_code=status.HTTP_200_OK
        )
    
    # Root
    @app.get("/")
    async def root():
        """API root."""
        return {
            "name": settings.APP_NAME,
            "version": "1.0.0",
            "docs": "/docs" if settings.DEBUG else None
        }
    
    return app


app = create_app()
