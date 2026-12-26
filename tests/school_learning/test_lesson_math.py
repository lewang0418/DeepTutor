"""Reviewed Grade 4 keys, child-safe wording and deterministic evidence boundaries."""

from pydantic import ValidationError
import pytest

from deeptutor.school_learning.contracts.lessons import LessonAnswer as Answer
from deeptutor.school_learning.contracts.lessons import StripModel
from deeptutor.school_learning.lessons.mathematics import (
    Problem,
    assess,
    candidates,
    quantities_equal,
)


@pytest.mark.parametrize(
    ("answer", "verdict"),
    [
        ("⅓", True),
        ("1 / 3", True),
        ("2/6", True),
        ("1/4", False),
        ("0,33", False),
        ("1/0", None),
        ("3/2/6", None),
        ("3 kg", None),
        ("⅓ + 1", None),
        ("2" * 200, None),
        ("-1/3", False),
    ],
)
def test_only_exact_fractions_count(answer, verdict):
    assert quantities_equal(answer, "1/3") is verdict


def test_comparison_and_english_keep_key_private():
    p = next(candidates("unit_comparison", "explain", "standard"))
    assert p.question == "Kumpi on suurempi, ⅓ vai ¼? Perustele."
    assert p.english == "Which is larger, ⅓ or ¼? Explain your reasoning."
    assert p.key == "1/3"
    assert p.reason_required and p.options == ["⅓", "¼"]
    assert assess(
        p,
        Answer(
            answer="2/6",
            reasoning="Kun samankokoinen kokonainen jaetaan useampaan yhtä suureen osaan, yksi osa pienenee.",
        ),
    ).reasoning
    assert assess(p, Answer(answer="⅓")).reasoning is None
    assert (
        assess(
            p, Answer(answer="⅓", reasoning="Yhtä isot kokonaiset, mutta 1/4 on suurempi.")
        ).reasoning
        is not True
    )


@pytest.mark.parametrize("concept", ["unit_comparison", "equivalence"])
def test_delayed_accuracy_and_teach_back_have_distinct_instructions(concept):
    for problem in candidates(concept, "delayed", "standard"):
        assert not problem.reason_required and problem.needs_reason(correction=True)
        assert "Perustele" not in problem.question
        assert "Explain your reasoning" not in problem.english
        assert assess(problem, Answer(answer=problem.key)).correct
        # A note attached to an accuracy check can never establish reasoning.
        assert (
            assess(problem, Answer(answer=problem.key, reasoning="Kalat lentävät.")).reasoning
            is None
        )
    for kind in ("teach_back", "early"):
        check = next(candidates(concept, kind, "standard"))
        assert check.reason_required and "Perustele" in check.question
        assert "Explain your reasoning" in check.english
        assert (
            assess(check, Answer(answer=check.key, reasoning="Kalat lentävät.")).reasoning is None
        )


def test_equal_whole_drawing_checks_partitions_and_conflicts():
    p = next(candidates("unit_comparison", "explain", "standard"))
    drawing = StripModel(left_parts=3, right_parts=4, left_shaded=1, right_shaded=1, wholes="equal")
    assert assess(p, Answer(answer="⅓", model=drawing)).reasoning
    wrong = drawing.model_copy(update={"right_shaded": 2})
    assert assess(p, Answer(answer="⅓", model=wrong)).reasoning is not True
    assert (
        assess(p, Answer(answer="⅓", reasoning="¼ on suurempi kuin ⅓", model=drawing)).reasoning
        is not True
    )
    with pytest.raises(ValidationError):
        StripModel(left_parts=3, right_parts=4, left_shaded=4, right_shaded=1, wholes="equal")


def test_unknown_wholes_and_alternate_reasoning():
    p = next(candidates("unit_comparison", "unfamiliar", "standard"))
    assert "leivästä" in p.question
    assert assess(
        p, Answer(answer="Ei", reasoning="Emme tiedä, ovatko leivät samankokoisia.")
    ).reasoning
    assert assess(p, Answer(answer="Ei", reasoning="The sizes of the loaves matter.")).reasoning
    model = StripModel(left_parts=2, right_parts=4, left_shaded=1, right_shaded=1, wholes="unknown")
    assert assess(p, Answer(answer="Ei", model=model)).reasoning
    for sentence in ("The sizes of the loaves do not matter.", "Samankokoisia leipiä", "En tiedä"):
        assert assess(p, Answer(answer="Ei", reasoning=sentence)).reasoning is not True


def test_error_puzzle_only_and_fresh_problem_identities():
    p = next(candidates("unit_comparison", "error_puzzle", "standard"))
    assert p.question.startswith("Etsi virhe")
    assert p.english.startswith("Spot the mistake")
    assert "¼ on suurempi kuin ⅓" in p.question
    assert "⅓" in p.explanation and p.key == "1/3"
    for family in ("unit_comparison", "equivalence"):
        for kind in (
            "recall",
            "explain",
            "familiar",
            "unfamiliar",
            "teach_back",
            "delayed",
            "early",
        ):
            items = list(candidates(family, kind, "standard"))
            assert len(items) >= (5 if kind == "delayed" else 2)
            assert len(items) == len({item.problem_id for item in items})
            for item in items:
                assert "¼ on suurempi kuin ⅓" not in item.question
                assert item.key and item.question and item.english
                assert assess(item, Answer(answer=item.key)).correct
                assert 2 <= item.left <= 12 and 2 <= item.right <= 12
    with pytest.raises(ValidationError):
        Problem(family="unit_comparison", kind="explain", difficulty="standard", left=2, right=0)


def test_handwriting_never_implies_unverified_credit():
    p = next(candidates("equivalence", "explain", "standard"))
    assert assess(p, Answer(strokes=[[(0.0, 0.0), (1.0, 1.0)]])).correct is None
    assert assess(p, Answer(answer=p.key, strokes=[[(0.1, 0.5)]])).reasoning is None
    with pytest.raises(ValidationError):
        Answer(strokes=[[(0.1, float("nan"))]])
    with pytest.raises(ValidationError):
        Answer(strokes=[[(0.1, 1.1)]])
    with pytest.raises(ValidationError):
        Answer(strokes=[[(0.1, 1.0)]] * 200)


def test_equivalent_visual_models_and_natural_whole_explanations():
    compare = next(candidates("unit_comparison", "explain", "standard"))
    model = StripModel(wholes="equal", left_parts=6, right_parts=8, left_shaded=2, right_shaded=2)
    assert assess(compare, Answer(answer="⅓", model=model)).reasoning
    loaves = next(candidates("unit_comparison", "unfamiliar", "standard"))
    for words in (
        "Ei, koska leivät eivät välttämättä ole samankokoisia.",
        "Se riippuu siitä, minkä kokoisia leivät ovat.",
        "Leipien koot ratkaisevat.",
        "Because the loaves can be different sizes.",
    ):
        assert assess(loaves, Answer(answer="Ei", reasoning=words)).reasoning
    for words in (
        "Leipien koot eivät ratkaise.",
        "Leivät voivat olla erikokoisia, joten aina kyllä.",
    ):
        assert not assess(loaves, Answer(answer="Ei", reasoning=words)).reasoning


def test_reduced_fraction_item_checks_requested_numerator():
    item = next(candidates("equivalence", "familiar", "standard"))
    assert item.template == "quantity"
    assert assess(item, Answer(answer="1/2")).correct
    assert assess(item, Answer(answer="2/4")).correct is False
