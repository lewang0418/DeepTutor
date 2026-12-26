"""Bounded Finnish fraction exercises with deterministic, server-owned answer keys."""

from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
import re
from typing import Literal
import unicodedata

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..contracts.assignments import Concept
from ..contracts.lessons import LessonAnswer, Level, ProblemKind

_SYMBOLS = {2: "½", 3: "⅓", 4: "¼", 5: "⅕", 6: "⅙", 7: "⅐", 8: "⅛", 9: "⅑", 10: "⅒"}


def unit(denominator: int) -> str:
    return _SYMBOLS.get(denominator, f"1/{denominator}")


def _quantity(text: str) -> Fraction | None:
    canonical = unicodedata.normalize("NFKC", text.strip()).replace("⁄", "/").replace(",", ".")
    if not re.fullmatch(r"[+-]?[0-9]{1,6}(?:\s*/\s*[0-9]{1,6}|\.[0-9]{1,6})?", canonical):
        return None
    try:
        return Fraction("".join(canonical.split()))
    except (ValueError, ZeroDivisionError):
        return None


def quantities_equal(answer: str, expected: str) -> bool | None:
    # The general numeric grader tolerates currency and rounded values (0.33 for 1/3).
    # These exercises ask for an exact quantity.
    left, right = _quantity(answer), _quantity(expected)
    return left == right if left is not None and right is not None else None


Template = Literal[
    "term", "number", "pieces", "strips", "quantity", "loaves", "recipe", "line", "puzzle", "teach"
]


class Problem(BaseModel):
    """Only numeric parameters and a reviewed template cross the generation boundary."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)
    family: Concept
    kind: ProblemKind
    difficulty: Level
    template: Template
    left: int = Field(ge=2, le=12)
    right: int = Field(ge=2, le=12)

    @model_validator(mode="after")
    def compatible(self) -> "Problem":
        if self.left == self.right:
            raise ValueError("Different partitions required")
        if self.family == "equivalence" and self.right % self.left:
            raise ValueError("Whole-number subdivision required")
        if self.template not in _TEMPLATES[self.kind]:
            raise ValueError("Incompatible item type")
        return self

    @property
    def equal(self) -> bool:
        return self.family == "equivalence"

    @property
    def numerators(self) -> tuple[int, int]:
        return 1, self.right // self.left if self.equal else 1

    @property
    def labels(self) -> tuple[str, str]:
        return unit(self.left), f"{self.numerators[1]}/{self.right}" if self.equal else unit(
            self.right
        )

    @property
    def key(self) -> str:
        if self.template == "term":
            return "nimittäjä"
        if self.template == "number":
            return str(self.left)
        if self.template == "loaves":
            return "Ei"
        if self.equal and self.template != "quantity":
            return "Yhtä suuret"
        return f"1/{min(self.left, self.right)}"

    @property
    def options(self) -> list[str]:
        if self.template == "term":
            return ["osoittaja", "nimittäjä"]
        if self.template in {"number", "quantity"}:
            return []
        if self.template == "loaves":
            return ["Kyllä", "Ei"]
        return [*self.labels, "Yhtä suuret"] if self.equal else list(self.labels)

    @property
    def reason_required(self) -> bool:
        # Delayed accuracy is assessed separately from the required teach-back.
        return self.kind not in {"familiar", "recall", "delayed"}

    def needs_reason(self, *, correction: bool) -> bool:
        return self.reason_required or (correction and self.kind in {"familiar", "delayed"})

    @property
    def problem_id(self) -> str:
        # A reordered pair or delayed reuse of the same words earns no new opportunity.
        if self.template == "term":
            return "denominator-name"
        if self.template == "number":
            return f"denominator-{self.left}"
        a, b = sorted((self.left, self.right))
        template = "pieces" if self.template == "quantity" and not self.equal else self.template
        return f"{self.family}-{template}-{a}-{b}"

    @property
    def question(self) -> str:
        return self._render(False)

    @property
    def english(self) -> str:
        return self._render(True)

    def _render(self, english: bool) -> str:
        a, b = self.labels
        if self.template == "term":
            return (
                f"What is the number below the fraction bar in {a} called? Choose the Finnish term."
                if english
                else f"Mikä on murtoluvun {a} viivan alla olevan luvun nimi?"
            )
        if self.template == "number":
            return (
                f"What is the denominator of {a}?"
                if english
                else f"Mikä on murtoluvun {a} nimittäjä?"
            )
        if self.template == "loaves":
            if self.equal:
                return (
                    f"Must {a} of one loaf be as much bread as {b} of another? Explain."
                    if english
                    else f"Onko {a} yhdestä leivästä aina yhtä paljon kuin {b} toisesta leivästä? Perustele."
                )
            return (
                f"Must {a} of one loaf be more bread than {b} of another? Explain."
                if english
                else f"Onko {a} yhdestä leivästä aina enemmän kuin {b} toisesta leivästä? Perustele."
            )
        if self.template == "puzzle":
            small, large = (b, a) if self.left < self.right else (a, b)
            return (
                f"Spot the mistake! “{small} is larger than {large}.” Correct the claim and explain."
                if english
                else f"Etsi virhe! ”{small} on suurempi kuin {large}.” Korjaa väite ja perustele."
            )
        if self.template == "quantity" and self.equal:
            return (
                f"Write {b} as a fraction with numerator 1."
                if english
                else f"Kirjoita {b} murtolukuna, jonka osoittaja on 1."
            )
        contexts = {
            "strips": (
                "Kaksi paperisuikaletta ovat yhtä pitkiä.",
                "Two paper strips have the same length.",
            ),
            "recipe": (
                "Vertaa kahden reseptin vesimääriä litroina.",
                "Compare the amounts of water in two recipes in litres.",
            ),
            "line": (
                "Merkitse luvut samalle lukusuoralle.",
                "Place the numbers on the same number line.",
            ),
            "teach": (
                "Opeta toiselle, miten vertaat osia. Miksi kokonaisen koko vaikuttaa?",
                "Teach someone how to compare the parts. Why does the size of the whole matter?",
            ),
        }
        prefix = contexts.get(self.template, ("", ""))[int(english)]
        if self.equal:
            prompt = (
                f"Compare {a} and {b}. Select the larger or choose equal."
                if english
                else f"Vertaa lukuja {a} ja {b}. Valitse suurempi tai yhtä suuret."
            )
        else:
            prompt = (
                f"Which is larger, {a} or {b}?" if english else f"Kumpi on suurempi, {a} vai {b}?"
            )
        if self.reason_required:
            prompt += " Explain your reasoning." if english else " Perustele."
        return f"{prefix} {prompt}".strip()

    @property
    def explanation(self) -> str:
        a, b = self.labels
        if self.template == "loaves":
            return "Leipien kokoja ei tiedetä. Pelkät murtoluvut eivät riitä palojen vertailuun."
        if self.kind == "recall":
            return "Viivan alla on nimittäjä. Se kertoo, kuinka moneen yhtä suureen osaan kokonainen jaetaan."
        if self.equal:
            return f"{a} ja {b} ovat yhtä suuret. Yksi osa jaettiin vielä {self.numerators[1]} yhtä suureen osaan."
        larger, smaller = (a, b) if self.left < self.right else (b, a)
        return f"{larger} on suurempi kuin {smaller}. Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."


_TEMPLATES: dict[ProblemKind, tuple[Template, ...]] = {
    "recall": ("term", "number"),
    "explain": ("pieces", "strips"),
    "familiar": ("quantity", "pieces", "strips"),
    "unfamiliar": ("loaves", "recipe", "line"),
    "error_puzzle": ("puzzle",),
    "teach_back": ("teach",),
    "early": ("strips", "pieces"),
    "delayed": ("pieces", "strips", "recipe", "line"),
}


def candidates(family: Concept, kind: ProblemKind, difficulty: Level) -> Iterator[Problem]:
    """Distinct variants of the concept confirmed for the selected source region."""
    primary = (
        (2, 4)
        if family == "equivalence" or difficulty == "simpler" or kind == "unfamiliar"
        else (3, 4)
    )
    limit = 6 if difficulty == "simpler" else 12
    pairs = [primary] + [
        (a, b)
        for b in range(3, limit + 1)
        for a in range(2, b)
        if (a, b) != primary and (family != "equivalence" or b % a == 0)
    ]
    # Keep the first simpler activities visual. Exhausting the three strip
    # pairs for equivalent fractions need not end work on the same small numbers.
    groups: tuple[tuple[Template, ...], ...] = (_TEMPLATES[kind],)
    if difficulty == "simpler" and kind == "familiar":
        groups = (("strips",), ("pieces",), ("quantity",))
    elif difficulty == "simpler" and "strips" in _TEMPLATES[kind]:
        groups = (("strips",),)
    seen = set()
    for templates in groups:
        for i, (a, b) in enumerate(pairs):
            for template in templates:
                if template == "loaves" and i > 0:
                    continue
                left, right = (
                    (b, a)
                    if i % 2 and family == "unit_comparison" and template != "number"
                    else (a, b)
                )
                p = Problem(
                    family=family,
                    kind=kind,
                    difficulty=difficulty,
                    template=template,
                    left=left,
                    right=right,
                )
                if p.problem_id not in seen:
                    seen.add(p.problem_id)
                    yield p


def _phrase(text: str) -> str:
    value = unicodedata.normalize("NFKC", text).casefold().replace("⁄", "/")
    return " ".join(value.strip(" .!?").split())


# Reviewed clauses are matched as whole statements. Neither isolated keywords
# nor a negated claim that happens to include them can justify a result.
_EXPLANATIONS = {
    "comparison": (
        "Kun samankokoinen kokonainen jaetaan useampaan yhtä suureen osaan, yksi osa pienenee.",
        "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät.",
        "Mitä useampaan yhtä suureen osaan sama kokonainen jaetaan, sitä pienempi yksi osa on.",
        "Samankokoisista kokonaisista saa pienempiä paloja, kun ne jakaa useampaan yhtä suureen osaan.",
        "When equal wholes are split into more equal parts, each piece is smaller.",
        "More equal parts of the same whole make each piece smaller.",
        "Kun sama jaetaan useampaan osaan, osat ovat pienempiä.",
        "Kun sama kokonainen jaetaan useampaan osaan, osat pienenevät.",
        "Mitä useampaan osaan saman jakaa, sitä pienempi pala on.",
        "Kun koko on sama, pienempi nimittäjä tarkoittaa isompaa osaa.",
    ),
    "equivalence": (
        "Palat peittävät yhtä suuren osan samankokoisista kokonaisista.",
        "Sama määrä jaetaan pienempiin osiin.",
        "The same amount is divided into smaller equal parts.",
        "They cover the same amount of equal wholes.",
    ),
    "loaves": (
        "Emme tiedä, ovatko leivät samankokoisia.",
        "Leipien kokoja ei tiedetä.",
        "Ei voi tietää, koska leipien kokoja ei tunneta.",
        "Se riippuu leipien koosta.",
        "Leivät voivat olla erikokoisia.",
        "Leivät eivät välttämättä ole samankokoisia.",
        "Leivät voivat olla eri kokoisia.",
        "Leivät eivät ehkä ole yhtä suuria.",
        "Emme tiedä leipien kokoa.",
        "Se riippuu siitä, minkä kokoisia leivät ovat.",
        "Leipien koot ratkaisevat.",
        "Leipien koko vaikuttaa.",
        "Leipien koolla on väliä.",
        "Se riippuu leipien suuruudesta.",
        "Riippuu siitä, kuinka isoja leivät ovat.",
        "The loaves can be different sizes.",
        "It depends on the sizes of the loaves.",
        "The sizes of the loaves matter.",
        "We don't know the sizes of the loaves.",
        "The loaves may be different sizes.",
    ),
}


@dataclass(frozen=True)
class Evaluation:
    correct: bool | None
    reasoning: bool | None


_FI = (
    "",
    "",
    "kaksi",
    "kolme",
    "neljä",
    "viisi",
    "kuusi",
    "seitsemän",
    "kahdeksan",
    "yhdeksän",
    "kymmenen",
    "yksitoista",
    "kaksitoista",
)
_EN = (
    "",
    "",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
)


def _compared_denominators(problem: Problem, response: LessonAnswer) -> bool:
    """Require the smaller unit fraction and a matching, unambiguous assertion."""
    if (
        problem.equal
        or problem.kind == "recall"
        or problem.template == "loaves"
        or response.model
        or response.strokes
    ):
        return False
    smaller, larger = sorted((problem.left, problem.right))
    if not quantities_equal(response.answer, f"1/{larger}"):
        return False
    reason = _phrase(response.reasoning)
    fi = {f"1/{larger} on suurempi", f"1/{larger} on suurempi kuin 1/{smaller}"}
    en = {f"1/{larger} is larger", f"1/{larger} is larger than 1/{smaller}"}
    if (smaller, larger) == (3, 4):
        fi.update(("neljäsosa on suurempi", "neljäsosa on suurempi kuin kolmasosa"))
        en.update(("a quarter is larger", "a quarter is larger than a third"))
    for conclusion in fi | en:
        for connector in (", koska ", " koska ", " because "):
            if reason.startswith(conclusion + connector):
                reason = reason.removeprefix(conclusion + connector)
        for connector in (", joten ", ", siksi ", ", so "):
            if reason.endswith(connector + conclusion):
                reason = reason.removesuffix(connector + conclusion)
    reason = re.sub(r"^(?:koska|sillä|because) +", "", reason)
    if reason.replace(" ", "") == f"{larger}>{smaller}":
        return True
    for word in ("suurempi", "isompi"):
        if reason in (
            f"{_FI[larger]} on {word} kuin {_FI[smaller]}",
            f"{larger} on {word} kuin {smaller}",
        ):
            return True
    for word in ("larger", "bigger", "greater"):
        if reason in (
            f"{_EN[larger]} is {word} than {_EN[smaller]}",
            f"{larger} is {word} than {smaller}",
        ):
            return True
    return False


def assess(problem: Problem, response: LessonAnswer, *, correction: bool = False) -> Evaluation:
    given = _phrase(response.answer)
    key = _phrase(problem.key)
    if _quantity(key) is not None:
        correct = quantities_equal(given, key)
        if correct and problem.equal and problem.template == "quantity":
            # This particular prompt explicitly asks for a numerator of one.
            correct = "".join(given.split()) == key
        if correct is None and given in map(_phrase, problem.options):
            correct = False
    else:
        correct = (given == key) if given in map(_phrase, problem.options) else None

    if correct is False and _compared_denominators(problem, response):
        return Evaluation(False, False)
    if not problem.needs_reason(correction=correction):
        return Evaluation(correct, None)
    key_type = (
        "loaves"
        if problem.template == "loaves"
        else ("equivalence" if problem.equal else "comparison")
    )
    reason = _phrase(response.reasoning)
    if key_type == "loaves":
        reason = re.sub(r"^(?:ei|no)[,.]? +", "", reason)
    reason = re.sub(r"^(?:koska|sillä|because) +", "", reason)
    written = reason in map(_phrase, _EXPLANATIONS[key_type])
    drawing = response.model
    valid_model = drawing is not None and (
        drawing.wholes == ("unknown" if key_type == "loaves" else "equal")
        and Fraction(drawing.left_shaded, drawing.left_parts) == Fraction(1, problem.left)
        and Fraction(drawing.right_shaded, drawing.right_parts)
        == Fraction(problem.numerators[1], problem.right)
    )
    if reason and not written or (drawing and not valid_model):
        return Evaluation(correct, None)
    return Evaluation(correct, True if written or valid_model else None)
