"""Require exact first extraction of each generated reference and its visual structure."""

from deeptutor.school_learning.ingestion.documents import render
from tests.school_learning.pilot_material import PAGES, school_pdf


def test_frozen_finnish_pdf_key_and_offsets(tmp_path):
    source = tmp_path / "matematiikka.pdf"
    source.write_bytes(school_pdf())
    rendered = render(source, "pdf", tmp_path)
    assert len(rendered) == 24
    assert len(set(page.checksum for page in rendered)) == 24
    for page, key in zip(rendered[4:], PAGES, strict=True):
        result = page.content
        assert page.locator == key.printed - 37
        assert not result.issues
        assert result.printed == key.printed
        assert result.chapter == "Luku 4. Murtoluvut"
        assert result.regions[0].section == key.section
        assert key.instruction in result.exercises
        assert key.visual in result.visuals
        assert "Kokonaiset ovat yhtä suuria." in result.regions[0].text
        assert "mitä nimittäjä" in result.regions[0].text
