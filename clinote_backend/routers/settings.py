from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
import uuid
from models.settings import (
    SettingsUpdate,
    TemplateUpdate,
    RecipientCreate,
    RecipientUpdate,
)
from services.firestore_service import FirestoreService
from dependencies import verify_api_key, get_firestore

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=dict)
async def get_settings(
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get practice settings."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        settings = await fs.get_doc("practices", practice_id)
        if not settings:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "SETTINGS_NOT_FOUND",
                    "message": "Settings not found",
                },
            )

        return {
            "success": True,
            "data": settings,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SETTINGS_FETCH_FAILED",
                "message": f"Failed to fetch settings: {str(e)}",
            },
        )


@router.patch("", response_model=dict)
async def update_settings(
    settings_update: SettingsUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update practice settings."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        update_data = settings_update.model_dump(exclude_unset=True)
        if "default_routing" in update_data:
            update_data["default_routing"] = update_data["default_routing"].model_dump()

        update_data["updated_at"] = datetime.utcnow()

        await fs.update_doc("practices", practice_id, update_data)

        settings = await fs.get_doc("practices", practice_id)
        return {
            "success": True,
            "data": settings,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "SETTINGS_UPDATE_FAILED",
                "message": f"Failed to update settings: {str(e)}",
            },
        )


@router.get("/templates", response_model=dict)
async def list_templates(
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """List note generation templates."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        templates = await fs.query_subdocs(
            "practices",
            practice_id,
            "templates",
        )

        return {
            "success": True,
            "data": {
                "templates": templates,
                "count": len(templates),
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "TEMPLATES_FETCH_FAILED",
                "message": f"Failed to fetch templates: {str(e)}",
            },
        )


@router.patch("/templates/{template_id}", response_model=dict)
async def update_template(
    template_id: str,
    template_update: TemplateUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update a template."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        update_data = template_update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()

        if template_update.reset:
            update_data = {"reset": True, "updated_at": datetime.utcnow()}

        await fs.update_subdoc("practices", practice_id, "templates", template_id, update_data)

        template = await fs.get_subdoc("practices", practice_id, "templates", template_id)
        return {
            "success": True,
            "data": template,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "TEMPLATE_UPDATE_FAILED",
                "message": f"Failed to update template: {str(e)}",
            },
        )


@router.get("/recipients", response_model=dict)
async def list_recipients(
    role: str = Query(None),
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """List delivery recipients."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        filters = []
        if role:
            filters.append(("role", "==", role))

        recipients = await fs.query_subdocs(
            "practices",
            practice_id,
            "recipients",
            filters=filters,
        )

        return {
            "success": True,
            "data": {
                "recipients": recipients,
                "count": len(recipients),
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "RECIPIENTS_FETCH_FAILED",
                "message": f"Failed to fetch recipients: {str(e)}",
            },
        )


@router.post("/recipients", response_model=dict)
async def create_recipient(
    recipient_create: RecipientCreate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Create a delivery recipient."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        recipient_id = str(uuid.uuid4())
        recipient_doc = {
            **recipient_create.model_dump(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        await fs.create_subdoc(
            "practices",
            practice_id,
            "recipients",
            recipient_doc,
            recipient_id,
        )

        recipient_doc["id"] = recipient_id
        return {
            "success": True,
            "data": recipient_doc,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "RECIPIENT_CREATE_FAILED",
                "message": f"Failed to create recipient: {str(e)}",
            },
        )


@router.patch("/recipients/{recipient_id}", response_model=dict)
async def update_recipient(
    recipient_id: str,
    recipient_update: RecipientUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update a delivery recipient."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        update_data = recipient_update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()

        await fs.update_subdoc("practices", practice_id, "recipients", recipient_id, update_data)

        recipient = await fs.get_subdoc("practices", practice_id, "recipients", recipient_id)
        return {
            "success": True,
            "data": recipient,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "RECIPIENT_UPDATE_FAILED",
                "message": f"Failed to update recipient: {str(e)}",
            },
        )


@router.delete("/recipients/{recipient_id}", response_model=dict)
async def delete_recipient(
    recipient_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Delete a delivery recipient."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Firestore doesn't have native delete, so we mark as inactive
        await fs.update_subdoc(
            "practices",
            practice_id,
            "recipients",
            recipient_id,
            {"is_active": False},
        )

        return {
            "success": True,
            "data": {"message": "Recipient deleted successfully"},
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "RECIPIENT_DELETE_FAILED",
                "message": f"Failed to delete recipient: {str(e)}",
            },
        )
