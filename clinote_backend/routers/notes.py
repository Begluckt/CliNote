from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
import uuid
from models.note import NoteUpdate, NoteApprove, NoteState, NoteType
from services.firestore_service import FirestoreService
from dependencies import verify_api_key, get_firestore

router = APIRouter(prefix="/sessions", tags=["notes"])


@router.post("/{session_id}/notes/generate", response_model=dict)
async def generate_notes(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Trigger note generation for a session (called via webhook)."""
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

        return {
            "success": True,
            "data": {"message": "Note generation triggered"},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "GENERATE_NOTES_FAILED",
                "message": f"Failed to generate notes: {str(e)}",
            },
        )


@router.get("/{session_id}/notes", response_model=dict)
async def list_notes(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """List all notes for a session."""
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

        notes = await fs.query_subdocs(
            "sessions",
            session_id,
            "notes",
        )

        return {
            "success": True,
            "data": {
                "notes": notes,
                "count": len(notes),
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "LIST_NOTES_FAILED",
                "message": f"Failed to list notes: {str(e)}",
            },
        )


@router.get("/{session_id}/notes/{note_id}", response_model=dict)
async def get_note(
    session_id: str,
    note_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get a specific note."""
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

        note = await fs.get_subdoc("sessions", session_id, "notes", note_id)
        if not note:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "NOTE_NOT_FOUND",
                    "message": "Note not found",
                },
            )

        return {
            "success": True,
            "data": note,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "NOTE_FETCH_FAILED",
                "message": f"Failed to fetch note: {str(e)}",
            },
        )


@router.patch("/{session_id}/notes/{note_id}", response_model=dict)
async def update_note(
    session_id: str,
    note_id: str,
    note_update: NoteUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update note content and increment version."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]
        user_id = api_key_data.get("user_id", "")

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

        # Get current note
        note = await fs.get_subdoc("sessions", session_id, "notes", note_id)
        if not note:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "NOTE_NOT_FOUND",
                    "message": "Note not found",
                },
            )

        # Create history entry for previous version
        current_version = note.get("version", 1)
        history = note.get("history", [])
        history.append({
            "version": current_version,
            "content": note.get("content", ""),
            "edited_by": note.get("last_edited_by", user_id),
            "edited_at": note.get("updated_at", datetime.utcnow()),
        })

        # Update note
        update_data = {
            "content": note_update.content,
            "version": current_version + 1,
            "history": history,
            "last_edited_by": user_id,
            "state": NoteState.ready.value,
            "updated_at": datetime.utcnow(),
        }

        await fs.update_subdoc("sessions", session_id, "notes", note_id, update_data)

        updated_note = await fs.get_subdoc("sessions", session_id, "notes", note_id)
        return {
            "success": True,
            "data": updated_note,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "NOTE_UPDATE_FAILED",
                "message": f"Failed to update note: {str(e)}",
            },
        )


@router.post("/{session_id}/notes/{note_id}/approve", response_model=dict)
async def approve_note(
    session_id: str,
    note_id: str,
    approval: NoteApprove,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Approve a note."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]
        user_id = api_key_data.get("user_id", "")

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

        # Get current note
        note = await fs.get_subdoc("sessions", session_id, "notes", note_id)
        if not note:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "NOTE_NOT_FOUND",
                    "message": "Note not found",
                },
            )

        # Update note as approved
        update_data = {
            "state": NoteState.approved.value,
            "approved_by": user_id,
            "approved_at": datetime.utcnow(),
            "comment": approval.comment,
            "updated_at": datetime.utcnow(),
        }

        await fs.update_subdoc("sessions", session_id, "notes", note_id, update_data)

        # Increment session approved_count
        approved_count = session.get("approved_count", 0) + 1
        await fs.update_doc(
            "sessions",
            session_id,
            {"approved_count": approved_count},
        )

        updated_note = await fs.get_subdoc("sessions", session_id, "notes", note_id)
        return {
            "success": True,
            "data": updated_note,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "NOTE_APPROVE_FAILED",
                "message": f"Failed to approve note: {str(e)}",
            },
        )


@router.post("/{session_id}/notes/approve-all", response_model=dict)
async def approve_all_notes(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Approve all ready notes in a session."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]
        user_id = api_key_data.get("user_id", "")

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

        # Get all ready notes
        notes = await fs.query_subdocs(
            "sessions",
            session_id,
            "notes",
            filters=[("state", "==", NoteState.ready.value)],
        )

        approved_count = 0
        for note in notes:
            update_data = {
                "state": NoteState.approved.value,
                "approved_by": user_id,
                "approved_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }
            await fs.update_subdoc("sessions", session_id, "notes", note["id"], update_data)
            approved_count += 1

        # Update session
        await fs.update_doc(
            "sessions",
            session_id,
            {"approved_count": session.get("approved_count", 0) + approved_count},
        )

        return {
            "success": True,
            "data": {
                "approved_count": approved_count,
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "APPROVE_ALL_FAILED",
                "message": f"Failed to approve all notes: {str(e)}",
            },
        )
