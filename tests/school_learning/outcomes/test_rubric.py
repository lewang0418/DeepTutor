"""Stories 6.2 through 6.7. Every threshold fixed against the reviewed PRD examples."""

from datetime import timedelta

import pytest

from deeptutor.school_learning.domain.mastery import evaluate


def level_two(event):
    return [event(1), event(2, translated=True), event(3, kind="explain", reasoning=True)]


def level_three(event):
    return level_two(event) + [
        event(4, kind="familiar", translated=True),
        event(5, kind="familiar", helped=True),
        event(6, kind="familiar"),
        event(7, kind="familiar"),
    ]


def level_four(event):
    return level_three(event) + [
        event(8, kind="unfamiliar", reasoning=True),
        event(9, kind="unfamiliar", reasoning=True),
    ]


def test_remember_and_understand_require_distinct_and_independent_evidence(event, clock):
    def grade(rows):
        return evaluate(rows, now=clock[0], recall_days=3)

    assert grade([]).level == 0
    assert grade([]).latest is None
    assert grade([event(1, helped=True)]).latest.support == "assisted"
    assert grade([event(1, helped=True)]).independent_successes == 0
    assert grade([event(1), event(2, problem_id="question-1")]).level == 0
    base = level_two(event)
    assert grade(base[:2]).level == 1
    assert grade(base[:2] + [event(3, kind="explain", reasoning=None)]).level == 1
    assert grade(base[:2] + [event(3, kind="explain", reasoning=False)]).level == 1
    assert grade(base[:2] + [event(3, kind="explain", reasoning=True, helped=True)]).level == 1
    assert grade(base).level == 2
    assert grade(base).rubric_version == 1
    assert grade(base).reasoned_successes == 1
    assert grade(base).recalls == 2


def test_latest_four_waits_for_four_and_counts_support_as_zero(event, clock):
    def grade(rows):
        return evaluate(rows, now=clock[0], recall_days=2)

    base = level_three(event)
    assert grade(base[:6]).level == 2
    assert grade(base).level == 3
    assert grade(base).familiar_hits == 3
    assert grade(base).familiar_count == 4
    assert grade(base).correct == 7
    assert grade(base).independent_successes == 6
    base[3] = event(4, kind="familiar", helped=True)
    assert grade(base).level == 2
    assert grade(base + [event(8, problem_id="question-4", kind="familiar")]).level == 2
    assert grade(base + [event(8, kind="familiar")]).level == 3
    assert grade([event(i, kind="familiar") for i in range(10)]).level == 0


def test_advanced_transfer_reasoning_and_recent_error_remain_distinct(event, clock):
    def grade(rows):
        return evaluate(rows, now=clock[0], recall_days=2)

    base = level_four(event)
    almost = base[:-1] + [event(9, kind="unfamiliar")]
    assert grade(almost).level == 3
    assert grade(almost).transfers == 2
    assert grade(almost).reasoned_transfers == 1
    assert grade([*base[:-1], base[-2]]).level == 3
    assert grade(base).level == 4
    missed = event(10, kind="unfamiliar", correct=False)
    score = grade([*base, missed])
    assert score.level == 4
    assert score.latest.correct is False
    assert score.practice_kind == "unfamiliar"
    corrected = event(11, kind="unfamiliar", correction_of=missed.attempt_id, reasoning=True)
    corrected_score = grade([*base, missed, corrected])
    assert corrected_score.corrections == 1
    assert score.attempted == corrected_score.attempted
    assert corrected_score.latest.support == "correction"


@pytest.mark.parametrize("days", [2, 3])
def test_early_check_waits_for_configured_elapsed_time_and_never_awards_deep_mastery(
    event, clock, days, monkeypatch
):
    monkeypatch.setenv("LEARNING_DEBUG", "true")
    base = level_four(event)

    def grade(rows):
        return evaluate(rows, now=clock[0], recall_days=days)

    clock[0] += timedelta(days=days, seconds=-1)
    assert grade(base).due == []
    clock[0] += timedelta(seconds=1)
    assert grade(base).due == ["early"]
    assert grade(base).early.state == "untested"
    assert grade(base).due == grade(base).due
    early = event(10, kind="early", reasoning=True)
    result = grade([*base, early, early])
    assert result.early.state == "met"
    assert result.early.delay_seconds == days * 86400
    assert result.delayed.state == "untested"
    assert result.level == 4
    assert result.due == []
    unsuccessful = [*base, event(10, kind="early", correct=False)]
    assert grade(unsuccessful).early.state == "review"
    assert grade(unsuccessful).due == []
    assert (
        grade([*base, event(10, kind="early", helped=True, reasoning=True)]).early.state == "review"
    )
    assert grade([*base, event(10, kind="early", reasoning=None)]).early.state == "review"
    # A fresh opportunity follows additional practice after a missed answer.
    more = [*unsuccessful, event(11, kind="familiar")]
    assert grade(more).due == []
    clock[0] += timedelta(days=days)
    assert grade(more).due == ["early"]


def test_day_seven_waits_for_five_fresh_items_and_teach_back_in_any_order(event, clock):
    base = level_four(event)

    def grade(rows):
        return evaluate(rows, now=clock[0], recall_days=2)

    clock[0] += timedelta(days=7, seconds=-1)
    too_soon = event(10, kind="delayed", reasoning=True)
    assert "delayed" not in grade(base).due
    clock[0] += timedelta(seconds=1)
    assert "delayed" in grade(base).due
    assert "teach_back" in grade(base).due
    explain = event(11, kind="teach_back", reasoning=True)
    problems = [event(i, kind="delayed", helped=i == 12) for i in range(12, 17)]
    assert grade([*base, *problems]).level == 4
    assert grade([*base, explain, *problems[:4]]).level == 4
    assert grade([*base, explain, *problems[:4], too_soon]).level == 4
    assert grade([*base, explain, *problems[:4], problems[1]]).level == 4
    assert (
        grade([*base, explain, *problems[:4], event(17, kind="delayed", session_id="other")]).level
        == 4
    )
    assert grade([*base, explain, *problems[:4], event(17, kind="delayed", helped=True)]).level == 4
    assert (
        grade([*base, event(11, kind="teach_back", reasoning=True, helped=True), *problems]).level
        == 4
    )
    assert grade([*base, event(11, kind="teach_back", reasoning=False), *problems]).level == 4
    result = grade([*base, explain, *problems])
    assert result.level == 5
    assert result.delayed.state == "met"
    assert result.day_seven_hits == 4
    assert result.delayed.delay_seconds == 7 * 86400
    assert grade([*base, *problems, explain]).level == 5
    assert result == grade([*base, explain, *problems])


def test_late_verified_recall_is_reported_separately(event, clock):
    base = level_four(event)
    clock[0] += timedelta(days=9, minutes=23)
    assert evaluate(base, now=clock[0], recall_days=2).delayed.state == "untested"
    final = [event(10, kind="teach_back", reasoning=True)]
    final += [event(i, kind="delayed") for i in range(11, 16)]
    grade = evaluate([*base, *final], now=clock[0], recall_days=2)
    assert grade.level == 5
    assert grade.delayed.delay_seconds == 9 * 86400 + 23 * 60
    assert grade.day_seven_hits is None


def test_a_failed_set_does_not_pool_with_another_session(event, clock):
    base = level_four(event)
    clock[0] += timedelta(days=7)
    poor = [event(i, kind="delayed", correct=i < 13) for i in range(10, 15)]
    later = [event(i, kind="delayed", session_id="other") for i in range(15, 20)]
    first = [*base, event(20, kind="teach_back", reasoning=True), *poor]
    grade = evaluate(first, now=clock[0], recall_days=2)
    assert grade.level == 4
    assert grade.delayed.state == "review"
    assert grade.day_seven_hits == 3
    assert evaluate([*first, *later[:4]], now=clock[0], recall_days=2).level == 4
    achieved = evaluate([*first, *later], now=clock[0], recall_days=2)
    assert achieved.level == 5
    assert achieved.day_seven_hits == 3


def test_mixed_familiar_and_unfamiliar_attempts_show_reasoning_separately(event, clock):
    history = [
        event(1, kind="unfamiliar", reasoning=True),
        event(2, kind="unfamiliar", correct=False),
        event(3, kind="unfamiliar", reasoning=True, helped=True),
        event(4, kind="unfamiliar", correct=False),
    ]
    grade = evaluate(history, now=clock[0], recall_days=2)
    assert grade.level == 0
    assert grade.transfer_attempts == 4
    assert grade.transfers == 1 and grade.reasoned_transfers == 1
    assert grade.practice_kind == "recall"


def test_failed_teach_back_does_not_read_as_untested(event, clock):
    history = level_four(event)
    clock[0] += timedelta(days=7)
    invalid = event(10, kind="teach_back", correct=True, reasoning=False)
    grade = evaluate([*history, invalid], now=clock[0], recall_days=2)
    assert grade.teach_back_attempted
    assert not grade.teach_back
    assert "teach_back" in grade.due


def test_unresolved_answers_remain_visible_without_changing_accuracy_or_review_thresholds(
    event, clock
):
    base = level_two(event) + [event(i, kind="familiar") for i in range(4, 7)]
    unresolved = event(7, kind="familiar", correct=None, reasoning=None)
    grade = evaluate([*base, unresolved], now=clock[0], recall_days=2)
    assert grade.latest.correct is None
    assert grade.attempted == grade.correct == 6
    assert grade.familiar_count == grade.familiar_hits == 3 and grade.level == 2

    advanced = level_four(event)
    clock[0] += timedelta(days=7)
    partial = [event(10, kind="teach_back", reasoning=True)]
    partial += [event(i, kind="delayed") for i in range(11, 15)]
    partial.append(event(15, kind="delayed", correct=None))
    result = evaluate([*advanced, *partial], now=clock[0], recall_days=2)
    assert result.level == 4 and result.day_seven_hits is None
    assert result.delayed.count == 4 and result.delayed.state == "incomplete"
