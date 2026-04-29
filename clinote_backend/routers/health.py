from fastapi import APIRouter, Depends
from firebase_admin import firestore
from config import get_settings
from dependencies import get_firestore

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(
    settings: dict = Depends(get_settings),
    db=Depends(get_firestore),
) -> dict:
    """
    Health check endpoint.
    Verifies Firestore connectivity and returns application status.
    """
    try:
        # Test Firestore connectivity
        import asyncio

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None, lambda: db.collection("_health_check").document("ping").get()
        )

        return {
            "success": True,
            "data": {
                "status": "ok",
                "version": settings.version,
                "environment": settings.environment,
            },
        }
    except Exception as e:
        return {
            "success": False,
            "error": {
                "code": "HEALTH_CHECK_FAILED",
                "message": f"Health check failed: {str(e)}",
            },
        }
