"""
Determines which note types to generate for a given session.
"""
from models.note import NoteType


def get_note_types_for_session(
    session_type: str, flags: dict, referred_by: str | None
) -> list[NoteType]:
    """
    Determine which note types should be generated for a session.

    Args:
        session_type: "initial", "follow-up", or "discharge"
        flags: Dictionary with red_flag, referral_needed, medication_change
        referred_by: Who referred the patient, if any

    Returns:
        List of NoteType enums in order
    """
    types = [NoteType.soap_notes, NoteType.patient_summary_letter]

    if session_type == "follow-up":
        types.append(NoteType.appointment_note_2)

    if flags.get("referral_needed"):
        types.append(NoteType.referral_letter)

    if referred_by:
        types.append(NoteType.thankyou_letter)

    # Deduplicate while preserving order
    return list(dict.fromkeys(types))
