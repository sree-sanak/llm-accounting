"""Main FastAPI application for AI Cost Attribution System."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import CORS_ORIGINS
from app.storage import init_storage

# Create FastAPI app
app = FastAPI(
    title="AI Cost Attribution System",
    description="Multi-vendor AI cost tracking with x402-style verifiable receipts",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize storage on startup."""
    init_storage()


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint."""
    return {
        "message": "AI Cost Attribution System API",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Import and include routers
from app.routes import ai_gateway, receipts, analytics

app.include_router(ai_gateway.router, prefix="/v1", tags=["AI Gateway"])
app.include_router(receipts.router, prefix="/v1", tags=["Receipts"])
app.include_router(analytics.router, prefix="/v1", tags=["Analytics"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
