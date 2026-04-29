import aiosmtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders


class EmailService:
    """Service for sending emails with attachments via SMTP."""

    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_user: str,
        smtp_password: str,
        from_email: str,
    ):
        """Initialize SMTP configuration."""
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email

    async def send_with_attachment(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        body_text: str,
        attachment_bytes: bytes,
        attachment_filename: str,
    ) -> None:
        """
        Send an email with a file attachment via SMTP STARTTLS.

        Args:
            to_email: Recipient email address
            to_name: Recipient name
            subject: Email subject
            body_text: Email body text
            attachment_bytes: File bytes to attach
            attachment_filename: Filename for the attachment
        """
        # Create message
        msg = MIMEMultipart()
        msg["From"] = self.from_email
        msg["To"] = f"{to_name} <{to_email}>"
        msg["Subject"] = subject

        # Add body
        msg.attach(MIMEText(body_text, "plain"))

        # Add attachment
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment_bytes)
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename= {attachment_filename}",
        )
        msg.attach(part)

        # Send via SMTP
        async with aiosmtplib.SMTP(hostname=self.smtp_host, port=self.smtp_port) as smtp:
            await smtp.login(self.smtp_user, self.smtp_password)
            await smtp.send_message(msg)
