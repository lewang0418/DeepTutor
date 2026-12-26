# Epic 5 implementation review

The learner can request help, explain a mistake, revise it and work independently again. The lesson keeps the current assignment version and approved objective throughout. Each additional problem comes from the same verified concept. Regular lessons initially contain six activities. A confirmed learning need can insert an exercise before the next planned activity, with the updated total shown in the workspace. A scheduled recall check keeps its original size for the mastery rubric.

## Boundaries for family review

- A first hint compares pieces from equal wholes without naming the result. The diagram contains only equal-length outlines and partition counts. Optional English accompanies Finnish. Mathematical help is recorded at the first authorised delivery. A rejected request alone does not count.
- Suggestions about diagrams pass through the parent's existing preference controls. The learner can use an illustration immediately. The parent decides whether to change the default.
- Only a reviewed assertion matching the submitted comparison can support the provisional larger-denominator observation. A missing, conflicting or unknown explanation prompts clarification. A parent's pending observation sheet cannot establish independence in this session. The academic projection reconciles later teaching confirmations separately.
- A correction retains the original attempt reference and any permitted explanation or drawing. A checked strip model can demonstrate reasoning. Freehand marks alone do not establish mathematical correctness. A new task has an empty draft and no prefilled hint.
- With progress off, current work, the completion count, the outstanding teaching step and a session-local set of issued problem IDs support continuity. Older responses and optional evidence are removed. Turning reasoning off clears saved explanations, strokes, models and diagnostic feedback. A minimal opaque link prevents an unfinished correction from becoming another independent response after expiry.
- The ordinary lesson and recommended practice paths share a pending adjustment. A hard time stop leaves the step pending. An exhausted set of checked variants offers a safe exit. The system never expands the parent's source range to obtain another example.

## Issues found and addressed

| Case | Resolution and evidence |
| --- | --- |
| Reading an acknowledgement after Finish started another server heartbeat. | A controlled clock reproduced 50 seconds billed after only five seconds of practice. The read-only balance check now leaves the total at five after reloading the answer and repeating the submission. |
| A second assigned excerpt on one page could resolve to the first during replay. | Selection reproduces the pinned position within the objective's approved regions and verifies the page and revision. A two-region regression checks the actual excerpt. |
| A stale draft might survive until periodic cleanup. | Reads apply the exact cutoff. Writes expire old records before touching the draft. A retained in-progress revision preserves its opaque original reference and cannot claim new first-response credit. |
| Provider generation needed an earlier exercise for terminal replay after progress opt-out. | The private terminal event remains available while the earlier responses and draft are removed. |
| A second entry from a practice recommendation could skip remediation. | Practice reopens the existing pending adjustment and preserves its exercise ID. New recommendations require progress collection. |
| A visible summary could retain old reasoning after a control change. | Current-day revalidation refreshes the lesson and the start controls. Changed visibility controls remount the review. Missing or narrowed assignments hide stale work. |

## Automated checks

The isolated worktree used the project environment, a private DeepTutor home and synthetic households. No external model or student data was used.

- The focused run of `uv run --no-sync python -m pytest -q tests/school_learning tests/api/test_unified_ws_protocol.py tests/app/test_turn_application_service.py tests/runtime/test_orchestrator.py tests/core/test_capabilities_runtime.py` covered the lesson, household and shared turn engine. With the later outcome modules connected temporarily, 269 cases passed including 75 outcome cases and two additional integration probes. Six existing PDF binding warnings were reported.
- The signed household test exercised a verified synthetic source, correction, unassisted transfer, step down, assisted simpler work and independent return. Two separate development probes with the downstream code checked saved evidence and XP, then a parent observation on simulated days one, three and six, its correction and expiry. Epics 6 and 8 own those integrations and their checks on the shared branch.
- An isolated version-four database survived a deliberately invalid migration. The verified version-five retry preserved its learner and passed the foreign-key check. Scoped Ruff and mypy checks passed on the lesson changes.
- In `web/`, the focused Vitest file `tests/school-learning-exercise.spec.tsx` passed 14 cases. TypeScript and scoped ESLint passed. The Chromium audit `tests/e2e/school-learning-lesson.audit.ts` passed four scenarios with synthetic HTTP and WebSocket responses. They covered touch, keyboard, 200% CSS enlargement, rotation, both layout families, dark and light themes, reduced motion, source and hint focus, replay and malformed diagram recovery.

## Release evidence outstanding

The automated checks do not establish bilingual suitability, physical device or assistive technology coverage, WCAG conformance, live-provider timing or learning outcomes. Complete the independent pilot content review, physical device matrix, controlled timing runs and approved family trial before claiming those gates.
