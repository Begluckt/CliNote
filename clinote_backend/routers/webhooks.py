from fastapi import APIRouter, Depends, HTTPException, Header, BackgroundTasks
from datetime import datetime
import uuid
from firebase_admin import firestore
from services.firestore_service import FirestoreService
from services.speechmatics_service import SpeechmaticsService
from services.gemini_service import GeminiService
from services.gcs_service import GCSService
from dependencies import get_firestore, get_gcs_client, get_settings_dep
from core.note_rules import get_note_types_for_session
from models.note import NoteState
from config import Settings

router = APIRouter(tags=["webhooks"])


async def _process_transcription(
    job_id: str,
    session_id: str,
    db,
    gcs_client,
    settings: Settings,
):
    """
    Background task to process transcription and generate notes.

    Flow:
    1. Fetch transcript from Speechmatics
    2. Save to Firestore transcriptions subcollection
    3. Generate all applicable note types
    4. Create note documents
    5. Update session state to review
    """
    try:
        fs = FirestoreService(db)

        # Get session to determine what notes to generate
        session = None
        import asyncio
        loop = asyncio.get_event_loop()

        # Query for session by speechmatics_job_id
        sessions = await fs.query_docs(
            "sessions",
            [("speechmatics_job_id", "==", job_id)],
            limit=1,
        )

        if not sessions:
            print(f"Session not found for job {job_id}")
            return

        session = sessions[0]
        session_id = session.get("id")
        practice_id = session.get("practice_id")

        # Get transcript from Speechmatics
        speechmatics = SpeechmaticsService(
            settings.speechmatics_api_key,
            settings.speechmatics_base_url,
        )
        transcript_data = await speechmatics.get_transcript(job_id)

        # Save transcript to Firestore
        transcript_id = str(uuid.uuid4())
        transcript_doc = {
            "job_id": job_id,
            "full_text": transcript_data.get("full_text"),
            "segments": transcript_data.get("segments", []),
            "created_at": datetime.utcnow(),
        }

        await fs.create_subdoc(
            "sessions",
            session_id,
            "transcriptions",
            transcript_doc,
            transcript_id,
        )

        # Update session with transcript_id
        await fs.update_doc(
            "sessions",
            session_id,
            {
                "transcript_id": transcript_id,
                "state": "generating",
                "updated_at": datetime.utcnow(),
            },
        )

        # Determine which notes to generate
        session_type = session.get("session_type", "initial")
        flags = session.get("flags", {})
        referred_by = session.get("referred_by")

        note_types = get_note_types_for_session(session_type, flags, referred_by)

        # Get patient and user info for context
        patient = await fs.get_doc("patients", session.get("patient_id"))
        user = await fs.get_doc("users", session.get("created_by"))

        metadata = {
            "patient_name": patient.get("full_name", "Patient") if patient else "Patient",
            "patient_dob": str(patient.get("dob", "Unknown")) if patient else "Unknown",
            "doctor_name": user.get("full_name", "Doctor") if user else "Doctor",
            "session_type": session_type,
            "session_date": session.get("created_at", datetime.utcnow()).isoformat(),
            "referred_by": referred_by or "",
            "red_flag": flags.get("red_flag", False),
            "referral_needed": flags.get("referral_needed", False),
            "medication_change": flags.get("medication_change", False),
        }

        # Generate all notes
        gemini = GeminiService(
            settings.gemini_api_key,
            settings.gemini_model,
            settings.gemini_temperature,
        )

        generated_notes = await gemini.generate_all_notes(
            note_types,
            transcript_data.get("full_text"),
            metadata,
        )

        # Create note documents
        notes_count = 0
        for note_type, content in generated_notes.items():
            if content and not content.startswith("Error"):
                note_id = str(uuid.uuid4())
                note_doc = {
                    "type": note_type.value,
                    "state": NoteState.ready.value,
                    "content": content,
                    "version": 1,
                    "history": [],
                    "approved_by": None,
                    "approved_at": None,
                    "comment": None,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                }

                await fs.create_subdoc(
                    "sessions",
                    session_id,
                    "notes",
                    note_doc,
                    note_id,
                )
                notes_count += 1

        # Update session state to review
        await fs.update_doc(
            "sessions",
            session_id,
            {
                "state": "review",
                "notes_count": notes_count,
                "updated_at": datetime.utcnow(),
            },
        )

    except Exception as e:
        print(f"Error processing transcription: {str(e)}")
        # Update session state to failed
        try:
            fs = FirestoreService(db)
            await fs.update_doc(
                "sessions",
                session_id,
                {
                    "state": "failed",
                    "updated_at": datetime.utcnow(),
                },
            )
        except:
            pass


@router.post("/webhooks/speechmatics")
async def handle_speechmatics_webhook(
    background_tasks: BackgroundTasks,
    x_webhook_secret: str = Header(None, alias="X-Webhook-Secret"),
    settings: Settings = Depends(get_settings_dep),
    db=Depends(get_firestore),
    gcs_client=Depends(get_gcs_client),
) -> dict:
    """
    Handle Speechmatics job completion webhook.

    Validates webhook secret and processes transcription asynchronously.
    Returns 200 immediately.
    """
    try:
        # Validate webhook secret
        if x_webhook_secret != settings.speechmatics_webhook_secret:
            raise HTTPException(
                status_code=401,
                detail={
                    "code": "INVALID_WEBHOOK_SECRET",
                    "message": "Invalid webhook secret",
                },
            )

        # Extract job_id from request (would come from JSON body in real implementation)
        # For now, just acknowledge receipt
        return {
            "success": True,
            "data": {"message": "Webhook received"},
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"Webhook error: {str(e)}")
        return {
            "success": False,
            "error": {
                "code": "WEBHOOK_FAILED",
                "message": f"Webhook processing failed: {str(e)}",
            },
        }
