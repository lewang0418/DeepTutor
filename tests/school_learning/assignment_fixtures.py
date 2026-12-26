"""Approved synthetic rectangles with distinctly coloured, adjacent sections."""

from io import BytesIO

from PIL import Image, ImageDraw

from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.contracts.textbooks import (
    SchoolBatchItem,
    SchoolBookInput,
    SchoolPageContent,
    SchoolPageEdit,
    SchoolRegion,
)
from deeptutor.school_learning.ingestion import documents
from deeptutor.school_learning.jobs import imports
from deeptutor.school_learning.storage import database

GOAL = "Osaan verrata yksikkömurtolukuja ja perustella vastaukseni."
OTHER = "Osaan selittää, miksi kaksi neljäsosaa on yhtä paljon kuin yksi puolikas."


def plan(start=42, end=43, mode="strict"):
    return {
        "selection": {"ranges": [{"start": start, "end": end}]},
        "goals": [{"goal": GOAL, "concept": "unit_comparison"}],
        "target": 3,
        "recall_days": 2,
        "deadline": "2027-01-08",
        "english": True,
        "policy": {
            "allowance_seconds": 900,
            "mode": mode,
            "extension_seconds": 300 if mode == "limited" else 0,
        },
    }


def two_sections(printed):
    image = Image.new("RGB", (300, 400), "red")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 200, 299, 399), fill="blue")
    draw.text((34, 20), f"Sivu {printed} 1/3 vai 1/4?", fill="white")
    draw.text((34, 220), f"Salainen osa {printed}", fill="white")
    content = BytesIO()
    image.save(content, format="PNG")
    content.seek(0)
    return content


def material(h, monkeypatch, *, learner="emma", start=42, end=49, pending=None):
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda _, *args, **kwargs: documents.render(*args)
    )
    parent = h.ids["alex"]
    with database.transaction() as db:
        book = books.create(
            db,
            parent,
            SchoolBookInput(
                title="Matematiikka 4", grade=4, subject="mathematics", student_id=h.ids[learner]
            ),
        )
    for number in range(start, end + 1):
        item = SchoolBatchItem(
            batch_id="lesson", item_id="item" + str(number), position=number - start
        )
        job = books.upload(parent, book.book_id, item, two_sections(number))
        imports.run_import(job.import_id)
        with database.transaction() as db:
            page = books.review(db, parent, book.book_id).pages[-1]
            content = SchoolPageContent(
                printed=number,
                chapter="Luku 3" if number <= 45 else "Luku 4",
                regions=[
                    SchoolRegion(
                        section="Vertailu",
                        text=f"1/3 vai 1/4? Sivu {number}",
                        box=(0, 0, 1000, 500),
                        concepts=["unit_comparison"],
                    ),
                    SchoolRegion(
                        section="Samanarvoiset",
                        text=f"Salainen osa {number}",
                        box=(0, 500, 1000, 1000),
                        concepts=["equivalence"],
                    ),
                ],
                visuals=f"Salainen kuvateksti {number}",
                exercises=f"Salainen osa {number}",
                issues=[],
            )
            page = books.edit(
                db, parent, page.page_id, SchoolPageEdit(revision=page.revision, content=content)
            )
            if number != pending:
                books.verify(db, parent, page.page_id, page.revision)
    with database.transaction() as db:
        return books.review(db, parent, book.book_id)


def top(page):
    return {"page_id": page.page_id, "index": 0, "revision": page.revision}
