import asyncio
import time
from typing import Optional
from fastapi import Depends, Header, HTTPException
from firebase_admin import firestore
from google.cloud import storage
from config import Settings, get_settings
from core.api_key import hash_api_key


# Simple in-process cache for API keys
_api_key_cache: dict[str, tuple[dict, float]] = {}


async def get_settings_dep() -> Settings:
    """Dependency to get settings."""
    return get_settings()


async def get_firestore():
    """Dependency to get Firestore client."""
    return firestore.client()


async def get_gcs_client():
    """Dependency to get GCS client."""
    return storage.Client()


async def verify_api_key(
    x_api_key: str = Header(..., alias="X-API-Key"),
    settings: Settings = Depends(get_settings_dep),
    db=Depends(get_firestore),
) -> dict:
    """
    Verify API key from X-API-Key header.
    Returns the API key document including practice_id.
    Raises HTTPException(401) on invalid key.
    """
    key_hash = hash_api_key(x_api_key)

    # Check cache
    if key_hash in _api_key_cache:
        cached_data, cached_time = _api_key_cache[key_hash]
        if time.time() - cached_time < settings.api_key_cache_ttl_s:
            return cached_data

    # Query Firestore
    try:
        loop = asyncio.get_event_loop()
        api_key_docs = await loop.run_in_executor(
            None,
            lambda: db.collection("api_keys")
            .where("key_hash", "==", key_hash)
            .where("is_active", "==", True)
            .limit(1)
            .stream(),
        )

        api_key_doc = None
        for doc in api_key_docs:
            api_key_doc = doc
            break

        if not api_key_doc:
            raise HTTPException(
                status_code=401,
                detail={"code": "INVALID_API_KEY", "message": "API key is invalid or inactive"},
            )

        api_key_data = api_key_doc.to_dict()
        api_key_data["id"] = api_key_doc.id

        # Update last_used_at
        await loop.run_in_executor(
            None, lambda: api_key_doc.reference.update({"last_used_at": firestore.SERVER_TIMESTAMP})
        )

        # Cache the result
        _api_key_cache[key_hash] = (api_key_data, time.time())

        return api_key_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"code": "AUTH_ERROR", "message": f"Failed to verify API key: {str(e)}"},
        )


def clear_api_key_cache():
    """Clear the API key cache. Useful for testing."""
    global _api_key_cache
    _api_key_cache.clear()
