from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import firebase_admin
from firebase_admin import credentials
from config import get_settings

# Import routers
from routers import health, users, patients, sessions, audio, transcription, notes, delivery, settings, webhooks

# Settings
settings = get_settings()

# Firebase initialization
def init_firebase():
    """Initialize Firebase Admin SDK."""
    try:
        if not firebase_admin._apps:
            # Try to initialize with default credentials (GOOGLE_APPLICATION_CREDENTIALS env var)
            cred = credentials.ApplicationDefault()
            firebase_admin.initialize_app(
                cred,
                {
                    "projectId": settings.gcp_project_id,
                },
            )
    except Exception as e:
        print(f"Firebase initialization warning: {e}")


def shutdown_firebase():
    """Shutdown Firebase."""
    try:
        if firebase_admin._apps:
            firebase_admin.delete_app(firebase_admin.get_app())
    except Exception as e:
        print(f"Firebase shutdown warning: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for app startup/shutdown."""
    # Startup
    init_firebase()
    yield
    # Shutdown
    shutdown_firebase()


# Create FastAPI app
app = FastAPI(
    title="CliNote API",
    description="FastAPI backend for CliNote system",
    version=settings.version,
    lifespan=lifespan,
)

# CORS middleware
cors_origins = settings.cors_origins.split(",") if settings.cors_origins != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(422)
async def validation_exception_handler(request: Request, exc: Exception):
    """Handle validation errors."""
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Validation error",
                "details": str(exc),
            },
        },
    )


@app.exception_handler(404)
async def not_found_exception_handler(request: Request, exc: Exception):
    """Handle 404 errors."""
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": {
                "code": "NOT_FOUND",
                "message": "Endpoint not found",
            },
        },
    )


# Include routers
app.include_router(health.router)
app.include_router(users.router, prefix="/v1")
app.include_router(patients.router, prefix="/v1")
app.include_router(sessions.router, prefix="/v1")
app.include_router(audio.router, prefix="/v1")
app.include_router(transcription.router, prefix="/v1")
app.include_router(notes.router, prefix="/v1")
app.include_router(delivery.router, prefix="/v1")
app.include_router(settings.router, prefix="/v1")
app.include_router(webhooks.router)  # Webhooks at root, not /v1

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "success": True,
        "data": {
            "name": "CliNote API",
            "version": settings.version,
            "environment": settings.environment,
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=settings.environment == "development",
    )
