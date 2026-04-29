import asyncio
import google.generativeai as genai
from typing import Optional, Dict
from models.note import NoteType
from config import get_settings


class GeminiService:
    """Service for generating clinical notes using Google Gemini."""

    DEFAULT_PROMPTS = {
        NoteType.soap_notes: """You are an expert clinical documentation specialist. Based on the transcription provided,
generate comprehensive SOAP notes (Subjective, Objective, Assessment, Plan) for a clinical session.

The SOAP notes should:
- **Subjective**: Summarize patient's chief complaint, history of present illness, relevant medical/social history
- **Objective**: Include vital signs (if mentioned), examination findings, test results
- **Assessment**: Document clinical impressions, diagnoses, clinical reasoning
- **Plan**: Include treatment plan, medications, follow-up arrangements, referrals

Format as professional medical documentation suitable for the patient's medical record. Use clear section headers and clinical terminology appropriate for medical documentation.

Transcription to process:
{transcript}

Session metadata:
- Patient: {patient_name} (DOB: {patient_dob})
- Doctor: {doctor_name}
- Session type: {session_type}
- Date: {session_date}
- Red flag identified: {red_flag}
- Referral needed: {referral_needed}
- Medication change: {medication_change}""",

        NoteType.patient_summary_letter: """You are an expert clinical documentation specialist. Generate a patient-friendly summary letter based on the clinical session transcription.

The letter should:
- Begin with a warm greeting
- Summarize the key points of the session in simple, non-technical language
- Explain the clinical findings and diagnosis in terms the patient can understand
- Outline the treatment plan and next steps
- Include information about any medications or lifestyle changes recommended
- End with contact information for follow-up questions
- Be written as a formal letter with date and signature block

Use professional but accessible language. Avoid medical jargon or explain terms clearly if used.

Transcription to process:
{transcript}

Session metadata:
- Patient: {patient_name} (DOB: {patient_dob})
- Doctor: {doctor_name}
- Session type: {session_type}
- Date: {session_date}""",

        NoteType.referral_letter: """You are an expert clinical documentation specialist. Generate a professional referral letter for a specialist.

The letter should:
- Include practice letterhead details
- State the reason for referral clearly
- Provide relevant clinical history and examination findings
- Include relevant test results and investigations
- Specify the specialty being referred to
- Include urgency of referral if applicable
- Request specific assessments or recommendations
- Include all relevant clinical information for the specialist to make an informed assessment

Write in professional medical language suitable for specialist-to-specialist communication.

Transcription to process:
{transcript}

Session metadata:
- Patient: {patient_name} (DOB: {patient_dob})
- Referring doctor: {doctor_name}
- Session type: {session_type}
- Date: {session_date}
- Referral needed: {referral_needed}""",

        NoteType.thankyou_letter: """You are an expert clinical documentation specialist. Generate a professional thank you letter to the referring GP.

The letter should:
- Thank the GP for the referral
- Summarize the findings and assessment from the consultation
- Outline the management plan and any treatments initiated
- Indicate any follow-up arrangements
- Offer availability for future collaboration
- Be written in professional medical language

Keep it concise but comprehensive, suitable for GP-to-GP communication.

Transcription to process:
{transcript}

Session metadata:
- Referred by: {referred_by}
- Patient: {patient_name} (DOB: {patient_dob})
- Doctor: {doctor_name}
- Session type: {session_type}
- Date: {session_date}""",

        NoteType.appointment_note_2: """You are an expert clinical documentation specialist. Generate a follow-up appointment note based on the session transcription.

The note should:
- Record the reason for the follow-up appointment
- Document any changes in the patient's condition since last visit
- Include examination findings and vital signs (if mentioned)
- Summarize clinical assessment
- Document any adjustments to treatment or management plan
- Include recommendations for next appointment timing
- Record any patient education or counseling provided

Write in professional clinical documentation format suitable for medical records.

Transcription to process:
{transcript}

Session metadata:
- Patient: {patient_name} (DOB: {patient_dob})
- Doctor: {doctor_name}
- Session type: {session_type}
- Date: {session_date}""",
    }

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash", temperature: float = 0.3):
        """Initialize Gemini service with API key and model configuration."""
        genai.configure(api_key=api_key)
        self.model = model
        self.temperature = temperature

    async def generate_note(
        self,
        note_type: NoteType,
        transcript: str,
        metadata: dict,
        custom_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate a single note using Gemini.

        Args:
            note_type: Type of note to generate
            transcript: The session transcript
            metadata: Session metadata (patient_name, patient_dob, doctor_name, etc.)
            custom_prompt: Optional custom prompt to override default

        Returns:
            Generated note content as string
        """
        prompt = custom_prompt or self.DEFAULT_PROMPTS.get(note_type, "")
        if not prompt:
            raise ValueError(f"No prompt found for note type: {note_type}")

        # Format the prompt with metadata
        formatted_prompt = prompt.format(
            transcript=transcript,
            patient_name=metadata.get("patient_name", "Patient"),
            patient_dob=metadata.get("patient_dob", "Unknown"),
            doctor_name=metadata.get("doctor_name", "Doctor"),
            session_type=metadata.get("session_type", "Unknown"),
            session_date=metadata.get("session_date", "Unknown"),
            referred_by=metadata.get("referred_by", ""),
            red_flag=metadata.get("red_flag", False),
            referral_needed=metadata.get("referral_needed", False),
            medication_change=metadata.get("medication_change", False),
        )

        # Run synchronous Gemini call in executor
        loop = asyncio.get_event_loop()

        def _generate():
            model = genai.GenerativeModel(self.model)
            response = model.generate_content(
                formatted_prompt,
                generation_config={"temperature": self.temperature},
            )
            return response.text

        content = await loop.run_in_executor(None, _generate)
        return content

    async def generate_all_notes(
        self,
        note_types: list[NoteType],
        transcript: str,
        metadata: dict,
        prompts: Optional[Dict[NoteType, str]] = None,
    ) -> Dict[NoteType, str]:
        """
        Generate all notes in parallel using asyncio.gather.

        Args:
            note_types: List of note types to generate
            transcript: The session transcript
            metadata: Session metadata
            prompts: Optional custom prompts dictionary

        Returns:
            Dictionary mapping note types to generated content
        """
        tasks = []
        for note_type in note_types:
            custom_prompt = (prompts.get(note_type) if prompts else None)
            task = self.generate_note(note_type, transcript, metadata, custom_prompt)
            tasks.append((note_type, task))

        results = {}
        for note_type, task in tasks:
            try:
                content = await task
                results[note_type] = content
            except Exception as e:
                results[note_type] = f"Error generating note: {str(e)}"

        return results
