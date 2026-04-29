from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime
import uuid
from models.delivery import SendRequest, DeliveryStatus
from services.firestore_service import FirestoreService
from dependencies import verify_api_key, get_firestore

router = APIRouter(prefix="/sessions", tags=["delivery"])


async def _send_notes_background(
    session_id: str,
    practice_id: str,
    db,
    overrides: list[dict] = None,
):
    """Background task to send notes via email."""
    try:
        fs = FirestoreService(db)

        # Get session and notes
        session = await fs.get_doc("sessions", session_id)
        if not session:
            return

        notes = await fs.query_subdocs(
            "sessions",
            session_id,
            "notes",
            filters=[("state", "==", "approved")],
        )

        # Create delivery records
        for note in notes:
            delivery_id = str(uuid.uuid4())
            delivery_doc = {
                "note_id": note.get("id"),
                "note_type": note.get("type"),
                "status": DeliveryStatus.queued.value,
                "error": None,
                "sent_at": None,
                "delivered_at": None,
                "created_at": datetime.utcnow(),
            }

            await fs.create_subdoc(
                "sessions",
                session_id,
                "deliveries",
                delivery_doc,
                delivery_id,
            )

    except Exception as e:
        print(f"Error in background send task: {str(e)}")


@router.post("/{session_id}/send", response_model=dict)
async def send_notes(
    session_id: str,
    send_request: SendRequest,
    background_tasks: BackgroundTasks,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Send approved notes via email."""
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

        # Get approved notes
        notes = await fs.query_subdocs(
            "sessions",
            session_id,
            "notes",
            filters=[("state", "==", "approved")],
        )

        if not notes:
            raise HTTPException(
                status_code=400,
                detail={
                    "code": "NO_APPROVED_NOTES",
                    "message": "No approved notes to send",
                },
            )

        # Add background task to send notes
        background_tasks.add_task(
            _send_notes_background,
            session_id,
            practice_id,
            db,
            send_request.overrides,
        )

        # Update session state to sending
        await fs.update_doc(
            "sessions",
            session_id,
            {
                "state": "sending",
                "updated_at": datetime.utcnow(),
            },
        )

        return {
            "success": True,
            "data": {
                "message": "Notes queued for delivery",
                "notes_count": len(notes),
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SEND_FAILED",
                "message": f"Failed to send notes: {str(e)}",
            },
        )


@router.get("/{session_id}/deliveries", response_model=dict)
async def get_deliveries(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get delivery history for a session."""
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

        deliveries = await fs.query_subdocs(
            "sessions",
            session_id,
            "deliveries",
        )

        return {
            "success": True,
            "data": {
                "deliveries": deliveries,
                "count": len(deliveries),
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "DELIVERIES_FETCH_FAILED",
                "message": f"Failed to fetch deliveries: {str(e)}",
            },
        )
