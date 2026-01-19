# FastAPI Application Entry Point
# Load environment variables FIRST before any other imports
from dotenv import load_dotenv
load_dotenv()

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.api.routes import workflow, health, n8n
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan event handler."""
    # Startup
    settings = get_settings()
    setup_logging(settings.LOG_LEVEL)
    yield
    # Shutdown - close MCP client
    from app.services.mcp.mcp_client import close_mcp_client
    await close_mcp_client()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    
    app = FastAPI(
        title="n8n Workflow Builder API",
        version=settings.APP_VERSION,
        description="REST API for n8n Workflow Builder powered by OpenAI Agent SDK and n8n-MCP",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(health.router, prefix="/api/v1", tags=["Health"])
    app.include_router(workflow.router, prefix="/api/v1", tags=["Workflow (Legacy)"])
    app.include_router(n8n.router, prefix="/api/v1", tags=["n8n"])
    
    return app


app = create_app()
