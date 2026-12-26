# School Learning pilot checks

**OPEN · no approval for pupil participation**

The [sprint board](sprint-status.yaml) tracks implementation. A completed story means its code passed automated and isolated integration checks. Keep the following acceptance checks open until the reviewer has the corresponding evidence. The [engineering record](school-verification.md) and each story retain the test results. Device emulation, provider doubles, generated material and a simulated clock count only as engineering evidence.

Record the build, date, reviewer role, result and a private evidence reference for each check. Store original pages, identifiers, answers, recordings, keys and individual assessments outside Git. A missing observation stays untested. Follow the [approved review procedure](../planning-artifacts/prd.md#pilot-review-protocol).

Use the [isolated workload measurements](school-workload-verification.md) as a comparison when repeating the performance checks. The local responder cannot establish an external provider's response time.

## Before working with a child

- [ ] **Family access and recovery** · Review guardian permissions and processing choices on the intended installation. Confirm deletion and withdrawal still apply after a restore, and that the operator holds a current receipt, a verified backup and a separate key. Recheck shared-device sign-out, history and reconnection on the actual browsers.
- [ ] **Camera, WA05 and WA10** · Record phone model, browser and OS. On a private secure connection take two photographs, deny camera permission, recover via file selection, retake an image, change the order, submit, interrupt and reopen. Check both images against the originals.
- [ ] **Recognition, SC03 and NFR15** · Freeze 20 distinct Grade 4 pages and a reviewed key. Collect the same pages as photographs and a PDF with printed numbers offset from PDF positions. Record every first extraction, including uncertain or missing output as a failure. Require at least 19/20 in each format separately. Record corrections and recaptures separately. Reopen and verify both independently selected pilot pages in both formats.
- [ ] **Content, SC09–10 and NFR16–19** · Have a Finnish Grade 4 reviewer approve both languages, notation, explanations, diagrams, equivalent answers, all feedback, delayed items and negative cases against the frozen key and excluded neighbour. Require zero incorrect solutions, out-of-scope material or unsafe disclosures. Record failures, resolve disputes with a second reviewer and repeat the corrected set.
- [ ] **Mastery, NFR20** · Obtain educational review of the five levels, including translated, assisted, self-reported and later independent evidence. Review how uncertain work and corrections affect each recommendation.
- [ ] **Achievements, FR39–42** · With reduced motion and a screen reader, check that each acknowledgement is announced once and Finish remains available. Use a disposable profile to show the parent how turning off progress history removes awards.
- [ ] **Privacy and time, SC11–12** · Check the candidate test record for zero successful cross-learner access and all three allowance modes enforced on the intended browser combinations. Verify the selected provider's handling and limits before approving any external purpose.
- [ ] **Browser matrix, WA01–14** · Complete the prescribed paths on Chrome on Windows and macOS, Safari on iPad and macOS, Edge on Windows, Chrome on an Android tablet and Firefox desktop. Include touch-only input, handwriting, rotation during entry, cross-device resume, both layouts and the relevant phone capture steps.
- [ ] **Accessibility, WA29–32** · Record applicable WCAG 2.2 A and AA results, including keyboard-only navigation, touch, focus, contrast, 200% text and a screen reader reading the pilot numerators, denominators and operations. Resolve failures before claiming conformance.
- [ ] **Performance, WA15–21 and NFR28** · Freeze the target devices, builds, network and provider. Use the [20-trial protocol](../planning-artifacts/prd.md#performance) separately for each configuration and workload. Include actual authorised provider latency in the end-to-end times and report it separately. Keep every failure. Rerun a complete set after any correction.
- [ ] **Parent timing, SC04 and SC08** · Observe a parent creating a two-page assignment in under two minutes and finding a specific difficulty and recommended action in under one minute.
- [ ] **Household deployment, AR13** · Complete a local production image build and isolated startup check using the existing Dockerfile. Review private port exposure, HTTPS and WSS, persistent encrypted storage, one backend worker, diagnostics and the verified restore path before any rollout. The Dockerfile and Compose configuration checks alone do not exercise startup.
- [ ] **Release review** · Review the final candidate against [TS07–09](../planning-artifacts/prd.md#compatibility-checks-for-release-candidates) and all seven journeys. Document any missing evidence. Require SC09–12 before starting family observations.

## Seven-day family observation

Begin only after the prerequisite checks and household permission. Follow the [family measurement plan](../planning-artifacts/prd.md#measurement-plan-for-families). Record baseline adult teaching minutes and planned sessions privately, then record each of the three sessions and any intervention separately.

- [ ] **SC05** · Observe at least two of three sessions completed without adult teaching during one week.
- [ ] **SC06** · Observe an independent solution and explanation of a fresh problem two or three days after practice.
- [ ] **SC07** · Observe whether English support resolves an actual Finnish comprehension difficulty. Record no observed difficulty as untested.
- [ ] **FR39–42** · Ask the learner to explain what earned the 10 XP, correction badge and delayed recall message when each appears. Record whether the learner understood that stopping or missing a session would not cost points.
