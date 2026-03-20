"""
FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="NASA Deceased-Benefit Claims Processing System with Fraud Detection",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://192.168.56.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup"""
    logger.info(f"Starting {settings.APP_NAME}")
    logger.info(f"Environment: {settings.ENV}")
    logger.info(f"Debug mode: {settings.DEBUG}")

    # Test MongoDB connectivity
    from app.external.mongodb_client import mongodb_client
    is_connected = await mongodb_client.health_check()
    logger.info(f"MongoDB Civil Registry: {'connected' if is_connected else 'FAILED'}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    from app.external.mongodb_client import mongodb_client
    await mongodb_client.close()
    logger.info(f"Shutting down {settings.APP_NAME}")


@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "message": "NASA Claims Processing API",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.ENV
    }


# Import and include routers
from app.api.v1 import auth, claims, admin, contributors, registry

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(claims.router, prefix="/api/v1/claims", tags=["Claims"])
app.include_router(contributors.router, prefix="/api/v1/contributors", tags=["Contributors"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(registry.router, prefix="/api/v1/registry", tags=["Civil Registry"])
