---
stepsCompleted: [1, 2, 3, 4, 5, 6]
status: complete
completedAt: '2026-12-25T20:17:32+02:00'
inputDocuments:
  - _bmad-output/brainstorming/brainstorming-session-2026-12-25-1439.md
  - _bmad-output/project-context.md
  - docs-for-dev/ARCHITECTURE.md
  - docs-for-dev/READING_EXTENSIONS.md
  - docs-for-dev/PRACTICE.md
  - docs-for-dev/SOURCE_VISUALS.md
  - docs-for-dev/I18N.md
  - docs/pages/en/manual/primary/word-problems.md
  - docs/pages/en/manual/middle-school/homework.md
  - docs/pages/en/docs/learning-workspace/index.md
  - docs/pages/en/docs/learning-workspace/agent-loop.md
  - docs/pages/en/docs/learning-workspace/books.md
  - docs/pages/en/docs/learning-workspace/calendar.md
  - docs/pages/en/docs/learning-workspace/chat.md
  - docs/pages/en/docs/learning-workspace/favorites.md
  - docs/pages/en/docs/learning-workspace/knowledge.md
  - docs/pages/en/docs/learning-workspace/mastery.md
  - docs/pages/en/docs/learning-workspace/memory.md
  - docs/pages/en/docs/learning-workspace/notebook.md
  - docs/pages/en/docs/learning-workspace/questions.md
  - docs/pages/en/docs/learning-workspace/reading.md
  - docs/pages/en/docs/learning-workspace/research.md
  - docs/pages/en/docs/learning-workspace/resources.md
  - docs/pages/en/docs/learning-workspace/task-board.md
  - docs/pages/en/docs/learning-workspace/vision-solver.md
  - docs/pages/en/docs/learning-workspace/workspaces.md
  - docs/pages/en/docs/learn/ask-with-a-source.md
  - docs/pages/en/docs/learn/follow-a-path.md
  - docs/pages/en/docs/learn/practice-a-topic.md
  - docs/pages/en/docs/learn/solve-a-photo.md
date: 2026-12-25
author: Leon
---

# Product Brief: DeepTutor

## Executive Summary

DeepTutor will evolve into an AI-powered learning platform for primary and middle school students, initially focusing on Finnish education and school textbooks.

The platform will transform physical and digital textbooks into personalised, interactive learning experiences. Students will develop independent learning skills, improve knowledge retention and prepare for examinations through adaptive exercises, meaningful challenges and continuous assessment.

Parents will configure learning objectives, select textbook content and monitor their children's learning difficulties through a simplified dashboard.

The first MVP will focus on primary school mathematics, with Finnish as the primary language and English translation available.

---

## Core Vision

### Problem Statement

Students encounter several challenges when studying independently at home.

- Difficulty understanding textbook explanations.
- Language barriers when learning in Finnish.
- Poor retention of previously studied knowledge.
- Ineffective examination preparation.
- Dependence on parental assistance.
- Competition for attention from entertainment games.

Parents also lack convenient tools to identify specific knowledge gaps and provide effective support.

### Problem Impact

These challenges can affect students and families in several ways.

- Reduced academic confidence.
- Accumulation of foundational knowledge gaps.
- Increased parental workload.
- Reduced motivation to study independently.
- Difficulty applying knowledge to unfamiliar problems.

### Why Existing Solutions Fall Short

Our working hypothesis is that families need a more integrated learning experience than individual tools typically provide.

| Existing approach | Potential limitation |
|---|---|
| Traditional textbooks | Limited personalised feedback |
| General AI chatbots | Require effective prompting and careful content supervision |
| Educational games | May lack alignment with assigned school materials |
| Translation applications | Address language comprehension without assessing subject mastery |
| Private tutoring | Requires scheduling and ongoing expenditure |
| Existing DeepTutor | Offers useful learning capabilities but requires adaptation for younger students and parental management |

These hypotheses remain subject to competitive research and family validation.

### Proposed Solution

DeepTutor will provide six integrated capabilities.

| Capability | Purpose |
|---|---|
| Digital textbook library | Capture and organise physical textbooks and PDFs |
| Parent-directed learning | Configure learning scope, objectives, deadlines and duration |
| Personalised teaching | Adapt to age, knowledge, language and learning needs |
| Interactive learning | Provide explanations, exercises, visualisations and practical activities |
| Knowledge mastery | Assess understanding, application, independence and retention |
| Meaningful gamification | Encourage learning through achievements, challenges and progress recognition |

### Key Differentiators

1. **Textbook-first learning** — Learning activities originate from the student's actual school materials.
2. **Parent-controlled scope** — Parents determine precisely what students should study.
3. **Finnish-first bilingual support** — Preserve Finnish learning while providing English translation.
4. **Multidimensional mastery assessment** — Five mastery levels supported by eight measurement dimensions.
5. **Adaptive learning** — Continuously adjust teaching and revision based on demonstrated understanding.
6. **Practical parental guidance** — Identify recurring difficulties and recommend concrete actions.
7. **Learning-focused gamification** — Reward meaningful progress without requiring an AI companion.

### Long-term vision

Enable children to become confident, curious and independent learners while giving parents the tools to support their education effectively.

## Target Users

The following personas are illustrative.

### Primary Users

#### Emma, primary school student

**Age 10 · Grade 4 · Finnish primary school**

Emma enjoys playing games and exploring interesting subjects. She sometimes struggles with Finnish textbook instructions and needs parental assistance with homework.

| Dimension | Description |
|---|---|
| Motivation | Enjoy learning and experience achievement |
| Challenges | Textbook comprehension, language barriers and retention |
| Current workaround | Ask parents or use translation tools |
| Preferred experience | Visual explanations, interactive exercises and short challenges |
| Success moment | Independently solving a problem she previously found difficult |

Emma represents the initial MVP target user.

#### Oliver, middle school student

**Age 14 · Grade 8 · Finnish middle school**

Oliver studies increasingly complex subjects and prepares for examinations. He struggles to identify knowledge gaps and organise revision effectively.

| Dimension | Description |
|---|---|
| Motivation | Achieve better examination results |
| Challenges | Knowledge retention, revision planning and unfamiliar terminology |
| Current workaround | Reread textbooks and practise existing exercises |
| Preferred experience | Short diagnostics, personalised study plans and mock examinations |
| Success moment | Approaching an examination with demonstrated understanding |

Oliver represents the next major product expansion.

### Secondary Users

#### Alex, parent and learning supervisor

Alex supports school-age children while balancing work and family responsibilities. He wants his children to become independent learners while maintaining visibility into their progress.

| Dimension | Description |
|---|---|
| Motivation | Improve learning outcomes and independence |
| Challenges | Limited time and difficulty identifying knowledge gaps |
| Current workaround | Explain homework, translate content and manually check answers |
| Responsibilities | Configure assignments, learning scope, duration and mastery targets |
| Preferred experience | Simple assignment creation and actionable feedback |
| Success moment | Children complete homework independently and retain knowledge |

Parents are also the primary adoption decision-makers and administrators.

### User Journey

| Stage | Primary student | Middle school student | Parent |
|---|---|---|---|
| Discovery | Introduced by parent | Introduced by parent | Seeks better learning support |
| Onboarding | First interactive lesson | Initial diagnostic assessment | Creates profiles and imports textbooks |
| Daily usage | Learn, practise and complete challenges | Follow adaptive revision plans | Assign learning activities |
| Success | Solve problems independently | Demonstrate examination readiness | Understand learning difficulties |
| Long-term | Develop enjoyable learning habits | Develop independent study skills | Provide increasingly targeted support |

### User Prioritisation

| Priority | User segment | Release focus |
|---|---|---|
| P0 | Primary school students | Initial MVP |
| P0 | Parents | Initial MVP |
| P1 | Middle school students | Subsequent releases |

Teachers and school administration are outside the proposed initial scope.

## Success Metrics

The family pilot prioritises educational outcomes, independent learning and reduced parental workload. The first week uses the short trial criteria from brainstorming. The longer-term targets below require baseline measurements and validation.

### Business Objectives

The initial product focuses on family use. Commercial growth and revenue metrics are outside the initial scope.

| Timeframe | Strategic objective |
|---|---|
| First month | Validate Grade 4 mathematics with Emma |
| Three months | Establish independent learning habits and measurable retention |
| Six months | Expand to additional subjects and Grade 8 examination preparation |
| Twelve months | Validate the broader learning experience across both educational stages |

### Key Performance Indicators

#### Student success

| ID | Metric | Target |
|---|---|---|
| SM1 | Learning independence | 80% of sessions completed without parental teaching |
| SM2 | Knowledge retention | 80% accuracy on previously mastered concepts after seven days |
| SM3 | Knowledge application | 75% success on unfamiliar problems |
| SM4 | Voluntary engagement | Three self-initiated sessions per week |
| SM5 | Academic improvement | Improve results across three comparable school assessments |
| SM6 | Learning consistency | Complete 80% of assigned learning sessions |
| SM7 | Reduced assistance | Decreasing reliance on hints over four weeks |
| SM8 | Finnish comprehension | Decreasing translation requests for previously learned vocabulary |

#### Parent success

| ID | Metric | Target |
|---|---|---|
| PM1 | Assignment creation | Under two minutes for a two-page assignment |
| PM2 | Progress review | Under one minute per child |
| PM3 | Homework assistance | Reduce parental teaching time by 50% |
| PM4 | Knowledge gap visibility | Identify recurring difficulties and recommended actions |
| PM5 | Content control | Zero violations of strict learning scope |

#### Product quality

| ID | Metric | Target |
|---|---|---|
| QM1 | Textbook recognition | At least 95% of sampled pages correctly extracted |
| QM2 | Mathematical accuracy | Zero incorrect mathematical solutions in the pilot validation set |
| QM3 | Source traceability | All textbook-based exercises linked to their source material |
| QM4 | Student data isolation | Zero unauthorised cross-student access |
| QM5 | Learning time control | All configured time restrictions respected |

## MVP Scope

The first release focuses on one complete learning experience for Emma, age 10, in Grade 4, using her Finnish mathematics textbook.

### Core Features

| ID | Feature | MVP scope |
|---|---|---|
| MVP01 | Student profiles | Separate student records with parental control |
| MVP02 | Textbook ingestion | PDF upload, page photographs and multi-page scanning |
| MVP03 | Digital bookshelf | Organise textbooks by grade and subject |
| MVP04 | Assignment creation | Select pages, deadline, mastery target and duration |
| MVP05 | Bilingual learning | Finnish content with English translation |
| MVP06 | Interactive learning | Explanations, visual examples and exercises |
| MVP07 | Progressive assistance | Hints, drawings and simplified explanations |
| MVP08 | Adaptive practice | Adjust difficulty and revisit mistakes |
| MVP09 | Mastery assessment | Track understanding, independence and retention |
| MVP10 | Basic gamification | XP, achievement badges and progress celebrations |
| MVP11 | Parent dashboard | Overview of all children, knowledge gaps and recommendations |
| MVP12 | Learning time controls | Strict, flexible and limited extension modes |
| MVP13 | Content grounding | Restrict generated learning activities to assigned material |
| MVP14 | Privacy | Student data isolation and parent-controlled information |

### Out of Scope for MVP

These capabilities remain part of the future product roadmap.

| Deferred capability | Reason |
|---|---|
| Middle school examination preparation | Validate primary school learning first |
| Advanced examination readiness assessment | Requires sufficient learning evidence |
| Full twelve-dimensional personalisation | Requires longer-term observations |
| Advanced gamification | Validate educational effectiveness first |
| Guided and open exploration | Establish reliable textbook grounding first |
| Additional school subjects | Validate mathematics before expanding |
| Additional translation languages | Finnish and English initially |

AI companion capabilities remain excluded from the product vision.

### MVP Success Criteria

The one-week family pilot will evaluate the following outcomes.

- A parent can create a two-page assignment in under two minutes.
- Emma can complete at least two of three sessions without parental teaching.
- Emma can independently solve a fresh problem after two or three days.
- English translation helps her understand Finnish instructions.
- Parents can identify learning difficulties and recommended actions within one minute.
- Mathematical accuracy, content boundaries and student privacy checks pass.

### Future Vision

| Stage | Focus |
|---|---|
| MVP | Grade 4 mathematics and independent homework |
| Expansion 1 | Advanced personalisation, mastery and retention |
| Expansion 2 | Additional primary school subjects |
| Expansion 3 | Grade 8 examination preparation |
| Expansion 4 | Comprehensive family learning platform |

Reuse existing DeepTutor capabilities wherever practical to minimise development effort and preserve compatibility with upstream updates.
