"""Document parsing for multiple file formats."""

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader
from docx import Document as DocxDocument
from openpyxl import load_workbook
from pptx import Presentation


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".xls", ".pptx", ".txt", ".md"}


@dataclass
class ParsedSegment:
    text: str
    page_number: int | None = None
    label: str | None = None


def parse_document(file_path: str, file_type: str) -> list[ParsedSegment]:
    ext = file_type.lower()
    if not ext.startswith("."):
        ext = f".{ext}"

    parsers = {
        ".pdf": _parse_pdf,
        ".docx": _parse_docx,
        ".xlsx": _parse_xlsx,
        ".xls": _parse_xlsx,
        ".pptx": _parse_pptx,
        ".txt": _parse_text,
        ".md": _parse_text,
    }

    parser = parsers.get(ext)
    if not parser:
        raise ValueError(f"Unsupported file type: {ext}")

    return parser(file_path)


def _parse_pdf(file_path: str) -> list[ParsedSegment]:
    reader = PdfReader(file_path)
    segments: list[ParsedSegment] = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            segments.append(ParsedSegment(text=f"[Page {i}]\n{text}", page_number=i))
    return segments


def _parse_docx(file_path: str) -> list[ParsedSegment]:
    doc = DocxDocument(file_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    if not paragraphs:
        return []
    return [ParsedSegment(text="\n".join(paragraphs), page_number=None)]


def _parse_xlsx(file_path: str) -> list[ParsedSegment]:
    wb = load_workbook(file_path, read_only=True, data_only=True)
    segments: list[ParsedSegment] = []
    for sheet in wb.worksheets:
        rows: list[str] = []
        for row in sheet.iter_rows(values_only=True):
            cells = [str(c).strip() for c in row if c is not None and str(c).strip()]
            if cells:
                rows.append(" | ".join(cells))
        if rows:
            segments.append(
                ParsedSegment(
                    text=f"[Sheet: {sheet.title}]\n" + "\n".join(rows),
                    page_number=None,
                    label=sheet.title,
                )
            )
    wb.close()
    return segments


def _parse_pptx(file_path: str) -> list[ParsedSegment]:
    prs = Presentation(file_path)
    segments: list[ParsedSegment] = []
    for i, slide in enumerate(prs.slides, start=1):
        texts: list[str] = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                texts.append(shape.text.strip())
        if texts:
            segments.append(ParsedSegment(text=f"[Slide {i}]\n" + "\n".join(texts), page_number=i))
    return segments


def _parse_text(file_path: str) -> list[ParsedSegment]:
    content = Path(file_path).read_text(encoding="utf-8", errors="ignore")
    if not content.strip():
        return []
    return [ParsedSegment(text=content, page_number=None)]


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()
