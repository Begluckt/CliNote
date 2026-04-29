from fastapi import APIRouter, Depends, HTTPException
from services.firestore_service import FirestoreService
from dependencies import verify_api_key, get_firestore

router = APIRouter(prefix="/sessions", tags=["transcription"])


@router.get("/{session_id}/transcription", response_model=dict)
async def get_transcription(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get the transcription for a session."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Verify session exists and belongs to practice
        session = await fs.get_doc("sessions", session_id)
        if not session or session.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "SESSION_NOT_FOUND",
                    "message": "Session not found",
                },
            )

        # Get transcription from subcollection
        transcriptions = await fs.query_subdocs(
            "sessions",
            session_id,
            "transcriptions",
            limit=1,
        )

        if not transcriptions:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "TRANSCRIPTION_NOT_FOUND",
                    "message": "No transcription found for this session",
                },
            )

        transcription = transcriptions[0]
        return {
            "success": True,
            "data": transcription,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "TRANSCRIPTION_FETCH_FAILED",
                "message": f"Failed to fetch transcription: {str(e)}",
            },
        )
