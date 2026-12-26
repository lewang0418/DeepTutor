"""Small, deterministic teaching rules. No academic levels or reward decisions."""

from dataclasses import dataclass

from ..contracts.lessons import LessonOutcome, Level, NextStep, ProblemKind
from .mathematics import Problem

CLARIFY = "Miten päätit vastauksesi? Voit kertoa omin sanoin tai näyttää kuvalla."
COMPARE = (
    "Vertasit nimittäjiä. Kokeile samankokoisilla kokonaisilla. "
    "Mitä yhden palan koolle tapahtuu, kun jaat kokonaisen useampaan yhtä suureen osaan?"
)
UNCERTAIN = "En saanut vielä selvää. Voit tarkentaa vastaustasi tai näyttää sen kuvalla."


def feedback(
    problem: Problem,
    *,
    correct: bool | None,
    reasoning: bool | None,
    correction: bool,
) -> str:
    if correct is None:
        return UNCERTAIN
    if not correct:
        return COMPARE if reasoning is False else CLARIFY
    if problem.reason_required and reasoning is not True:
        return UNCERTAIN
    if correction:
        message = (
            "Korjasit vastauksesi ja näytit, miten vertasit osia. "
            if reasoning is True
            else "Korjasit vastauksesi. "
        )
        return message + problem.explanation
    if problem.kind == "error_puzzle" and reasoning:
        return "Huomasit virheen ja perustelit korjauksesi. " + problem.explanation
    return problem.explanation


@dataclass(frozen=True)
class Adjustment:
    error: str | None
    step: NextStep | None = None
    follow: ProblemKind | None = None

    @property
    def difficulty(self) -> Level:
        return "simpler" if self.step == "simpler" else "standard"


def adjust(
    previous_error: str | None, problem: Problem, result: LessonOutcome, *, observed: bool
) -> Adjustment:
    """Only independent first answers can trigger a change in difficulty.

    An unresolved observation sheet is insufficient to establish independence.
    A correction can request fresh practice, never clear a qualifying first error.
    """
    independent = not result.assisted and not result.correction_of and not observed
    success = result.correct is True and (not problem.reason_required or result.reasoning is True)
    if problem.difficulty == "simpler":
        if independent and success:
            return Adjustment(None, "return", "familiar")
        return Adjustment(None, "simpler", "familiar")
    if independent and result.correct is False:
        if previous_error and problem.problem_id != previous_error:
            return Adjustment(None, "simpler", "familiar")
        return Adjustment(problem.problem_id)
    if independent and success:
        return Adjustment(None)
    if success and (result.assisted or result.correction_of):
        return Adjustment(previous_error, "fresh", problem.kind)
    return Adjustment(previous_error)


def varied(previous: Problem, proposal: Problem) -> bool:
    """Do not count swapping sides or rephrasing the same quantities as a fresh item."""
    if previous.problem_id == proposal.problem_id:
        return False
    if previous.kind == "recall" and proposal.kind == "recall":
        return previous.left != proposal.left
    if "recall" in (previous.kind, proposal.kind):
        return True
    return {previous.left, previous.right} != {proposal.left, proposal.right}


def verified_observation(
    *,
    reason: str,
    objective_id: str,
    permitted_objectives: set[str],
    session_id: str,
    attempt_id: str,
) -> str | None:
    """Reuse the host's scope and quote validation without touching a host profile."""
    from deeptutor.learning.models import LearnerProfile
    from deeptutor.learning.teaching import apply_teaching_updates, parse_teaching_updates

    try:
        updates = parse_teaching_updates(
            [
                {
                    "kind": "observation",
                    "op": "upsert",
                    "key": "larger_denominator",
                    "knowledge_point_id": objective_id,
                    "text": COMPARE,
                    "basis": "tentative",
                    "evidence": reason,
                }
            ],
            reason,
        )
        fields = apply_teaching_updates(
            LearnerProfile(),
            updates,
            permitted_objectives,
            session_id=session_id,
            turn_id=attempt_id,
        )
    except ValueError:
        return None
    return next(iter(fields.get("teaching_observations", {})), None)
