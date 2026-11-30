
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)


def export_chat_to_pdf(chat_history):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]

    message_style = ParagraphStyle(
        "Message",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        spaceAfter=12
    )

    story = []

    story.append(Paragraph("DocuMind AI - Chat History", title_style))
    story.append(Spacer(1, 20))

    for message in chat_history:

        role = message.get("role", "unknown").capitalize()
        content = message.get("content", "")

        safe_content = escape(str(content))
        safe_content = safe_content.replace("\n", "<br/>")

        story.append(
            Paragraph(f"<b>{role}:</b>", message_style)
        )

        story.append(
            Paragraph(safe_content, message_style)
        )

        story.append(Spacer(1, 8))

    pdf.build(story)

    buffer.seek(0)

    return buffer.getvalue()
