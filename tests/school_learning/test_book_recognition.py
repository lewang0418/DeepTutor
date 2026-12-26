"""Real, local parsers over generated files. No provider or household data."""

from io import BytesIO

from PIL import Image, ImageDraw, ImageFilter
import pymupdf
import pytest

from deeptutor.school_learning.ingestion import documents


def photograph(color="white", *, blur=False, crop=False):
    image = Image.new("RGB", (580, 820), color)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0 if crop else 80, 90, 300, 180), outline="navy", width=4)
    draw.line((190, 90, 190, 180), fill="red", width=3)
    draw.text((40, 250), "Tehtävä 1. Kumpi on suurempi, 1/3 vai 1/4?", fill="black", font_size=20)
    if blur:
        image = image.filter(ImageFilter.GaussianBlur(radius=12))
    buffer = BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.parametrize("shade, cropped", [(99, True), (100, False)])
def test_crop_warning_uses_dark_pixels_on_the_edge(shade, cropped):
    image = Image.new("L", (200, 300), 255)
    image.putpixel((0, 130), shade)
    image.putpixel((100, 150), 0)
    boxes = [issue.box for issue in documents._photo_issues(image) if issue.code == "crop"]
    assert boxes == ([(0, 0, 100, 1000)] if cropped else [])


def fixture_pdf(printed=42):
    with pymupdf.open() as pdf:
        for index in range(4):
            pdf.new_page().insert_text((20, 200), f"Johdanto {index}")
        page = pdf.new_page()
        page.insert_text((20, 80), "Luku 3 Murtoluvut")
        page.insert_text((20, 120), "3.1 Vertailu")
        page.insert_text((20, 160), "Tehtävä 1. Kumpi on suurempi, 1/3 vai 1/4?")
        page.insert_text((20, 200), "Väritä ½ laatikosta.")
        page.draw_rect((20, 210, 220, 270))
        page.draw_line((120, 210), (120, 270))
        page.insert_text((290, 810), str(printed))
        page = pdf.new_page()
        page.insert_image(page.rect, stream=photograph())
        return pdf.tobytes()


def test_pdf_locators_and_finnish_text(tmp_path):
    path = tmp_path / "source"
    path.write_bytes(fixture_pdf())
    rendered = documents.render(path, "pdf", tmp_path)
    assert len(rendered) == 6
    fifth = rendered[4]
    assert fifth.locator == 5
    assert fifth.content.printed == 42
    assert fifth.content.chapter == "Luku 3 Murtoluvut"
    assert fifth.content.regions[0].section == "3.1 Vertailu"
    assert "Väritä ½" in fifth.content.regions[0].text
    assert "1/3 vai 1/4" in fifth.content.exercises
    assert fifth.content.visuals
    assert rendered[0].content.printed is None
    scan = rendered[-1]
    assert not scan.content.regions[0].text
    assert "recognition_needed" in [issue.code for issue in scan.content.issues]
    for output in (fifth, scan):
        with Image.open(tmp_path / output.image_key) as image:
            assert image.height > 1000
            assert image.format == "PNG"
            assert image.getextrema()[0][0] < 100


def test_readable_parent_image_and_flagged_regions(tmp_path):
    source = tmp_path / "input"
    for options, issue in [
        ({}, "recognition_needed"),
        ({"blur": True}, "blur"),
        ({"crop": True}, "crop"),
    ]:
        source.write_bytes(photograph(**options))
        page = documents.render(source, "image", tmp_path)[0]
        assert page.locator == 1
        assert any(it.code == issue and len(it.box) == 4 for it in page.content.issues)
        assert page.content.printed is None
        with Image.open(tmp_path / page.image_key) as actual:
            assert actual.size == (580, 820)
            assert not actual.getexif()


@pytest.mark.parametrize(
    "kind,value",
    [
        ("image", b"bad"),
        ("image", b"<svg></svg>"),
        ("image", b"%PDF-1.7"),
        ("pdf", b"not a document"),
        ("pdf", b"%PDF-1.7\ntruncated"),
    ],
)
def test_bad_files_have_no_usable_output(tmp_path, kind, value):
    path = tmp_path / "source"
    path.write_bytes(value)
    with pytest.raises(ValueError):
        documents.render(path, kind, tmp_path)
    assert list(tmp_path.iterdir()) == [path]


def test_password_protected_and_oversized_pdf(tmp_path):
    path = tmp_path / "source"
    with pymupdf.open() as pdf:
        pdf.new_page()
        path.write_bytes(
            pdf.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="sample", owner_pw="sample")
        )
    with pytest.raises(ValueError):
        documents.render(path, "pdf", tmp_path)
    with pymupdf.open() as pdf:
        pdf.new_page(width=24000, height=16000)
        path.write_bytes(pdf.tobytes())
    with pytest.raises(ValueError):
        documents.render(path, "pdf", tmp_path)


def test_missing_denominator_and_printed_number_never_inferred_from_position(tmp_path):
    path = tmp_path / "source"
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((20, 180), "Tehtävä 1. 1/? vai 1/3")
        path.write_bytes(pdf.tobytes())
    page = documents.render(path, "pdf", tmp_path)[0]
    assert {issue.code for issue in page.content.issues} >= {"printed", "denominator"}


def test_structured_diagrams_and_grid_cues_from_finnish_pdf(tmp_path):
    path = tmp_path / "source"
    path.write_bytes(fixture_pdf())
    content = documents.render(path, "pdf", tmp_path)[4].content
    assert "2 yhtä suurta" in content.visuals
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((20, 80), "Taulukko. Väritä neljännes.")
        page.draw_rect((20, 110, 220, 210))
        page.draw_line((120, 110), (120, 210))
        page.draw_line((20, 160), (220, 160))
        page.insert_text((20, 790), "43")
        path.write_bytes(pdf.tobytes())
    content = documents.render(path, "pdf", tmp_path)[0].content
    assert content.printed == 43 and "2 × 2" in content.visuals
