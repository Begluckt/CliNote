from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
import uuid
from models.session import SessionCreate, SessionUpdate, SessionResponse, SessionState
from dependencies import verify_api_key, get_firestore
from services.firestore_service import FirestoreService
from core.state_machine import assert_transition

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=dict)
async def create_session(
    session_create: SessionCreate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Create a new session."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]
        user_id = api_key_data.get("user_id", "")

        # Verify patient exists
        patient = await fs.get_doc("patients", session_create.patient_id)
        if not patient or patient.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "PATIENT_NOT_FOUND",
                    "message": "Patient not found",
                },
            )

        session_id = str(uuid.uuid4())
        session_doc = {
            "patient_id": session_create.patient_id,
            "session_type": session_create.session_type,
            "referred_by": session_create.referred_by,
            "flags": session_create.flags.model_dump(),
            "scheduled_at": session_create.scheduled_at,
            "practice_id": practice_id,
            "created_by": user_id,
            "state": SessionState.created.value,
            "audio_duration_s": None,
            "transcript_id": None,
            "notes_count": 0,
            "approved_count": 0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        await fs.create_doc("sessions", session_doc, session_id)
        session_doc["session_id"] = session_id

        return {
            "success": True,
            "data": session_doc,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SESSION_CREATE_FAILED",
                "message": f"Failed to create session: {str(e)}",
            },
        )


@router.get("", response_model=dict)
async def list_sessions(
    patient_id: str = Query(None),
    state: str = Query(None),
    page: int = Query(1),
    limit: int = Query(50),
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """List sessions with optional filtering."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        filters = [("practice_id", "==", practice_id)]
        if patient_id:
            filters.append(("patient_id", "==", patient_id))
        if state:
            filters.append(("state", "==", state))

        sessions = await fs.query_docs(
            "sessions",
            filters,
            limit=limit * page,
        )

        # Apply pagination
        start = (page - 1) * limit
        paginated = sessions[start : start + limit]

        return {
            "success": True,
            "data": {
                "sessions": paginated,
                "total": len(sessions),
                "page": page,
                "limit": limit,
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "LIST_SESSIONS_FAILED",
                "message": f"Failed to list sessions: {str(e)}",
            },
        )


@router.get("/{session_id}", response_model=dict)
async def get_session(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get a session by ID."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        session = await fs.get_doc("sessions", session_id)
        if not session or session.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "SESSION_NOT_FOUND",
                    "message": "Session not found",
                },
            )

        return {
            "success": True,
            "data": session,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SESSION_FETCH_FAILED",
                "message": f"Failed to fetch session: {str(e)}",
            },
        )


@router.patch("/{session_id}", response_model=dict)
async def update_session(
    session_id: str,
    session_update: SessionUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update a session."""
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

        update_data = session_update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()

        # Convert flags back to dict if provided
        if "flags" in update_data and update_data["flags"] is not None:
            update_data["flags"] = update_data["flags"].model_dump()

        await fs.update_doc("sessions", session_id, update_data)

        updated = await fs.get_doc("sessions", session_id)
        return {
            "success": True,
            "data": updated,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SESSION_UPDATE_FAILED",
                "message": f"Failed to update session: {str(e)}",
            },
        )


@router.delete("/{session_id}", response_model=dict)
async def delete_session(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Cancel a session (sets state to cancelled)."""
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

        # Validate state transition
        assert_transition(session_id, session.get("state", "created"), "cancelled")

        await fs.update_doc(
            "sessions",
            session_id,
            {
                "state": SessionState.cancelled.value,
                "updated_at": datetime.utcnow(),
            },
        )

        return {
            "success": True,
            "data": {"message": "Session cancelled successfully"},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SESSION_DELETE_FAILED",
                "message": f"Failed to cancel session: {str(e)}",
            },
        )
