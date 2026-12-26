"""Original synthetic Finnish examples for parser regression and local browser trials."""

from dataclasses import dataclass

import pymupdf


@dataclass(frozen=True)
class PageKey:
    printed: int
    left: int
    right: int
    rows: int = 1

    @property
    def instruction(self) -> str:
        return f"Tehtävä {self.printed - 41}. Kumpi on suurempi, 1/{self.left} vai 1/{self.right}? Perustele."

    @property
    def section(self) -> str:
        return f"Osio {self.printed - 41}. Yksikkömurtolukujen vertailu"

    @property
    def visual(self) -> str:
        return (
            f"Ruudukko {self.rows} × {self.left}"
            if self.rows > 1
            else f"Suorakulmio, {self.left} yhtä suurta osaa"
        )


# Fix the key before rendering. These pages are not a physical textbook sample.
PAGES = (
    PageKey(42, 2, 4),
    PageKey(43, 3, 2),
    PageKey(44, 4, 5, 2),
    PageKey(45, 5, 3),
    PageKey(46, 6, 2),
    PageKey(47, 2, 3, 3),
    PageKey(48, 4, 6),
    PageKey(49, 3, 5),
    PageKey(50, 5, 6, 2),
    PageKey(51, 6, 5),
    PageKey(52, 2, 5),
    PageKey(53, 3, 4, 2),
    PageKey(54, 4, 2),
    PageKey(55, 5, 4),
    PageKey(56, 6, 4, 3),
    PageKey(57, 2, 6),
    PageKey(58, 3, 6),
    PageKey(59, 4, 3, 3),
    PageKey(60, 5, 2),
    PageKey(61, 6, 3),
)


def school_pdf(keys: tuple[PageKey, ...] = PAGES, *, front_matter: bool = True) -> bytes:
    with pymupdf.open() as pdf:
        if front_matter:
            for title in ("Matematiikka 4", "Harjoituskirja", "Sisällys", "Ohjeita"):
                cover = pdf.new_page(width=400, height=520)
                cover.insert_text((32, 68), title, fontsize=18)
        for key in keys:
            page = pdf.new_page(width=400, height=520)
            page.insert_text((32, 50), "Luku 4. Murtoluvut", fontsize=18)
            page.insert_text((32, 78), key.section, fontsize=13)
            page.insert_text((32, 132), key.instruction, fontsize=12)
            page.insert_text((32, 159), "Kokonaiset ovat yhtä suuria.", fontsize=12)
            prompt = (
                "Taulukko. Väritä ensimmäinen sarake." if key.rows > 1 else "Kuva. Väritä yksi osa."
            )
            page.insert_text((32, 205), prompt, fontsize=12)
            page.draw_rect((32, 225, 332, 315))
            for col in range(1, key.left):
                x = 32 + 300 * col / key.left
                page.draw_line((x, 225), (x, 315))
            for row in range(1, key.rows):
                y = 225 + 90 * row / key.rows
                page.draw_line((32, y), (332, y))
            page.insert_text((32, 360), "Selitä, mitä nimittäjä kertoo osan koosta.", fontsize=12)
            page.insert_text((192, 490), str(key.printed), fontsize=12)
        return pdf.tobytes(no_new_id=True, deflate=True)
