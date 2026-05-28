from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health, query, intents, devices, packages, ping, alerts, metrics
from app.config import settings

app = FastAPI(
    title="NOC Network AI Assistant API",
    description="Secure internal chat interface translating natural language queries to real-time network insights.",
    version="1.0.0"
)

# Configure CORS for local development environments
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this in production to front-end domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
# Health check registered at raw `/health`
app.include_router(health.router)

# Versioned APIs mounted under `/api/v1`
app.include_router(query.router, prefix="/api/v1")
app.include_router(intents.router, prefix="/api/v1")
app.include_router(devices.router, prefix="/api/v1")
app.include_router(packages.router, prefix="/api/v1")
app.include_router(ping.router, prefix="/api/v1")
app.include_router(alerts.router, prefix="/api/v1")
app.include_router(metrics.router, prefix="/api/v1")

@app.get("/")
async def root() -> dict:
    """
    Root endpoint offering basic API meta details.
    """
    return {
        "service": "noc-network-ai-assistant-api",
        "version": "1.0.0",
        "documentation": "/docs"
    }
