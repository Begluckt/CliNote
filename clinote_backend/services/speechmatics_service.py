import httpx
import json
from typing import Optional
from config import get_settings


class SpeechmaticsService:
    """Service for interacting with Speechmatics transcription API."""

    def __init__(self, api_key: str, base_url: str):
        """Initialize with API key and base URL."""
        self.api_key = api_key
        self.base_url = base_url

    async def submit_job(
        self, audio_url: str, language: str, notification_url: str, webhook_secret: str
    ) -> str:
        """
        Submit a batch transcription job to Speechmatics.

        Args:
            audio_url: Public URL of audio file (signed URL from GCS)
            language: Language code (e.g., "en")
            notification_url: Webhook URL for job completion notification
            webhook_secret: Secret header value for webhook validation

        Returns:
            Job ID from Speechmatics
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "fetch_data": {"url": audio_url},
            "transcription_config": {
                "language": language,
                "diarization": "speaker",
                "speaker_diarization_config": {"max_speakers": 2},
            },
            "notification_config": [
                {
                    "url": notification_url,
                    "auth_headers": [
                        {
                            "header_name": "X-Webhook-Secret",
                            "header_value": webhook_secret,
                        }
                    ],
                }
            ],
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/jobs", json=payload, headers=headers
            )
            response.raise_for_status()
            data = response.json()
            return data["id"]

    async def get_transcript(self, job_id: str) -> dict:
        """
        Get the completed transcript from a job.

        Returns:
            Dictionary with 'full_text' and 'segments' keys
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/jobs/{job_id}/transcript",
                headers=headers,
                params={"format": "json"},
            )
            response.raise_for_status()
            data = response.json()

            # Extract full text from segments
            segments = data.get("results", [])
            full_text = " ".join(
                word["word"]
                for segment in segments
                for word in segment.get("words", [])
                if word.get("word")
            )

            return {
                "full_text": full_text,
                "segments": segments,
                "job_id": job_id,
            }

    async def cancel_job(self, job_id: str) -> None:
        """Cancel a transcription job."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
        }

        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/jobs/{job_id}",
                headers=headers,
            )
            response.raise_for_status()
