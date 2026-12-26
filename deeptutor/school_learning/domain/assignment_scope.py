"""Resolve parent selections into exact verified page revisions and region indices."""

from dataclasses import dataclass, field

from deeptutor.school_learning.contracts.assignments import (
    AssignmentField,
    AssignmentGoal,
    AssignmentIssue,
    AssignmentPlan,
    AssignmentReference,
    AssignmentSelection,
    Concept,
    RegionRef,
)
from deeptutor.school_learning.contracts.textbooks import SchoolBookReview, SchoolPage

# Only reviewed, observable Grade 4 outcomes are eligible for child-facing goals.
GOALS = (
    AssignmentGoal(
        concept="unit_comparison",
        goal="Osaan verrata yksikkömurtolukuja ja perustella vastaukseni.",
    ),
    AssignmentGoal(
        concept="unit_comparison", goal="Osaan näyttää kuvalla, kumpi yksikkömurtoluku on suurempi."
    ),
    AssignmentGoal(
        concept="equivalence",
        goal="Osaan selittää, miksi kaksi neljäsosaa on yhtä paljon kuin yksi puolikas.",
    ),
    AssignmentGoal(
        concept="equivalence", goal="Osaan tunnistaa samansuuruiset murtoluvut kuvasta."
    ),
)


@dataclass
class Material:
    selection: AssignmentSelection
    pages: dict[str, SchoolPage]
    keys: list[RegionRef] = field(default_factory=list)
    issues: list[AssignmentIssue] = field(default_factory=list)

    def coordinates(self) -> set[tuple[str, int, int]]:
        return {(key.page_id, key.revision, key.index) for key in self.keys}

    def references(self) -> list[AssignmentReference]:
        refs: dict[str, AssignmentReference] = {}
        for key in self.keys:
            page = self.pages[key.page_id]
            printed = page.content.printed
            if printed is None:
                continue
            if key.page_id not in refs:
                refs[key.page_id] = AssignmentReference(
                    page_id=key.page_id, revision=key.revision, printed=printed, sections=[]
                )
            title = page.content.regions[key.index].section
            if title and title not in refs[key.page_id].sections:
                refs[key.page_id].sections.append(title)
        return list(refs.values())

    def concepts(self) -> set[Concept]:
        return {
            concept
            for key in self.keys
            for concept in self.pages[key.page_id].content.regions[key.index].concepts
        }


def select_material(book: SchoolBookReview, selection: AssignmentSelection) -> Material:
    result = Material(selection=selection, pages={p.page_id: p for p in book.pages})
    chosen: set[tuple[str, int]] = set()
    requested = set(selection.pages)
    for interval in selection.ranges:
        requested.update(range(interval.start, interval.end + 1))
    by_number = {p.content.printed: p for p in book.pages if p.verified}
    known = {p.content.printed for p in book.pages}

    reported: set[tuple[str, int | None]] = set()

    def issue(code, printed=None):
        if (code, printed) not in reported:
            reported.add((code, printed))
            result.issues.append(AssignmentIssue(field="selection", code=code, printed=printed))

    def whole_page(page: SchoolPage):
        if not page.verified:
            issue("pending", page.content.printed)
        else:
            chosen.update((page.page_id, index) for index in range(len(page.content.regions)))

    if selection.whole:
        for printed in book.missing:
            issue("missing", printed)
        if any(job.status in ("queued", "working", "retry", "reconcile") for job in book.imports):
            issue("pending")
    available = set()
    chapters = set(selection.chapters)
    for page in book.pages:
        if selection.whole or page.content.chapter in chapters:
            whole_page(page)
            available.add(page.content.chapter)
    if chapters - available:
        issue("source_changed")
    for printed in sorted(requested):
        page_at_number = by_number.get(printed)
        if page_at_number:
            whole_page(page_at_number)
        else:
            issue("pending" if printed in known else "missing", printed)
    for region in selection.regions:
        candidate = result.pages.get(region.page_id)
        if (
            not candidate
            or candidate.revision != region.revision
            or region.index >= len(candidate.content.regions)
        ):
            issue("source_changed")
        elif not candidate.verified:
            issue("pending", candidate.content.printed)
        else:
            chosen.add((region.page_id, region.index))
    # A range and a section can overlap. Emit each region once in book order.
    result.keys = [
        RegionRef(page_id=page.page_id, revision=page.revision, index=index)
        for page in book.pages
        for index in range(len(page.content.regions))
        if (page.page_id, index) in chosen
    ]
    if not result.keys and not result.issues:
        issue("empty")
    return result


def validate_plan(
    plan: AssignmentPlan, selection: Material, english: bool
) -> list[AssignmentIssue]:
    issues = list(selection.issues)
    required: tuple[AssignmentField, ...] = ("goals", "deadline", "target", "policy")
    for key in required:
        if not getattr(plan, key):
            issues.append(AssignmentIssue(field=key, code="required"))
    if plan.english and not english:
        issues.append(AssignmentIssue(field="english", code="english_disabled"))
    concepts = selection.concepts()
    if any(goal not in GOALS for goal in plan.goals) or len(
        {goal.concept for goal in plan.goals}
    ) != len(plan.goals):
        issues.append(AssignmentIssue(field="goals", code="invalid_goal"))
    elif any(goal.concept not in concepts for goal in plan.goals):
        issues.append(AssignmentIssue(field="goals", code="not_covered"))
    return issues
