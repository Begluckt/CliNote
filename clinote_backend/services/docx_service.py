import io
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


class DocxService:
    """Service for generating .docx documents."""

    @staticmethod
    def generate_letter(
        content: str,
        practice_name: str,
        practice_address: str,
        doctor_name: str,
        patient_name: str,
        date: str,
    ) -> bytes:
        """
        Generate a professional .docx letter with practice letterhead.

        Args:
            content: Main letter content
            practice_name: Name of the practice
            practice_address: Full address of practice
            doctor_name: Name of the doctor
            patient_name: Name of the patient
            date: Date of the letter

        Returns:
            DOCX file as bytes
        """
        doc = Document()

        # Set up document margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)

        # Practice letterhead
        letterhead = doc.add_paragraph()
        letterhead.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = letterhead.add_run(practice_name)
        run.font.size = Pt(14)
        run.font.bold = True

        address_para = doc.add_paragraph(practice_address)
        address_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        address_para.runs[0].font.size = Pt(10)

        doc.add_paragraph()  # Space

        # Letter metadata
        date_para = doc.add_paragraph(f"Date: {date}")
        date_para.runs[0].font.size = Pt(11)

        doc.add_paragraph()

        # Recipient
        recipient = doc.add_paragraph(f"To: {patient_name}")
        recipient.runs[0].font.size = Pt(11)

        doc.add_paragraph()

        # Body
        body_para = doc.add_paragraph(content)
        body_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in body_para.runs:
            run.font.size = Pt(11)

        doc.add_paragraph()

        # Signature block
        sig_name = doc.add_paragraph(doctor_name)
        sig_name.runs[0].font.size = Pt(11)
        sig_name.runs[0].font.bold = True

        # Convert to bytes
        output = io.BytesIO()
        doc.save(output)
        output.seek(0)
        return output.getvalue()
