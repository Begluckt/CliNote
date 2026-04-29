from enum import Enum
from fastapi import HTTPException

VALID_TRANSITIONS = {
    "created": ["recording", "uploaded", "cancelled"],
    "recording": ["uploaded", "cancelled"],
    "uploaded": ["transcribing", "failed"],
    "transcribing": ["generating", "failed"],
    "generating": ["review", "failed"],
    "review": ["sending", "cancelled"],
    "sending": ["completed", "failed"],
    "completed": [],
    "cancelled": [],
    "failed": [],
}


def can_transition(current: str, new: str) -> bool:
    """Check if transition from current state to new state is valid."""
    return new in VALID_TRANSITIONS.get(current, [])


def assert_transition(session_id: str, current: str, new: str) -> None:
    """Assert that a state transition is valid, raise HTTPException if not."""
    if not can_transition(current, new):
        raise HTTPException(
            status_code=409,
            detail={
                "code": "WRONG_SESSION_STATE",
                "message": f"Cannot transition session {session_id} from '{current}' to '{new}'",
            },
        )
