from fastapi import APIRouter, Depends, HTTPException
from firebase_admin import firestore
from datetime import datetime
import uuid
from models.user import UserCreate, UserUpdate, UserResponse
from dependencies import verify_api_key, get_firestore, get_settings_dep
from services.firestore_service import FirestoreService
from core.api_key import generate_api_key, hash_api_key
from config import Settings

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=dict)
async def get_current_user(
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Get current authenticated user."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Get the practice to find the associated user
        # In this case, we return basic user info from the API key document
        user_data = {
            "user_id": api_key_data.get("user_id", ""),
            "practice_id": practice_id,
            "email": api_key_data.get("email", ""),
            "full_name": api_key_data.get("full_name", ""),
            "display_title": api_key_data.get("display_title", "Dr."),
            "role": api_key_data.get("role", "doctor"),
            "is_active": api_key_data.get("is_active", True),
            "created_at": api_key_data.get("created_at", datetime.utcnow()),
            "updated_at": api_key_data.get("updated_at", datetime.utcnow()),
        }
        return {
            "success": True,
            "data": user_data,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "USER_FETCH_FAILED",
                "message": f"Failed to fetch user: {str(e)}",
            },
        )


@router.patch("/me", response_model=dict)
async def update_current_user(
    user_update: UserUpdate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Update current authenticated user."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]
        user_id = api_key_data.get("user_id", "")

        update_data = user_update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()

        await fs.update_doc("users", user_id, update_data)

        # Fetch updated user
        updated_user = await fs.get_doc("users", user_id)
        return {
            "success": True,
            "data": updated_user,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "USER_UPDATE_FAILED",
                "message": f"Failed to update user: {str(e)}",
            },
        )


@router.get("", response_model=dict)
async def list_users(
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """List all users in the practice."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        users = await fs.query_docs(
            "users",
            [("practice_id", "==", practice_id), ("is_active", "==", True)],
        )
        return {
            "success": True,
            "data": {"users": users},
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "LIST_USERS_FAILED",
                "message": f"Failed to list users: {str(e)}",
            },
        )


@router.post("", response_model=dict)
async def create_user(
    user_create: UserCreate,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Create a new user and generate API key."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Create user document
        user_id = str(uuid.uuid4())
        user_doc = {
            "email": user_create.email,
            "full_name": user_create.full_name,
            "display_title": user_create.display_title,
            "role": user_create.role,
            "practice_id": practice_id,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        await fs.create_doc("users", user_doc, user_id)

        # Generate API key
        raw_api_key = generate_api_key()
        key_hash = hash_api_key(raw_api_key)

        api_key_doc = {
            "key_hash": key_hash,
            "user_id": user_id,
            "practice_id": practice_id,
            "email": user_create.email,
            "full_name": user_create.full_name,
            "display_title": user_create.display_title,
            "role": user_create.role,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "last_used_at": None,
        }

        await fs.create_doc("api_keys", api_key_doc)

        user_doc["user_id"] = user_id
        return {
            "success": True,
            "data": {
                "user": user_doc,
                "api_key": raw_api_key,
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "USER_CREATE_FAILED",
                "message": f"Failed to create user: {str(e)}",
            },
        )


@router.delete("/{user_id}", response_model=dict)
async def delete_user(
    user_id: str,
    api_key_data: dict = Depends(verify_api_key),
    db=Depends(get_firestore),
) -> dict:
    """Soft-delete a user (mark as inactive)."""
    try:
        fs = FirestoreService(db)
        practice_id = api_key_data["practice_id"]

        # Verify user belongs to practice
        user = await fs.get_doc("users", user_id)
        if not user or user.get("practice_id") != practice_id:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "USER_NOT_FOUND",
                    "message": "User not found",
                },
            )

        # Mark as inactive
        await fs.update_doc("users", user_id, {"is_active": False})

        return {
            "success": True,
            "data": {"message": "User deleted successfully"},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "USER_DELETE_FAILED",
                "message": f"Failed to delete user: {str(e)}",
            },
        )
