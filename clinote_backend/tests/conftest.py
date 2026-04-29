import pytest
from unittest.mock import Mock, AsyncMock, MagicMock
from fastapi.testclient import TestClient
from datetime import datetime
import uuid

from main import app
from dependencies import verify_api_key, get_firestore


# Mock API key data for authenticated requests
MOCK_API_KEY_DATA = {
    "id": "test-api-key-id",
    "user_id": "test-user-id",
    "practice_id": "test-practice-id",
    "email": "test@example.com",
    "full_name": "Test Doctor",
    "display_title": "Dr.",
    "role": "doctor",
    "is_active": True,
    "created_at": datetime.utcnow(),
}


@pytest.fixture
def mock_firestore():
    """Create a mock Firestore client."""
    return AsyncMock()


@pytest.fixture
def mock_api_key_dep():
    """Override verify_api_key to return mock data."""
    async def _mock_verify():
        return MOCK_API_KEY_DATA

    return _mock_verify


@pytest.fixture
def client(mock_api_key_dep, mock_firestore):
    """Create a test client with mocked dependencies."""
    app.dependency_overrides[verify_api_key] = mock_api_key_dep
    app.dependency_overrides[get_firestore] = lambda: mock_firestore

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_patient():
    """Create a sample patient dictionary."""
    return {
        "id": str(uuid.uuid4()),
        "patient_id": str(uuid.uuid4()),
        "practice_id": "test-practice-id",
        "full_name": "John Doe",
        "dob": "1990-01-01",
        "nhs_number": "123-456-7890",
        "email": "john@example.com",
        "phone": "555-1234",
        "assigned_to": "test-user-id",
        "notes": "Test patient",
        "is_active": True,
        "session_count": 0,
        "redacted_at": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


@pytest.fixture
def sample_session():
    """Create a sample session dictionary."""
    return {
        "id": str(uuid.uuid4()),
        "session_id": str(uuid.uuid4()),
        "patient_id": str(uuid.uuid4()),
        "practice_id": "test-practice-id",
        "created_by": "test-user-id",
        "state": "created",
        "session_type": "initial",
        "referred_by": None,
        "flags": {
            "red_flag": False,
            "referral_needed": False,
            "medication_change": False,
        },
        "audio_duration_s": None,
        "transcript_id": None,
        "notes_count": 0,
        "approved_count": 0,
        "scheduled_at": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


@pytest.fixture
def sample_note():
    """Create a sample note dictionary."""
    return {
        "id": str(uuid.uuid4()),
        "note_id": str(uuid.uuid4()),
        "session_id": str(uuid.uuid4()),
        "type": "soap_notes",
        "state": "ready",
        "content": "Sample note content",
        "version": 1,
        "history": [],
        "approved_by": None,
        "approved_at": None,
        "comment": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


@pytest.fixture
def sample_user():
    """Create a sample user dictionary."""
    return {
        "id": "test-user-id",
        "user_id": "test-user-id",
        "practice_id": "test-practice-id",
        "email": "test@example.com",
        "full_name": "Test Doctor",
        "display_title": "Dr.",
        "role": "doctor",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
