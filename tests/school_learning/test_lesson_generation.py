"""Approved Finnish fragments and generated keys are independent of provider claims."""

import json

import pytest

from deeptutor.school_learning.contracts.assignments import ScopedSource
from deeptutor.school_learning.lessons import generation
from deeptutor.school_learning.lessons.mathematics import candidates


def _source():
    return ScopedSource(
        page_id="p5", revision=7, printed=42, section="A", text="Murtoluvut", objective_ids=["o"]
    )


def _problem():
    return next(candidates("unit_comparison", "explain", "standard"))


def _answer(**changes):
    return json.dumps(
        {
            "template": "pieces",
            "left": 3,
            "right": 4,
            "answer": "2/6",
            "printed_page": 42,
            "revision": 7,
            "reason": "same_whole",
            **changes,
        }
    )


def test_generation_is_bounded_and_verifies_fraction_equivalence():
    allowed = [_problem()]
    assert generation.problem_from(_answer(), _source(), allowed) == _problem()
    assert generation.problem_from(_answer(answer="⅓"), _source(), allowed) == _problem()
    assert generation.problem_from(_answer(), _source(), []) is None
    assert generation.problem_from(_answer()[:-1] + ',"answer":"⅓"}', _source(), allowed) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"answer": "1/4"},
        {"answer": "0.33"},
        {"answer": "1/0"},
        {"answer": "⅓ or ¼"},
        {"revision": 6},
        {"printed_page": 43},
        {"reason": "unknown_wholes"},
        {"left": 4},
        {"right": 13},
        {"right": "4"},
        {"template": "puzzle"},
        {"text": "unreviewed explanation"},
        {"tool": "exec"},
        {"answer": "1/3\nforbidden"},
    ],
)
def test_bad_proposal_is_never_delivered(changes):
    assert generation.problem_from(_answer(**changes), _source(), [_problem()]) is None


def test_cues_reject_unsafe_unreviewed_and_mismatched_portions():
    proposal = {"cue": "parts", "printed_page": 42, "revision": 7}
    assert generation.cue_from(json.dumps(proposal), _source(), _problem()) == "parts"
    for extra in [{"cue": "answer"}, {"text": "1/3"}, {"revision": 1}, {"printed_page": 43}]:
        assert generation.cue_from(json.dumps({**proposal, **extra}), _source(), _problem()) is None
    for cue in generation.cues(_problem()).values():
        assert "⅓" not in cue and "¼" not in cue and "1/3" not in cue
