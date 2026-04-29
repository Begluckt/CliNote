import asyncio
from datetime import datetime, timedelta
from google.cloud import storage
from config import get_settings


class GCSService:
    """Service for interacting with Google Cloud Storage."""

    def __init__(self, client, bucket_name: str):
        """Initialize with GCS client and bucket name."""
        self.client = client
        self.bucket = client.bucket(bucket_name)

    async def upload_audio(
        self,
        practice_id: str,
        patient_id: str,
        session_id: str,
        file_content: bytes,
        content_type: str,
        extension: str,
    ) -> tuple[str, int]:
        """
        Upload audio file to GCS.

        Args:
            practice_id: Practice identifier
            patient_id: Patient identifier
            session_id: Session identifier
            file_content: Audio file bytes
            content_type: MIME type (e.g., "audio/wav")
            extension: File extension (e.g., "wav")

        Returns:
            Tuple of (gcs_path, file_size_bytes)
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        gcs_path = f"audio/{practice_id}/{patient_id}/{session_id}/{timestamp}.{extension}"

        loop = asyncio.get_event_loop()

        def _upload():
            blob = self.bucket.blob(gcs_path)
            blob.content_type = content_type
            blob.upload_from_string(file_content)
            return len(file_content)

        file_size = await loop.run_in_executor(None, _upload)
        return gcs_path, file_size

    async def generate_signed_url(
        self, gcs_path: str, expiration_hours: int = 1
    ) -> str:
        """
        Generate a signed URL for Speechmatics to fetch audio.

        Args:
            gcs_path: Path within bucket
            expiration_hours: URL expiration time in hours

        Returns:
            Signed URL string
        """
        loop = asyncio.get_event_loop()

        def _generate():
            blob = self.bucket.blob(gcs_path)
            expiration = datetime.utcnow() + timedelta(hours=expiration_hours)
            url = blob.generate_signed_url(
                version="v4",
                expiration=expiration,
                method="GET",
            )
            return url

        signed_url = await loop.run_in_executor(None, _generate)
        return signed_url

    async def upload_docx(
        self, practice_id: str, session_id: str, note_id: str, docx_bytes: bytes
    ) -> str:
        """
        Upload a generated .docx file to GCS.

        Args:
            practice_id: Practice identifier
            session_id: Session identifier
            note_id: Note identifier
            docx_bytes: DOCX file bytes

        Returns:
            GCS path to the uploaded file
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        gcs_path = f"documents/{practice_id}/{session_id}/{note_id}_{timestamp}.docx"

        loop = asyncio.get_event_loop()

        def _upload():
            blob = self.bucket.blob(gcs_path)
            blob.content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            blob.upload_from_string(docx_bytes)

        await loop.run_in_executor(None, _upload)
        return gcs_path

    async def delete_file(self, gcs_path: str) -> None:
        """
        Delete a file from GCS.

        Args:
            gcs_path: Path within bucket
        """
        loop = asyncio.get_event_loop()

        def _delete():
            blob = self.bucket.blob(gcs_path)
            blob.delete()

        await loop.run_in_executor(None, _delete)
