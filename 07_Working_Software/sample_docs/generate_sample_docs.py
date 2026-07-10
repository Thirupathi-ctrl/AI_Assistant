from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document as DocxDocument
from openpyxl import Workbook
from pptx import Presentation
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


BASE_DIR = Path(__file__).resolve().parent


def _write_txt(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def create_txt() -> Path:
    path = BASE_DIR / "Sample_Incident_Report.txt"
    _write_txt(
        path,
        "\n".join(
            [
                "INCIDENT REPORT",
                f"Date: {date.today().isoformat()}",
                "System: Knowledge Discovery Platform",
                "Severity: Medium",
                "",
                "Summary:",
                "- Users reported slow upload processing between 10:00–11:00.",
                "",
                "Observations:",
                "- Uploads > 20MB took 2–3 minutes to index.",
                "- After indexing, Q&A responses were normal.",
                "",
                "Temporary Mitigation:",
                "- Recommend uploading smaller files first for testing.",
                "",
                "Notes for testing RAG:",
                "- The platform stores documents per user.",
                "- Answers should include citations to uploaded documents.",
            ]
        )
        + "\n",
    )
    return path


def create_pdf() -> Path:
    path = BASE_DIR / "Sample_IT_Policy.pdf"
    c = canvas.Canvas(str(path), pagesize=LETTER)
    width, height = LETTER
    left = 0.8 * inch
    top = height - 0.9 * inch
    line_h = 14

    lines = [
        "INFORMATION SECURITY POLICY (SAMPLE)",
        f"Effective date: {date.today().isoformat()}",
        "",
        "1. Access Control",
        "- All employee accounts MUST use Multi-Factor Authentication (MFA).",
        "- Temporary contractor accounts MAY be exempt from MFA for up to 14 days (exception).",
        "",
        "2. Data Retention",
        "- Customer support chat transcripts are retained for 12 months.",
        "- Security audit logs are retained for 24 months.",
        "",
        "3. Incident Response",
        "- High severity incidents must be acknowledged within 15 minutes.",
        "- A post-incident review must be completed within 5 business days.",
        "",
        "Appendix A — Definitions",
        "- MFA: Multi-Factor Authentication",
        "- Audit log: Security-relevant system event record",
        "",
        "Testing notes:",
        "- This PDF intentionally contains a potential conflict about MFA exemptions.",
        "- Ask: 'Are contractors required to use MFA?' and verify citations.",
    ]

    y = top
    c.setFont("Helvetica-Bold", 14)
    c.drawString(left, y, lines[0])
    y -= 1.2 * line_h

    c.setFont("Helvetica", 11)
    for line in lines[1:]:
        if y < 0.9 * inch:
            c.showPage()
            y = top
            c.setFont("Helvetica", 11)
        c.drawString(left, y, line)
        y -= line_h

    c.showPage()
    c.save()
    return path


def create_docx() -> Path:
    path = BASE_DIR / "Sample_Project_Charter.docx"
    doc = DocxDocument()
    doc.add_heading("Project Charter (Sample)", level=1)
    doc.add_paragraph(f"Date: {date.today().isoformat()}")
    doc.add_paragraph("Program: AI Knowledge Discovery & Decision Assistant")

    doc.add_heading("Objectives", level=2)
    doc.add_paragraph("1. Enable users to upload enterprise documents and query them with citations.")
    doc.add_paragraph("2. Provide conflict detection and executive summaries for decision support.")

    doc.add_heading("Scope", level=2)
    doc.add_paragraph("- In scope: document upload, indexing, RAG Q&A, analysis workflows.")
    doc.add_paragraph("- Out of scope: external user provisioning, SSO integration, production hardening.")

    doc.add_heading("Key Requirements", level=2)
    doc.add_paragraph("- The system shall isolate documents per user account.")
    doc.add_paragraph("- The system shall return answers with references to source documents.")
    doc.add_paragraph("- Indexing shall complete within 2 minutes for a 10-page PDF under normal load.")

    doc.add_heading("Risks", level=2)
    doc.add_paragraph("- Large documents may increase indexing time.")
    doc.add_paragraph("- Model/gateway rate limits can delay embedding calls.")

    doc.add_heading("Testing Questions", level=2)
    doc.add_paragraph('Q1: "What is the main objective of the program?"')
    doc.add_paragraph('Q2: "What is out of scope?"')

    doc.save(str(path))
    return path


def create_xlsx() -> Path:
    path = BASE_DIR / "Sample_Risk_Register.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Risk Register"

    ws.append(["Risk ID", "Risk", "Impact", "Likelihood", "Owner", "Mitigation"])
    ws.append(["R-001", "API rate limiting", "High", "Medium", "Platform Team", "Backoff + request batching"])
    ws.append(["R-002", "Slow indexing for large files", "Medium", "Medium", "Data Team", "Chunk tuning + async indexing"])
    ws.append(["R-003", "Incorrect citations", "High", "Low", "AI Team", "Improve prompt + retrieval filters"])

    ws2 = wb.create_sheet("Decisions")
    ws2.append(["Decision ID", "Decision", "Rationale", "Date"])
    ws2.append(["D-001", "Use ChromaDB persistent client", "Simple local persistence", date.today().isoformat()])
    ws2.append(["D-002", "Use cookie session auth", "Simple browser integration", date.today().isoformat()])

    wb.save(str(path))
    return path


def create_pptx() -> Path:
    path = BASE_DIR / "Sample_Quarterly_Briefing.pptx"
    prs = Presentation()

    # Title slide
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Quarterly Knowledge Briefing (Sample)"
    slide.placeholders[1].text = f"Prepared: {date.today().isoformat()}"

    # Agenda slide
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Agenda"
    tf = slide.shapes.placeholders[1].text_frame
    tf.clear()
    for item in [
        "Document ingestion and indexing status",
        "Key insights and themes",
        "Conflicts and policy gaps",
        "Recommendations",
    ]:
        p = tf.add_paragraph()
        p.text = item
        p.level = 0

    # Conflicts slide (intentionally contradicts PDF)
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Policy Highlights"
    tf = slide.shapes.placeholders[1].text_frame
    tf.clear()
    bullets = [
        "Contractors MUST use MFA from day 1 (no exceptions).",
        "Audit logs retained for 24 months.",
        "Incident acknowledgement target: 15 minutes.",
        "Testing note: This slide intentionally conflicts with the sample PDF on contractor MFA.",
    ]
    for item in bullets:
        p = tf.add_paragraph()
        p.text = item
        p.level = 0

    prs.save(str(path))
    return path


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)

    created = [
        create_pdf(),
        create_docx(),
        create_xlsx(),
        create_pptx(),
        create_txt(),
    ]

    readme = BASE_DIR / "README_TESTING.md"
    _write_txt(
        readme,
        "\n".join(
            [
                "# Sample Documents for Testing",
                "",
                "These files are designed to test the app end-to-end (upload → indexing → RAG Q&A → analysis).",
                "",
                "## Included Files",
                *[f"- `{p.name}`" for p in created],
                "",
                "## Suggested Test Prompts",
                "",
                "- Q&A",
                '  - "What is the retention period for security audit logs?"',
                '  - "Are contractors required to use MFA? Summarize and cite sources."',
                '  - "What are the project objectives and what is out of scope?"',
                "",
                "- Conflict Detection",
                "  - Run conflict analysis and look for a conflict around contractor MFA requirements.",
                "",
                "## Notes",
                "",
                "- The PPTX and PDF intentionally contain contradictory statements about contractor MFA to validate conflict detection.",
                "",
            ]
        )
        + "\n",
    )

    print("Created sample documents:")
    for p in created + [readme]:
        print(f"- {p}")


if __name__ == "__main__":
    main()

