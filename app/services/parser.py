import io
import re
from app.schemas import Clause


_SECTION_RE = re.compile(r"(?m)^(\d+(?:\.\d+)*)\s+([A-Za-z][^\n]{0,120})\n")


def _extract_txt(payload: bytes) -> str:
    return payload.decode("utf-8", errors="ignore")


def _extract_docx(payload: bytes) -> str:
    try:
        from docx import Document
    except ImportError as exc:
        raise ValueError("python-docx is required for .docx parsing.") from exc

    document = Document(io.BytesIO(payload))
    return "\n".join(p.text for p in document.paragraphs if p.text.strip())


def _extract_pdf(payload: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ValueError("pypdf is required for .pdf parsing.") from exc

    reader = PdfReader(io.BytesIO(payload))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def extract_text_from_bytes(filename: str, payload: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".txt"):
        return _extract_txt(payload)
    if lower.endswith(".docx"):
        return _extract_docx(payload)
    if lower.endswith(".pdf"):
        return _extract_pdf(payload)
    raise ValueError("Unsupported file type. Allowed: .txt, .docx, .pdf")


def segment_clauses(text: str) -> list[Clause]:
    matches = list(_SECTION_RE.finditer(text))
    if not matches:
        blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
        return [
            Clause(section_number=f"{i+1}", title="Unlabeled Clause", text=block, location_index=i)
            for i, block in enumerate(blocks)
        ]

    clauses: list[Clause] = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        section = m.group(1)
        title = m.group(2).strip()
        clause_text = text[start:end].strip()
        clauses.append(
            Clause(
                section_number=section,
                title=title,
                text=clause_text,
                location_index=i,
            )
        )
    return clauses
