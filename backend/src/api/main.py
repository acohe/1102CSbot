"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config.development import settings
from backend.src.api.routes import acquisitions, documents, agents, analytics
from backend.src.database.postgres import create_tables
from backend.src.database.mongodb import mongodb

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting BIA Acquisition Agent API")

    # Create database tables
    create_tables()
    logger.info("Database tables created")

    # Connect to MongoDB
    mongodb.connect()
    logger.info("Connected to MongoDB")

    yield

    # Shutdown
    logger.info("Shutting down BIA Acquisition Agent API")
    mongodb.disconnect()


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="AI Agent system for BIA GS-13 1102 Acquisitions Officer",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "BIA Acquisition Agent API",
        "version": "0.1.0",
        "status": "operational",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
    }


# Include routers
app.include_router(
    acquisitions.router,
    prefix=f"{settings.API_V1_PREFIX}/acquisitions",
    tags=["acquisitions"],
)

app.include_router(
    documents.router,
    prefix=f"{settings.API_V1_PREFIX}/documents",
    tags=["documents"],
)

app.include_router(
    agents.router,
    prefix=f"{settings.API_V1_PREFIX}/agents",
    tags=["agents"],
)

app.include_router(
    analytics.router,
    prefix=f"{settings.API_V1_PREFIX}/analytics",
    tags=["analytics"],
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.src.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower(),
    )
