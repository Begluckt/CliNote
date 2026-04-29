from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from datetime import datetime
import uuid
from services.firestore_service import FirestoreService
from services.gcs_service import GCSService
from dependencies import verify_api_key, get_firestore, get_gcs_client
from core.state_machine import assert_transition
from models.session import SessionState

router = APIRouter(prefix="/sessions", tags=["audio"])


@router.post("/{session_id}/audio", response_model=dict)
async def upload_audio(
    session_id: str,
    file: UploadFile = File(...),
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
    gcs_client=Depends(get_gcs_client),
) -> dict:
    """Upload audio file for a session."""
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
        current_state = session.get("state", SessionState.created.value)
        assert_transition(session_id, current_state, SessionState.recording.value)

        # Read file
        file_content = await file.read()
        if not file_content:
            raise HTTPException(
                status_code=400,
                detail={
                    "code": "EMPTY_FILE",
                    "message": "File is empty",
                },
            )

        # Determine file extension and content type
        filename = file.filename or "audio.wav"
        extension = filename.split(".")[-1] if "." in filename else "wav"
        content_type = file.content_type or "audio/wav"

        # Upload to GCS
        from config import get_settings

        settings = get_settings()
        gcs = GCSService(gcs_client, settings.gcs_audio_bucket)
        patient_id = session.get("patient_id")
        gcs_path, file_size = await gcs.upload_audio(
            practice_id, patient_id, session_id, file_content, content_type, extension
        )

        # Create audio document in subcollection
        audio_id = str(uuid.uuid4())
        audio_doc = {
            "gcs_path": gcs_path,
            "file_size": file_size,
            "filename": filename,
            "content_type": content_type,
            "uploaded_at": datetime.utcnow(),
        }

        await fs.create_subdoc(
            "sessions", session_id, "audio", audio_doc, audio_id
        )

        # Update session state to "uploaded"
        await fs.update_doc(
            "sessions",
            session_id,
            {
                "state": SessionState.uploaded.value,
                "updated_at": datetime.utcnow(),
            },
        )

        return {
            "success": True,
            "data": {
                "audio_id": audio_id,
                "gcs_path": gcs_path,
                "file_size": file_size,
                "session_state": SessionState.uploaded.value,
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "AUDIO_UPLOAD_FAILED",
                "message": f"Failed to upload audio: {str(e)}",
            },
        )


@router.post("/{session_id}/audio/retry", response_model=dict)
async def retry_transcription(
    session_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Retry transcription for a failed session."""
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

        current_state = session.get("state")
        if current_state != SessionState.failed.value:
            raise HTTPException(
                status_code=400,
                detail={
                    "code": "INVALID_STATE",
                    "message": "Can only retry failed sessions",
                },
            )

        # Reset to uploaded state to allow retranscription
        await fs.update_doc(
            "sessions",
            session_id,
            {
                "state": SessionState.uploaded.value,
                "updated_at": datetime.utcnow(),
            },
        )

        return {
            "success": True,
            "data": {"session_state": SessionState.uploaded.value},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "RETRY_FAILED",
                "message": f"Failed to retry transcription: {str(e)}",
            },
        )
