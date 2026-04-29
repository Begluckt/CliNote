from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
from firebase_admin import firestore
import uuid
from models.patient import PatientCreate, PatientUpdate, PatientResponse
from dependencies import verify_api_key, get_firestore
from services.firestore_service import FirestoreService

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=dict)
async def list_patients(
    search: str = Query(None),
    assigned_to: str = Query(None),
    page: int = Query(1),
    limit: int = Query(50),
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """List patients with optional filtering."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        filters = [("practice_id", "==", practice_id), ("is_active", "==", True)]
        if assigned_to:
            filters.append(("assigned_to", "==", assigned_to))

        patients = await fs.query_docs(
            "patients",
            filters,
            limit=limit * page,
        )

        # Apply search filter if provided
        if search:
            search_lower = search.lower()
            patients = [
                p
                for p in patients
                if search_lower in p.get("full_name", "").lower()
                or search_lower in p.get("nhs_number", "").lower()
                or search_lower in p.get("email", "").lower()
            ]

        # Apply pagination
        start = (page - 1) * limit
        paginated = patients[start : start + limit]

        return {
            "success": True,
            "data": {
                "patients": paginated,
                "total": len(patients),
                "page": page,
                "limit": limit,
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "LIST_PATIENTS_FAILED",
                "message": f"Failed to list patients: {str(e)}",
            },
        )


@router.post("", response_model=dict)
async def create_patient(
    patient_create: PatientCreate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Create a new patient."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        patient_id = str(uuid.uuid4())
        patient_doc = {
            **patient_create.model_dump(),
            "practice_id": practice_id,
            "is_active": True,
            "session_count": 0,
            "redacted_at": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        await fs.create_doc("patients", patient_doc, patient_id)
        patient_doc["patient_id"] = patient_id

        return {
            "success": True,
            "data": patient_doc,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "PATIENT_CREATE_FAILED",
                "message": f"Failed to create patient: {str(e)}",
            },
        )


@router.get("/{patient_id}", response_model=dict)
async def get_patient(
    patient_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get a patient by ID."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        patient = await fs.get_doc("patients", patient_id)
        if not patient or patient.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "PATIENT_NOT_FOUND",
                    "message": "Patient not found",
                },
            )

        return {
            "success": True,
            "data": patient,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "PATIENT_FETCH_FAILED",
                "message": f"Failed to fetch patient: {str(e)}",
            },
        )


@router.patch("/{patient_id}", response_model=dict)
async def update_patient(
    patient_id: str,
    patient_update: PatientUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update a patient."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Verify patient exists and belongs to practice
        patient = await fs.get_doc("patients", patient_id)
        if not patient or patient.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "PATIENT_NOT_FOUND",
                    "message": "Patient not found",
                },
            )

        update_data = patient_update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()

        await fs.update_doc("patients", patient_id, update_data)

        updated = await fs.get_doc("patients", patient_id)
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
                "code": "PATIENT_UPDATE_FAILED",
                "message": f"Failed to update patient: {str(e)}",
            },
        )


@router.delete("/{patient_id}", response_model=dict)
async def delete_patient(
    patient_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """
    Delete a patient (GDPR redaction).
    Marks the patient's data as redacted.
    """
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Verify patient exists and belongs to practice
        patient = await fs.get_doc("patients", patient_id)
        if not patient or patient.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "PATIENT_NOT_FOUND",
                    "message": "Patient not found",
                },
            )

        # Redact patient data
        await fs.update_doc(
            "patients",
            patient_id,
            {
                "full_name": "REDACTED",
                "email": None,
                "phone": None,
                "nhs_number": None,
                "notes": None,
                "redacted_at": datetime.utcnow(),
                "is_active": False,
            },
        )

        return {
            "success": True,
            "data": {"message": "Patient data redacted successfully"},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "PATIENT_DELETE_FAILED",
                "message": f"Failed to delete patient: {str(e)}",
            },
        )
