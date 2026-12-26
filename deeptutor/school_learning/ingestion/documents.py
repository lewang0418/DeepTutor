"""Decode accepted uploads in a bounded worker. Never expose a whole PDF to a student."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
from typing import Any
from uuid import uuid4

from PIL import Image, ImageFilter, ImageOps

from deeptutor.school_learning.contracts.textbooks import (
    Box,
    SchoolPageContent,
    SchoolPageIssue,
    SchoolRegion,
)

FULL: Box = (0, 0, 1000, 1000)
MAX_PIXELS = 32_000_000
MAX_PDF_PAGES = 400
MAX_RENDER_BYTES = 500 * 1024 * 1024
_UNCERTAIN_FRACTION = re.compile(r"\d\s*[/⁄]\s*(?:[?□�_…]|$|0\b)", re.MULTILINE)


@dataclass(frozen=True)
class RenderedPage:
    locator: int
    image_key: str
    checksum: str
    content: SchoolPageContent


def uncertain_fraction(text: str) -> bool:
    return _UNCERTAIN_FRACTION.search(text) is not None


def _photo_issues(image: Image.Image) -> list[SchoolPageIssue]:
    # Heuristics draw attention to a candidate. They never certify legibility.
    mono = image.convert("L")
    mono.thumbnail((1000, 1000))
    w, h = mono.size
    issues: list[SchoolPageIssue] = []
    edges = mono.filter(ImageFilter.FIND_EDGES).crop((1, 1, w - 1, h - 1))
    if sum(edges.histogram()[60:]) < edges.width * edges.height * 0.00045:
        issues.append(SchoolPageIssue(code="blur", box=FULL))
    strips: tuple[tuple[tuple[int, int, int, int], Box], ...] = (
        ((0, 0, w, 2), (0, 0, 1000, 100)),
        ((0, 0, 2, h), (0, 0, 100, 1000)),
        ((w - 2, 0, w, h), (900, 0, 1000, 1000)),
        ((0, h - 2, w, h), (0, 900, 1000, 1000)),
    )
    for strip, box in strips:
        if any(mono.crop(strip).histogram()[:100]):
            issues.append(SchoolPageIssue(code="crop", box=box))
    return issues


def _candidate(
    text: str,
    issues: list[SchoolPageIssue],
    *,
    visual: bool = False,
) -> SchoolPageContent:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    # Only a standalone reference at a page edge can suggest a printed number.
    printed = None
    if lines:
        for line in (lines[-1], lines[0]):
            match = re.fullmatch(r"(?:sivu\s+|s\.\s*)?([1-9]\d{0,3})", line, re.I)
            if match:
                printed = int(match[1])
                break
    if not text.strip():
        issues.append(SchoolPageIssue(code="recognition_needed", box=FULL))
    if printed is None:
        issues.append(SchoolPageIssue(code="printed", box=(0, 850, 1000, 1000)))
    if uncertain_fraction(text):
        issues.append(SchoolPageIssue(code="denominator", box=FULL))
    if len(text) > 12000 or "�" in text:
        issues.append(SchoolPageIssue(code="uncertain", box=FULL))
    chapter = next(
        (line for line in lines if re.match(r"^(?:luku|jakso|kappale)\b", line, re.I)), ""
    )
    section = next((line for line in lines if re.match(r"^(?:\d+\.\d+\s|osio\b)", line, re.I)), "")
    exercises = [line for line in lines if re.match(r"^(?:tehtäv\w*|\d+[.)]\s)", line, re.I)]
    cues = [line for line in lines if re.search(r"\b(?:kuva|kuvio|taulukko|kaavio)\b", line, re.I)]
    if visual and not cues:
        cues = ["Kuva tai piirros"]
    return SchoolPageContent(
        printed=printed,
        chapter=chapter[:120],
        issues=issues,
        regions=[SchoolRegion(section=section[:120], text=text[:12000], concepts=[], box=FULL)],
        exercises="\n".join(exercises)[:2000],
        visuals="\n".join(cues)[:2000],
    )


def _save(
    image: Image.Image, directory: Path, locator: int, content: SchoolPageContent
) -> RenderedPage:
    key = uuid4().hex
    path = directory / key
    image.info.clear()
    with path.open("xb") as file:
        path.chmod(0o600)
        image.save(file, format="PNG")
    return RenderedPage(locator, key, hashlib.sha256(path.read_bytes()).hexdigest(), content)


def _photo(path: Path, directory: Path) -> RenderedPage:
    with Image.open(path, formats=("JPEG", "PNG", "WEBP")) as source:
        if (
            min(source.size) < 16
            or source.width * source.height > MAX_PIXELS
            or getattr(source, "is_animated", False)
        ):
            raise ValueError("Unsupported dimensions")
        source.verify()
    with Image.open(path, formats=("JPEG", "PNG", "WEBP")) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    return _save(image, directory, 1, _candidate("", _photo_issues(image)))


def _geometry(drawings: list[dict[str, Any]]) -> list[str]:
    """Describe only complete partitions of small, axis-aligned PDF rectangles."""
    paths = [item for path in drawings[:500] for item in path["items"][:32]]
    rectangles = [item[1] for item in paths if item[0] == "re"]
    lines = [(item[1], item[2]) for item in paths if item[0] == "l"]
    cues = []
    for rect in rectangles[:40]:
        if rect.width < 10 or rect.height < 10:
            continue
        cols = {rect.x0, rect.x1}
        rows = {rect.y0, rect.y1}
        for a, b in lines:
            if a.x == b.x and rect.x0 < a.x < rect.x1 and {a.y, b.y} == {rect.y0, rect.y1}:
                cols.add(a.x)
            if a.y == b.y and rect.y0 < a.y < rect.y1 and {a.x, b.x} == {rect.x0, rect.x1}:
                rows.add(a.y)
        if len(cols) > 2 and len(rows) > 2:
            cues.append(f"Ruudukko {len(rows) - 1} × {len(cols) - 1}")
        elif len(cols) > 2 or len(rows) > 2:
            marks = sorted(cols if len(cols) > 2 else rows)
            widths = [right - left for left, right in zip(marks, marks[1:])]
            parts = "yhtä suurta osaa" if max(widths) - min(widths) < 0.05 else "osaa"
            cues.append(f"Suorakulmio, {len(widths)} {parts}")
    return cues


def _pdf(path: Path, directory: Path) -> list[RenderedPage]:
    import pymupdf

    pages: list[RenderedPage] = []
    byte_count = 0
    with pymupdf.open(path) as doc:
        if (
            not doc.is_pdf
            or doc.needs_pass
            or doc.is_repaired
            or not 1 <= doc.page_count <= MAX_PDF_PAGES
        ):
            raise ValueError("Unsupported PDF")
        for locator, page in enumerate(doc, 1):
            rect = page.rect
            if min(rect.width, rect.height) < 10 or max(rect.width, rect.height) > 6000:
                raise ValueError("Unsupported PDF dimensions")
            scale = min(3.0, 2200 / max(rect.width, rect.height))
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csRGB, alpha=False
            )
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            text = page.get_text("text", sort=True)
            drawings = page.get_drawings()
            content = _candidate(
                text,
                _photo_issues(image) if not text.strip() else [],
                visual=bool(page.get_images() or drawings),
            )
            if geometry := _geometry(drawings):
                content.visuals = "\n".join([content.visuals, *geometry])[:2000]
            rendered = _save(image, directory, locator, content)
            byte_count += (directory / rendered.image_key).stat().st_size
            if byte_count > MAX_RENDER_BYTES:
                raise ValueError("Render budget exceeded")
            pages.append(rendered)
    return pages


def render(path: Path, file_type: str, directory: Path) -> list[RenderedPage]:
    """Only invoked with server-generated paths and an isolated staging directory."""
    try:
        if file_type == "image":
            return [_photo(path, directory)]
        if file_type == "pdf":
            return _pdf(path, directory)
    except (OSError, RuntimeError, Image.DecompressionBombError, SyntaxError) as exc:
        raise ValueError("Unusable source") from exc
    raise ValueError("Unsupported document")
