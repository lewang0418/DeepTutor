# Grade 4 lesson verification

## Epic 4

Implementation self-review on 26 December 2026 covered Stories 4.1 through 4.11. Independent review, installation-level checks and the family pilot remain separate gates.

### Scope and data

- The two reviewed concept families are unit-fraction comparison and equivalent fractions. A parent confirms the concept for a verified printed region. A normal lesson uses six items for each selected objective. Start or resume rechecks ownership, the active assignment and page revision, and the server time balance.
- The student sees the Finnish prompt, any enabled reviewed English translation and the permitted page. Local translation and exact assessment have no external dependency. The server checks quantity, selection and reasoning separately. Equivalent strip models count. Unrecognised freehand or unsupported written explanations invite clarification. There is no automatic handwriting recognition.
- Saving confirms a server revision. Unacknowledged edits live only in the open page. Turning off reasoning retention clears written explanations, drawings and fraction models. Turning off progress retention clears closed work and observation flags. Active work, current position, answer settlement and time accounting remain available for continuity. A parent can set retention or request deletion.
- Optional generation and tutoring are separately gated by the currently approved provider. A request can contain up to 480 characters of an authorised excerpt, the printed page, revision and reviewed exercise choices or cues. It excludes names, internal account IDs, prior work, private notes and student answers. Invalid exercise proposals get at most one authorised regeneration. An uncertain dispatch stays closed. The learner can continue with checked local material.

### Review findings and resolutions

| Finding | Resolution and regression |
| --- | --- |
| A late device could replace a submitted answer | The current revision and edit eligibility are checked inside the write transaction. Replay and concurrent submission tests exercise the original ID, different payloads and transaction rollback. |
| Removing a whole old session could destroy a newer draft | Expiry operates on records and unchanged sessions. A retained current position preserves the confirmed count when older responses expire. |
| Ordinary chat storage and completion hooks could expose lesson work | The shared turn service uses a private school journal adapter, canonical terminal event and replay cursor. The coordinator carries fragment codes only. Tests verify consent, expiry, learner identity, scope, time, malformed proposals, blocked fragments, timeout and reconnection. |
| A session opened without a browser pulse could keep consuming time after Finish | Finish settles the API activity in the same transaction. An isolated household test advances the clock after completion and verifies the balance. |
| A simplified fraction task accepted a numerator the prompt did not permit | That template checks the requested representation in addition to numeric equality. Other equivalent-quantity prompts accept 2/6 for 1/3. |

### Reproducible checks

Use an isolated DeepTutor home and the project's existing dependencies. The lesson worktree used the sibling school contracts and services, a private database per household and synthetic providers. Generated contracts and school router registration belong to the integration branch.

| Check | Result |
| --- | --- |
| `uv run --no-sync python -m pytest -q tests/school_learning tests/api/test_unified_ws_protocol.py tests/app/test_turn_application_service.py tests/runtime/test_orchestrator.py tests/core/test_capabilities_runtime.py` | 157 passed in the Epic 4 checkout, including six binding deprecation warnings from the PDF library. The household tests cover the verified photo, printed page 42 at PDF position five, sibling isolation, narrowed scope and all three clock modes. |
| Isolated SQLite upgrade | A copied previous schema survived injected invalid SQL with its original version and contents. Verified upgrade, repeated migration, integrity checks and foreign-key checks passed. |
| Scoped Ruff, mypy and web checks | Ruff passed. Mypy with `--follow-imports=silent` passed on nine lesson modules. The three touched upstream files reproduced nine existing diagnostics on unchanged source via `--shadow-file`. TypeScript and scoped ESLint passed. |
| `npm run test:unit -- tests/school-learning-exercise.spec.tsx` from `web/` | Eight rendered scenarios passed, including a simulated cancelled pen stroke, keyboard strip editing, old writes, offline recovery and a lost acknowledgement. |
| `npm run audit -- --workers=1 tests/e2e/school-learning-lesson.audit.ts` from `web/` | Three Chromium scenarios passed against synthetic HTTP and WebSocket responses. Classic light and Modern dark covered touch, keyboard, reduced motion, 44-pixel controls, CSS enlargement, rotation, source focus, confirmed drawing recovery and summary. A dropped connection resumed after sequence two. |

### Release checks still open

- Repeat the [isolated WA15–19 workloads](school-workload-verification.md) on the PRD device and provider matrix. Record 20 observations per workload, the 19th sorted result, failures and any reruns. Stubbed calls establish no real-provider timings.
- Complete the bilingual textbook and suitability review, including the second reviewer for disputed items. Check real scans, photo crops and printed references.
- Check keyboard, touch, stylus, screen readers, contrast and enlargement across the supported browser and physical tablet matrix. Automated Chromium coverage alone cannot establish WCAG conformance.
- Run the [authorised family pilot](school-pilot-checks.md) before making learning outcome claims. [Epic 8](school-verification.md#epic-8) verified that replay applies academic and award effects once in the integrated build.
