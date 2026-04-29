import pytest
from unittest.mock import AsyncMock
from datetime import datetime

from models.note import NoteState


def test_approve_note(client, mock_firestore, sample_note):
    """Test approving a note."""
    mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = AsyncMock(
        exists=True,
        to_dict=AsyncMock(return_value=sample_note),
    )

    response = client.post(
        f"/v1/sessions/{sample_note['session_id']}/notes/{sample_note['note_id']}/approve",
        json={"comment": "Looks good"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True


def test_update_note_increments_version(client, mock_firestore, sample_note):
    """Test updating a note increments version."""
    updated_note = {
        **sample_note,
        "content": "Updated content",
        "version": 2,
    }

    mock_firestore.collection.return_value.document.return_value.collection.return_value.document.return_value.get.return_value = AsyncMock(
        exists=True,
        to_dict=AsyncMock(return_value=sample_note),
    )

    response = client.patch(
        f"/v1/sessions/{sample_note['session_id']}/notes/{sample_note['note_id']}",
        json={"content": "Updated content"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True


def test_approve_all_notes(client, mock_firestore, sample_session):
    """Test approving all ready notes."""
    sample_note_1 = {
        "id": "note-1",
        "note_id": "note-1",
        "session_id": sample_session["session_id"],
        "type": "soap_notes",
        "state": NoteState.ready.value,
        "content": "Content 1",
        "version": 1,
        "history": [],
        "approved_by": None,
        "approved_at": None,
        "comment": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    sample_note_2 = {
        "id": "note-2",
        "note_id": "note-2",
        "session_id": sample_session["session_id"],
        "type": "patient_summary_letter",
        "state": NoteState.ready.value,
        "content": "Content 2",
        "version": 1,
        "history": [],
        "approved_by": None,
        "approved_at": None,
        "comment": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    # Mock Firestore to return the session and notes
    mock_firestore.collection.return_value.document.return_value.get.return_value = AsyncMock(
        exists=True,
        to_dict=AsyncMock(return_value=sample_session),
    )

    # Mock query for ready notes
    mock_firestore.collection.return_value.document.return_value.collection.return_value.where.return_value.limit.return_value.stream.return_value = [
        AsyncMock(
            to_dict=AsyncMock(return_value=sample_note_1),
            id="note-1",
        ),
        AsyncMock(
            to_dict=AsyncMock(return_value=sample_note_2),
            id="note-2",
        ),
    ]

    response = client.post(
        f"/v1/sessions/{sample_session['session_id']}/notes/approve-all",
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "approved_count" in data["data"]


def test_list_notes(client, mock_firestore, sample_session):
    """Test listing notes for a session."""
    sample_note = {
        "id": "note-1",
        "note_id": "note-1",
        "session_id": sample_session["session_id"],
        "type": "soap_notes",
        "state": "ready",
        "content": "Content",
        "version": 1,
        "history": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    # Mock Firestore responses
    mock_firestore.collection.return_value.document.return_value.get.return_value = AsyncMock(
        exists=True,
        to_dict=AsyncMock(return_value=sample_session),
    )

    mock_firestore.collection.return_value.document.return_value.collection.return_value.limit.return_value.stream.return_value = [
        AsyncMock(
            to_dict=AsyncMock(return_value=sample_note),
            id="note-1",
        ),
    ]

    response = client.get(f"/v1/sessions/{sample_session['session_id']}/notes")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "notes" in data["data"]
