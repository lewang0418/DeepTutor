---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
lastStep: 14
status: complete
completedAt: "2026-12-26T07:15:13+00:00"
inputDocuments:
  - '_bmad-output/planning-artifacts/prd.md'
  - '_bmad-output/planning-artifacts/validation-report-2026-12-25-revised.md'
  - 'docs/pages/en/docs/learning-workspace/index.md'
  - '_bmad-output/planning-artifacts/product-brief-DeepTutor-2026-12-25.md'
  - '_bmad-output/brainstorming/brainstorming-session-2026-12-25-1439.md'
  - '_bmad-output/project-context.md'
  - 'docs-for-dev/ARCHITECTURE.md'
  - 'docs-for-dev/READING_EXTENSIONS.md'
  - 'docs-for-dev/PRACTICE.md'
  - 'docs-for-dev/SOURCE_VISUALS.md'
  - 'docs-for-dev/I18N.md'
  - 'docs/pages/en/manual/primary/word-problems.md'
  - 'docs/pages/en/manual/middle-school/homework.md'
  - 'docs/pages/en/docs/learning-workspace/agent-loop.md'
  - 'docs/pages/en/docs/learning-workspace/books.md'
  - 'docs/pages/en/docs/learning-workspace/calendar.md'
  - 'docs/pages/en/docs/learning-workspace/chat.md'
  - 'docs/pages/en/docs/learning-workspace/favorites.md'
  - 'docs/pages/en/docs/learning-workspace/knowledge.md'
  - 'docs/pages/en/docs/learning-workspace/mastery.md'
  - 'docs/pages/en/docs/learning-workspace/memory.md'
  - 'docs/pages/en/docs/learning-workspace/notebook.md'
  - 'docs/pages/en/docs/learning-workspace/questions.md'
  - 'docs/pages/en/docs/learning-workspace/reading.md'
  - 'docs/pages/en/docs/learning-workspace/research.md'
  - 'docs/pages/en/docs/learning-workspace/resources.md'
  - 'docs/pages/en/docs/learning-workspace/task-board.md'
  - 'docs/pages/en/docs/learning-workspace/vision-solver.md'
  - 'docs/pages/en/docs/learning-workspace/workspaces.md'
  - 'docs/pages/en/docs/learn/ask-with-a-source.md'
  - 'docs/pages/en/docs/learn/follow-a-path.md'
  - 'docs/pages/en/docs/learn/practice-a-topic.md'
  - 'docs/pages/en/docs/learn/solve-a-photo.md'
  - 'docs-for-dev/DATA_STORAGE.md'
  - 'docs-for-dev/MODULES.md'
  - 'docs-for-dev/SECURITY_GUARD.md'
  - 'docs-for-dev/TESTING.md'
  - 'docs-for-dev/FORK_WORKFLOW.md'
  - 'docs-for-dev/RUNTIME_DESIGN.md'
  - 'web/app/(workspace)/learning/layout.tsx'
  - 'web/app/(workspace)/learning/page.tsx'
  - 'web/app/(workspace)/learning/books/page.tsx'
  - 'web/app/(workspace)/learning/mastery/page.tsx'
  - 'web/app/(workspace)/learning/new/page.tsx'
  - 'web/app/(workspace)/learning/practice/page.tsx'
  - 'web/app/(workspace)/learning/reading/page.tsx'
  - 'web/app/(workspace)/learning/watching/page.tsx'
---

# UX Design Specification DeepTutor

**Author:** Leon
**Date:** 2026-12-25

---

<!-- UX design content will be appended sequentially through collaborative workflow steps -->

## Executive Summary

### Project Vision

School Learning is a dedicated mode within DeepTutor. Children use their own textbooks to understand, practise and retain knowledge. The first release focuses on Finnish Grade 4 mathematics with optional English translation. Short, engaging activities encourage independent thinking while parents set boundaries and monitor progress without supervising every exercise.

### Target Users

| Context | Emma, age 10, Grade 4 | Alex, working parent |
|---|---|---|
| Goal | Understand homework independently | Support learning with limited time |
| Frustration | Difficult Finnish instructions and repetitive practice | Uncertainty about where help is needed |
| Setting | At home after school | Preparing assignments and reviewing progress after work |
| Devices | Primarily a tablet, also a computer | Computer or tablet, with a phone for textbook capture |
| Success moment | Solves a previously difficult problem independently | Knows exactly where and how to help |

Device preferences are working assumptions to verify with the family. Oliver, age 14, represents future middle school examination preparation.

### Key Design Challenges

1. **Keep learning simple.** Present one primary task and reveal additional choices as Emma needs them.
2. **Make progress rewarding.** Recognise reasoning and independence so practice can compete with entertainment games for attention.
3. **Support independence and parental oversight.** Separate student and parent controls while sharing authorised learning evidence.
4. **Connect paper and screen.** Preserve printed page references, illustrations and mathematical notation.
5. **Extend the existing workspace.** Reuse components from Books, Mastery Paths, Reading and Practice while preserving Chat and the other existing workspace experiences.

### Design Opportunities

| ID | Opportunity | User benefit |
|---|---|---|
| UX01 | Today's learning activities | Emma knows where to start. |
| UX02 | Interactive textbook exercises | Familiar material becomes engaging. |
| UX03 | Progressive assistance | Emma can request help when needed. |
| UX04 | Finnish-English contextual translation | Emma can clarify instructions while retaining the Finnish original. |
| UX05 | Drawing and visual reasoning | Emma can show how she reached an answer. |
| UX06 | Visible mastery progression | Emma understands what she has achieved. |
| UX07 | Meaningful achievement celebrations | Specific improvements encourage voluntary practice. |
| UX08 | One-minute parent dashboard | Alex can identify a difficulty and a next step quickly. |
| UX09 | Simple textbook capture | Alex can prepare physical textbook material quickly. |
| UX10 | Seamless learning continuation | Emma resumes without losing saved progress. |

### Design Principles

Design around Emma's abilities and attention. Keep assigned pages central and optimise tablet interaction for touch. Reveal complexity gradually, encourage learning from mistakes and make understanding visible. Respect parent-configured boundaries and preserve existing DeepTutor functionality.

## Core User Experience

### Defining Experience

Emma opens today's assignment, reads a goal in her own words and tries one textbook exercise. She can request translation, hints or visual explanations, correct her work and explain her reasoning. A fresh problem gives her a chance to demonstrate independence. DeepTutor recognises the improvement, saves progress and revisits the concept later. Starting a lesson requires no AI prompt, model selection or knowledge of the underlying tools.

Alex imports and verifies the textbook, selects pages, sets a target, deadline and daily time allowance, then assigns the work to a child. He reviews progress and uses one practical recommendation to guide follow-up.

### Platform Strategy

**The web browser is the sole MVP platform.** Both portals run inside the self-hosted DeepTutor web application. No native installation is required. Layouts and input adapt to the device. Restore confirmed progress after reconnection. Full offline learning is outside the MVP.

| Priority | Browser and device | Primary use |
|---|---|---|
| P0 | Chrome on Windows and macOS, Safari on iPad and macOS | Student learning and parent management |
| P0 | Mobile phone browsers | Textbook photography and multi-page capture |
| P1 | Edge on Windows, Chrome on Android tablets | Student learning and parent management |
| P2 | Firefox on desktop | Student and parent access |

| ID | Input | Browser experience |
|---|---|---|
| CX01 | Touch | Primary tablet interaction |
| CX02 | Keyboard and mouse | Full desktop navigation and input |
| CX03 | Handwriting | Mathematical answers and reasoning |
| CX04 | Drawing | Visual explanations and problem solving |
| CX05 | Camera | Capture textbook pages through the browser |
| CX06 | Drag and drop | Where supported by approved exercises, with an accessible alternative |
| CX07 | Text | Numerical answers and written explanations |

### Effortless Interactions

| ID | User | Expected experience |
|---|---|---|
| CX08 | Student | Start today's work with one primary action. |
| CX09 | Student | Resume the last saved exercise. |
| CX10 | Student | Reveal English alongside the Finnish instruction. |
| CX11 | Student | Request a hint and reveal further support progressively. |
| CX12 | Student | Switch between writing and drawing without losing work. |
| CX13 | Student | Correct mistakes and retry with constructive guidance. |
| CX14 | Student | See which skills have improved. |
| CX15 | Student | Finish with automatic saving and a short celebration of progress. |
| CX16 | Parent | Photograph pages or upload a PDF. |
| CX17 | Parent | Verify recognised pages and correct or recapture problem material. |
| CX18 | Parent | Create an assignment from two verified pages in under two minutes. |
| CX19 | Parent | Review all authorised children together. |
| CX20 | Parent | Identify recurring mistakes and knowledge gaps. |
| CX21 | Parent | Find one practical action for a difficulty in under one minute. |
| CX22 | Parent | Inspect and control stored student information. |

#### Example exercise in the browser

Show the topic, progress and remaining time above “Kumpi on suurempi, ⅓ vai ¼? Perustele.” Offer English translation, two fraction choices, space to write or draw, Help, Check answer and the reference to page 42. The optional English text reads “Which is larger, ⅓ or ¼? Explain your reasoning.”

Help opens within the exercise. Ask Emma to imagine two equal chocolate bars divided into three and four equal pieces respectively. Ask which bar has larger individual pieces. Offer a picture or another attempt. Preserve the editable answer and keep translation independent of mathematical help. The example illustrates interaction order. Styling and interface language remain open.

### Critical Success Moments

| ID | Moment | Observable outcome |
|---|---|---|
| CX23 | First assignment | Emma starts without adult instructions. |
| CX24 | Language difficulty | Translation resolves the obstacle. |
| CX25 | Incorrect answer | Emma feels comfortable trying again. |
| CX26 | Independent success | Emma can explain what she understood. |
| CX27 | Delayed recall | Emma remembers and applies the idea on a later day. |
| CX28 | Parent review | Alex identifies a difficulty and knows what to do. |
| CX29 | Voluntary return | Emma chooses to practise again. |

### Experience Principles

1. **One task at a time.** Keep the current objective prominent.
2. **Immediate start.** Remove repeated setup from daily practice.
3. **Help on demand.** Reveal support progressively.
4. **Learning through action.** Invite the child to answer, draw, experiment and explain.
5. **Mistakes are safe.** Encourage correction without shame or penalties.
6. **Meaningful progress.** Celebrate demonstrated understanding and independence.
7. **Automatic continuity.** Save and restore learning progress.
8. **Actionable evidence for parents.** Pair a specific observation with a practical response.

## Desired Emotional Response

### Primary Emotional Goals

Emma should finish a challenge thinking, “I can figure this out myself.” Prioritise confidence, curiosity, independence and genuine achievement. Alex should feel confident about when to help and when to let Emma continue independently.

| ID | Student emotion | Desired feeling |
|---|---|---|
| EM01 | Curiosity | I want to discover something new. |
| EM02 | Confidence | I can solve this. |
| EM03 | Enjoyment | Learning is fun. |
| EM04 | Safety | Making mistakes is okay. |
| EM05 | Independence | I can do this myself. |
| EM06 | Achievement | I have learned something meaningful. |
| EM07 | Motivation | I want to try another challenge. |
| EM08 | Pride | I am improving. |
| EM09 | Control | I can choose how to understand this. |
| EM10 | Belonging | This is my personal learning space. |

| ID | Parent emotion | Desired feeling |
|---|---|---|
| EM11 | Trust | My child is learning appropriate material. |
| EM12 | Reassurance | My child is making progress. |
| EM13 | Control | I decide what my child studies. |
| EM14 | Clarity | I understand where my child needs help. |
| EM15 | Relief | Supporting homework requires less effort. |
| EM16 | Satisfaction | My child is becoming more independent. |

### Emotional Journey Mapping

| Moment | Desired emotion | Design response |
|---|---|---|
| Opening School Learning | Anticipation | Welcome Emma into her own learning space. |
| Seeing today's assignment | Confidence | State one achievable objective. |
| Starting an exercise | Curiosity | Use an inviting visual or practical problem from the assigned material. |
| Encountering difficulty | Reassurance | Make help immediately available. |
| Making a mistake | Safety | Offer a constructive next step. |
| Correcting a mistake | Achievement | Name the improvement in reasoning. |
| Solving independently | Pride | Recognise what Emma demonstrated. |
| Reaching the time limit | Satisfaction | End with a positive, accurate summary. |
| Returning another day | Motivation | Show progress and the next challenge. |
| Remembering previous knowledge | Confidence | Recognise what Emma recalled after a delay. |

### Micro-Emotions

Use truthful, age-appropriate feedback tied to evidence. These English examples illustrate tone for the Finnish-first experience.

| Situation | Example feedback |
|---|---|
| Incorrect answer | “Let's look at the pieces together.” |
| Repeated difficulty | “Let's try a smaller step.” |
| Successful correction | “You spotted the mistake and fixed it!” |
| Independent solution | “You solved this one without a hint!” |
| Improved reasoning | “Your drawing explains why the answer works.” |
| Successful delayed recall | “You remembered how to do this after three days!” |
| Session completion | “Today you learned how to compare fractions.” |

### Design Implications

| ID | Experience to avoid | Safeguard |
|---|---|---|
| AV01 | Fear of failure | Avoid punitive error messages. |
| AV02 | Feeling unintelligent | Describe the attempt without labelling the child. |
| AV03 | Overwhelming complexity | Reveal options progressively. |
| AV04 | Pressure to continue | Respect parent-configured time limits. |
| AV05 | Unhealthy competition | Focus on personal improvement. |
| AV06 | Anxiety about scores | Present mastery as gradual development. |
| AV07 | Dependency on AI | Encourage independent attempts. |
| AV08 | Excessive stimulation | Keep animations and rewards restrained. |
| AV09 | Language frustration | Offer accessible English translation. |
| AV10 | Feeling constantly monitored | Explain what progress is recorded and shared in age-appropriate language. |

### Emotional Design Principles

Keep the interface friendly, encouraging and calm. Use a medium-high degree of playfulness and academic focus, moderate colour, gamification and celebration, and little competitive pressure. Respect a ten-year-old's maturity. Express encouragement through the content and interactions. AI companions remain excluded.

## UX Pattern Analysis & Inspiration

### Inspiring Products Analysis

**IN12 — Existing DeepTutor** is the sole design reference. School Learning is a destination in the current browser workspace. Student and parent portals are authorised views of the same workspace layout.

The existing AppShell hosts WorkspaceSidebar and the active layout's page bar. Classic omits that bar. Classic and Modern learning dashboards both use LearningShell and LearningCard to organise upcoming tasks and recent work. Follow these conventions for assignments and recent practice. Preserve the frozen Classic layout through shared extensions.

Books offers interactive content and creation progress that survives reconnection. For school textbooks, Alex verifies original page references before assigning work. Reading retains a document location and selection. Keep the assigned page available while Emma requests English translation. Practice offers today's review, a caught-up state and retry on error. Use these states to distinguish completed work from unavailable work. Mastery Path separates self-reports from assessed evidence. Only qualifying evidence advances school mastery.

### Transferable UX Patterns

| ID | Pattern | School Learning use |
|---|---|---|
| NP01 | Sidebar | Add School Learning within existing navigation. |
| NP02 | Dashboard cards | Show assignments, textbooks and progress. |
| NP03 | Contextual navigation | Keep the current activity visible while help is open. |
| NP04 | Session persistence | Resume saved exercises. |
| NP05 | Workspace structure | Preserve normal workspace behaviour. |
| IP01 | Today's review | Offer the next permitted learning activity. |
| IP02 | Interactive content blocks | Present textbook exercises and visual examples. |
| IP03 | Progressive assistance | Reveal hints and simpler explanations on demand. |
| IP04 | Document selection | Translate Finnish instructions in context. |
| IP05 | Mastery waypoints | Show the current objective and evidenced progress. |
| IP06 | Mistake collection | Offer targeted corrective practice. |
| IP07 | Spaced review | Schedule delayed recall. |
| IP08 | Retry and recovery | Restore interrupted work without duplicate submissions. |
| VP01 | Colour tokens | Inherit workspace colours. |
| VP02 | Typography | Adapt the existing type scale for younger readers. |
| VP03 | Rounded cards | Reuse existing cards. |
| VP04 | Icons | Use the existing icon library. |
| VP05 | Progress rings | Distinguish mastery evidence from task completion. |
| VP06 | Buttons | Enlarge student touch targets where needed. |
| VP07 | Themes | Preserve light and dark themes. |
| VP08 | Responsive layouts | Adapt the existing layout for tablet use. |

### Anti-Patterns to Avoid

| ID | Avoid in the student experience | Alternative |
|---|---|---|
| AP01 | Complex navigation | Limit visible destinations to authorised tasks. |
| AP02 | Empty prompt as the starting point | Show an available learning activity. |
| AP03 | Model and provider selection | Leave configuration to authorised adults. |
| AP04 | Technical terminology | Use language a Grade 4 pupil understands. |
| AP05 | Competing panels | Prioritise one learning area. |
| AP06 | Long responses | Reveal short explanations progressively. |
| AP07 | Unrestricted source navigation | Keep access within assigned pages. |
| AP08 | Technical error messages | Explain the recovery action. |
| AP09 | Self-declared academic mastery | Require assessed evidence. |
| AP10 | Repeated configuration | Apply approved preferences automatically. |

### Design Inspiration Strategy

Use the existing sidebar, header behaviour and main content area. The student home prioritises today's assignments followed by recent activities. The parent overview prioritises each child's progress and one recommended action. The following destinations are grouped by role. Their order across columns does not imply a one-to-one relationship.

| Student | Parent |
|---|---|
| Today | Overview |
| My Assignments | Assignments |
| My Textbooks | Textbooks |
| Practice | My Children |
| Achievements | Learning Recommendations |
| — | Parental Controls |

### Mandatory Workspace Constraints

| ID | Constraint |
|---|---|
| UI01 | Use DeepTutor's existing application shell. |
| UI02 | Integrate School Learning into existing workspace navigation. |
| UI03 | Preserve component styling and visual hierarchy. |
| UI04 | Reuse existing components before introducing new ones. |
| UI05 | Support Classic and Modern, respecting the active layout. |
| UI06 | Preserve the user's theme configuration. |
| UI07 | Simplify student interactions through progressive disclosure and permissions. Enforce access on the server as well as in navigation. |
| UI08 | Isolate School Learning extensions to minimise upstream conflicts. |
| UI09 | Do not introduce a separate design system, standalone application or independent navigation shell. |
| UI10 | Preserve the workspace experience outside School Learning. |

Limit customisation to educational needs such as accessible touch targets, age-appropriate language, interactive assignments, handwriting, drawing, staged help, evidence-based progress, celebrations and parent controls.

## Design System Foundation

### Design System Choice

DeepTutor's existing web design system is the mandatory foundation for School Learning. Both roles inherit the active Classic or Modern workspace and its theme. Use the existing application shell and palette throughout.

### Rationale for Selection

Families can move between Learning and School Learning with familiar navigation and controls. Shared components carry upstream improvements into both experiences and reduce the number of custom styles to maintain. A separate child theme remains deferred.

### Implementation Approach

Retain AppShell and extend WorkspaceSidebar through existing navigation patterns. Compose pages with FeaturePage, PageHeader, LearningShell and LearningCard where appropriate. Use the project's Tailwind CSS conventions, semantic CSS variables, Lucide React icons, Button, ConfirmDialog and react-i18next.

| ID | Requirement |
|---|---|
| DS01 | Inherit the active workspace layout automatically. |
| DS02 | Reuse existing colours and semantic design tokens. |
| DS03 | Inherit existing typography and font families. |
| DS04 | Preserve existing spacing, borders, shadows and corner radii. |
| DS05 | Reuse existing icons and icon styling. |
| DS06 | Reuse existing buttons, dialogs, cards and navigation patterns. |
| DS07 | Preserve light and dark theme compatibility. |
| DS08 | Follow existing responsive layout conventions. |
| DS09 | Follow existing internationalisation patterns. |
| DS10 | Avoid new UI frameworks or component dependencies. |
| DS11 | Isolate school-specific components from shared components. |
| DS12 | Evaluate existing components before creating new ones. |
| DS13 | Preserve accessibility and keyboard navigation. |
| DS14 | Support student-friendly touch interactions. |
| DS15 | Verify visual compatibility after upstream updates. |

### Customisation Strategy

Build assignment cards, textbook page selection, interactive exercises, handwriting and drawing, progressive assistance, mastery indicators, achievement feedback and parent summaries from shared components wherever practical.

| Element | Student | Parent |
|---|---|---|
| Navigation and controls | Simplify visible choices by permission. Keep configuration minimal. | Follow workspace navigation and expose authorised controls. |
| Typography and input | Enlarge lesson text and touch targets where needed. | Use existing text and control sizing. |
| Cards and feedback | Show the current task, specific improvements and encouragement. | Pair evidence with a practical recommendation. |

### Visual Acceptance Criteria

In both Classic and Modern, compare Learning and School Learning side by side using the same account permissions, viewport and theme. Verify that navigation, page structure and shared controls retain their visual identity. Toggle light and dark themes and check both roles update automatically. Compare existing workspace pages with their pre-change screenshots. Repeat browser regression checks after upstream updates for desktop and tablet journeys and phone camera capture.

## Defining the Learning Experience

### Defining Interaction

“Open your schoolbook assignment, get help when you need it, and discover that you can solve the next problem yourself.” The key moment is when Emma independently solves something she previously struggled with.

### User Mental Model

Emma expects an interactive version of her schoolbook. Alex expects a place to assign material and see what his child understands. Neither needs to configure models, knowledge bases, retrieval or agents to carry out these tasks.

### Experience Mechanics

Stages respond to demonstrated need. A student who understands the topic can start with independent practice. Help and translation are available before a first attempt.

| ID | Stage | Interaction |
|---|---|---|
| DE01 | Start | Open today's assignment with one action. |
| DE02 | Understand the goal | Read what the student should be able to do. |
| DE03 | Explore | Read the assigned explanation and examples. |
| DE04 | Try | Attempt an exercise independently. |
| DE05 | Translate | Request English alongside the Finnish instruction. |
| DE06 | Get help | Reveal progressive hints without immediately revealing the answer. |
| DE07 | Visualise | Explore diagrams and visual explanations. |
| DE08 | Correct | Identify and correct misunderstandings. |
| DE09 | Explain | Show reasoning through words or drawings. |
| DE10 | Apply | Solve a fresh problem independently. |
| DE11 | Recognise progress | Receive encouragement and achievements grounded in evidence. |
| DE12 | Finish | Review accomplishments and remaining objectives. |
| DE13 | Remember | Revisit the concept after a delay. |

Within the active workspace, keep the authorised sidebar and page header behaviour. In the main area show the subject, topic, printed page, objective and progress through the exercises. For page 42, place the Finnish question above optional English translation, the ⅓ and ¼ choices, and an editable writing or drawing area. Keep Help, Check answer and the source page accessible within this activity. Exercise count shows task progress separately from mastery.

### Adaptive Assistance

Translation preserves mathematical independence. Offer a small hint, then a diagram or smaller reasoning step as needed. Two consecutive comparable independent errors trigger simpler practice. Return to the original difficulty after an independent success. Recognise corrected reasoning and offer a fresh independent problem after assisted work. Update mastery using the [PRD evidence rules](prd.md#five-mastery-levels). The third matching misconception within seven days triggers a parent observation under FR44. Apply the configured time policy throughout.

### Success Criteria

| ID | Action | Target |
|---|---|---|
| DE14 | Start an available assignment | One primary action |
| DE15 | Resume learning | Restore the last saved exercise |
| DE16 | Request translation | Preserve the original question and current answer |
| DE17 | Request assistance | Stay within the exercise |
| DE18 | Receive locally evaluated feedback | Within one second at the 95th percentile |
| DE19 | Receive the first validated AI explanation text | Within five seconds at the 95th percentile |
| DE20 | Learn independently | Complete at least two of three pilot sessions without parental teaching |
| DE21 | Demonstrate early retention | Independently solve and explain a fresh problem after two or three days |
| DE22 | Create a two-page assignment | Under two minutes from verified pages |
| DE23 | Review progress | Parent identifies a difficulty and one relevant action in under one minute |

### Combining Existing Patterns

Use Books for source material, Immersive Reading for contextual explanations and translation, Practice for exercises and mistake recovery, Mastery Path for progression and Visualisation for mathematical models. Keep these capabilities within one continuous browser activity so Emma can return to her answer without switching tools.

## Visual Design Foundation

### Colour System

[Compare light and dark workspace colours](ux-color-themes.html)

Inherit the active workspace theme. Use semantic variables from web/app/globals.css. The following reference values document the current defaults.

| Token | Light | Dark |
|---|---|---|
| background | #FDFCF9 | #1A1918 |
| foreground | #1C1816 | #E8E4DE |
| card | #FFFFFF | #242220 |
| primary | #B0501E | #D4734B |
| muted-foreground | #6D645A | #9B9590 |
| border | #E6DECC | #3A3634 |
| success | #237A4B | #5FD08A |
| warning | #A15C00 | #F2B84B |
| destructive | #C53A2C | #D44A3C |

| ID | Educational use |
|---|---|
| VC01 | Primary for Start and Continue |
| VC02 | Primary accent for selection |
| VC03 | Success for correct answers |
| VC04 | Gentle warning with explanation for mistakes |
| VC05 | Primary and success for progress |
| VC06 | Neutral for untested knowledge |
| VC07 | Accent and success for achievements |
| VC08 | Destructive for technical failures |

### Typography System

Keep existing font families, navigation and layout-specific headings. Use 1.5–1.7 line height for reading and preserve fractions and Finnish ä, ö and å.

| ID | Student / parent sizes |
|---|---|
| VT01 | Page title · 27–30px for both roles |
| VT02 | Objective · 20–24px / 18–20px |
| VT03 | Question · 20–24px / 16px |
| VT04 | Explanation · 18px / 16px |
| VT05 | Translation · 16–18px / 16px |
| VT06 | Mathematics · 22–28px / 18–22px |
| VT07 | Buttons · 16px / existing size |
| VT08 | Supporting text · 14–16px / existing size |

### Spacing and Layout Foundation

Measure usable content after sidebar and gutters. Use one column below 520px, two where appropriate from 520px and existing multi-column grids from 800px. Keep one focused exercise at every width.

| ID | Layout rule |
|---|---|
| VS01 | Existing Tailwind spacing scale |
| VS02 | 12px dashboard gaps |
| VS03 | 16–24px student card padding |
| VS04 | 20–24px exercise spacing |
| VS05 | Student touch targets at least 44 × 44px |
| VS06 | Existing corner radii |
| VS07 | Existing content containers |
| VS08 | Active sidebar |
| VS09 | Active page header |
| VS10 | Existing container queries |

### Accessibility Considerations

| ID | Check |
|---|---|
| VA01 | Target WCAG 2.2 AA |
| VA02 | Normal text contrast ≥4.5:1 |
| VA03 | Large text contrast ≥3:1 |
| VA04 | Pair colour with text and icons |
| VA05 | Keyboard navigation and visible focus |
| VA06 | Touch, handwriting and drawing |
| VA07 | Accessible mathematical expressions |
| VA08 | 200% text enlargement |
| VA09 | Respect reduced motion |
| VA10 | Verify foreground and background pairs in both themes |

## Design Direction Decision

### Design Directions Explored

The [interactive comparison](ux-design-directions.html) explores workspace cards, a single task, textbook-first reading, lesson steps, compact lists and progress-first summaries.

### Chosen Direction

Use workspace cards (1) for Today, a single task (2) for the active exercise, textbook-first reading (3) for the source view and progress-first summaries (6) for the parent overview.

### Design Rationale

Emma can recognise the existing dashboard, resume one exercise and check a printed page without losing her answer. Alex can distinguish completed tasks from demonstrated mastery and see one practical next step. A separate lesson timeline and a dense list would add navigation to the daily routine.

### Implementation Approach

Reuse the active Classic or Modern workspace shell, role-filtered sidebar, existing header behaviour and Learning cards. Give the current assignment one primary action. Open the verified page alongside the exercise where space allows and use a returnable single-column view on narrow screens. Restore the draft and keyboard focus on return. Keep completion, mastery and XP separate in summaries and link recommendations to supporting evidence.

## User Journey Flows

These flows cover UJ01–UJ07 of the [PRD](prd.md#user-journeys). Grade 8 examination preparation remains deferred.

### UJ01 Parent onboarding

An authorised parent sets up Emma’s profile. Reveal additional preferences progressively and allow the parent to edit saved settings.

```mermaid
flowchart TD
    A[Open School Learning] --> B{Parent authorised?}
    B -->|No| C[Request role from household administrator]
    C --> B
    B -->|Yes| D[Create Emma’s profile · age 10 · Grade 4]
    D --> E[Finnish with optional English]
    E --> F[Learning preferences and duration]
    F --> G[Privacy and parental controls]
    G --> H{Settings valid?}
    H -->|No| I[Correct highlighted fields] --> G
    H -->|Yes| J[Save and open student workspace]
```

### UJ02 Textbook ingestion

Show a verification status on each thumbnail. Alex can replace unreadable page 45 while keeping the other pages and add further pages later.

```mermaid
flowchart TD
    A[My Textbooks] --> B{Import method}
    B -->|Physical book| C[Photograph pages]
    B -->|PDF| D[Upload PDF]
    C --> E[Recognise content and printed page numbers]
    D --> E
    E --> F{Quality sufficient?}
    F -->|No| G[Highlight affected pages]
    G --> H[Replace or correct pages] --> E
    F -->|Yes| I[Parent verifies source]
    I --> J[Save to bookshelf]
    J --> K[Create assignment or add more pages]
```

### UJ03 Assignment creation

Prepopulate Emma’s preferences. Alex aims to assign fractions from Matematiikka 4, pages 42–49, in under two minutes. Show optional English, Level 3 — Apply, Friday’s deadline and 15 minutes per day in the preview. Strict content scope applies independently of time mode.

```mermaid
flowchart TD
    A[New assignment] --> B[Select Emma]
    B --> C[Select mathematics textbook]
    C --> D[Select verified pages or sections]
    D --> E[Confirm learning objectives]
    E --> F[Set mastery target and deadline]
    F --> G[Configure daily duration and time mode]
    G --> H[Preview assignment]
    H --> I{Scope verified?}
    I -->|No| D
    I -->|Yes| J[Publish assignment]
    J --> K[Show in Emma’s Today view]
```

### UJ04 Independent learning

Keep the exercise central. Returning from translation, help or source inspection restores Emma’s answer and focus.

```mermaid
flowchart TD
    A[Today] --> B[Current assignment card]
    B --> C{Saved session?}
    C -->|Yes| D[Resume exercise]
    C -->|No| E[Show learning objective]
    D --> F[Present Finnish exercise]
    E --> F
    F --> G{Student action}
    G -->|Translate| H[Show English alongside Finnish] --> G
    G -->|View source| I[Open assigned textbook page] --> G
    G -->|Answer| J[Type, handwrite or draw]
    J --> K[Check answer]
    K --> L{Correct?}
    L -->|No| M[Progressive assistance in UJ05]
    L -->|Yes| N[Feedback and save progress]
    N --> O[Next exercise or session summary]
```

### UJ05 Struggle and recovery

If Emma thinks ¼ exceeds ⅓, ask why before inferring a misconception. Invite her to imagine two equal chocolate bars, then show thirds and quarters and compare one piece from each. Translation alone preserves mathematical independence. Assisted success alone cannot establish mastery.

```mermaid
flowchart TD
    A[Incorrect answer] --> B[Ask for reasoning if missing]
    B --> C[Identify possible misunderstanding]
    C --> D[Small hint]
    D --> E{Understood?}
    E -->|No| F[Visual explanation] --> G[Smaller reasoning steps]
    E -->|Yes| H{Two consecutive comparable independent first-response errors?}
    G --> H
    H -->|Yes| J[Simpler practice]
    H -->|No| K[Fresh independent problem]
    J --> L{Independent success?}
    L -->|No or assisted| J
    L -->|Yes| K
    K --> M{Correct at original difficulty?}
    M -->|No| A
    M -->|Yes| N[Update evidence and schedule review]
```

**Observed pilot sessions.** The linked parent uses a separate local evaluation sheet for each observed session. In the parent evaluation view, show the opaque reference beside each submitted problem. Match the first response by this reference and mark prior maths teaching yes, no or unsure. Leave the child’s exercise unchanged. Show unresolved evidence as awaiting review without claiming independent success. Keep the parent’s session teaching minutes separate.

### UJ06 Knowledge retention

Integrate short reviews into Today. For example, present a fresh fractions problem three days later.

```mermaid
flowchart TD
    A[Review due] --> B[Show review in Today]
    B --> C[Present fresh problem]
    C --> D{Independent success?}
    D -->|Yes| E[Record retention evidence]
    D -->|No| F[Return concept to practice]
    F --> G[Provide appropriate support]
    G --> H[Schedule another review]
    E --> I[Recalculate evidenced mastery]
    I --> J[Recognise progress]
```

### UJ07 Parent progress review

Alex should identify a difficulty and one action in under a minute. Flag the third distinct independent first response showing the same misconception for one objective in a rolling seven-day window. Describe observations without diagnostic labels.

```mermaid
flowchart TD
    A[Parent overview] --> B[View authorised children]
    B --> C[Select Emma]
    C --> D[Review objectives and mastery]
    D --> E{Recurring difficulty?}
    E -->|No| F[Continue current practice]
    E -->|Yes| G[Review supporting evidence]
    G --> H[Show one practical recommendation]
    H --> I{Parent decision}
    I -->|Practise together| J[View suggested activity]
    I -->|Adjust assignment| K[Edit learning settings]
    I -->|Monitor| L[Continue observation]
```

### Journey Patterns

| ID | Behaviour |
|---|---|
| JP01 | Preserve existing workspace navigation. |
| JP02 | Provide one primary action per student screen. |
| JP03 | Automatically save learning progress. |
| JP04 | Preserve answers when switching views. |
| JP05 | Reveal assistance progressively. |
| JP06 | Keep all learning content within approved scope. |
| JP07 | Separate completion, mastery and XP. |
| JP08 | Provide recoverable errors without duplicate rewards. |
| JP09 | Enforce parent-configured time policies throughout. |
| JP10 | Support keyboard, touch, handwriting and drawing. |
| JP11 | Preserve Finnish originals when translating. |
| JP12 | Provide evidence-based parental recommendations. |

### Flow Optimization Principles

Use saved preferences to shorten assignment setup and resume from the last saved exercise after interruption. Retry only the failed operation without duplicating attempts or rewards. Recognise corrected reasoning and independent success separately. At the daily limit, stop in strict mode, offer voluntary continuation in flexible mode and enforce the configured maximum in limited-extension mode.

## Component Strategy

### Design System Components

Keep AppShell and WorkspaceSidebar for authorised navigation in Classic and Modern layouts. Use LearningShell for page structure, LearningDashboard for layout conventions, LearningCard for assignments and recent activity, and LearningCreateMenu for creation patterns. Reuse Button and ConfirmDialog for actions and confirmations. Preserve workspace typography, themes and responsive behaviour.

### Custom Components

The following names describe proposed responsibilities. Related responsibilities may share an implementation.

| ID | Parent component | Content and interaction |
|---|---|---|
| CP01 | StudentProfileEditor | Edit age, grade, language and preferences. Identify invalid fields before saving. |
| CP02 | ParentalControlsPanel | Configure privacy, permissions, time mode and limits for the selected child. |
| CP03 | TextbookImporter | Import photographs or a PDF, show processing status and retry failed items. |
| CP04 | PageVerificationGrid | Review thumbnails and printed numbers, correct or replace individual pages. |
| CP05 | TextbookScopeSelector | Select pages, ranges or sections and confirm the verified count. |
| CP06 | AssignmentEditor | Set objectives, deadlines, daily duration and mastery targets. |
| CP07 | AssignmentPreview | Check student, material and settings before publishing or returning to edit. |
| CP08 | FamilyOverview | Compare progress across authorised children and open one child’s evidence. |
| CP09 | LearningRecommendationCard | Pair an observed difficulty with one practical action and its evidence. |

| ID | Student component | Content and interaction |
|---|---|---|
| CS01 | TodayAssignmentCard | Start a new assignment or resume the last saved exercise. |
| CS02 | LearningObjective | State today’s goal in age-appropriate language. |
| CS03 | ExerciseWorkspace | Present one exercise with its source, objective and progress. |
| CS04 | TextbookSourceViewer | Inspect the original assigned page and return to the answer. |
| CS05 | TranslationPanel | Toggle optional English alongside the Finnish original without changing notation. |
| CS06 | AnswerInput | Type, handwrite or draw and edit the draft before checking. |
| CS07 | ProgressiveHelp | Reveal a hint, visual explanation or smaller step as needed. |
| CS08 | AnswerFeedback | Explain what worked and offer a specific next step or retry. |
| CS09 | SessionSummary | Review accomplishments and the next learning activity. |
| CS10 | ReviewCard | Start a due recall activity or show that reviews are caught up. |

| ID | Shared component | Content and interaction |
|---|---|---|
| CC01 | MasteryIndicator | Show evidenced mastery and target independently on a five-level scale. |
| CC02 | AssignmentProgress | Label completed and remaining exercises. |
| CC03 | LearningTimeIndicator | Show daily allowance and explain the configured stopping rule. |
| CC04 | AchievementBadge | Recognise a specific accomplishment and explain how it was earned. |
| CC05 | MathVisualisation | Present fractions and other mathematical models with accessible descriptions. |
| CC06 | SaveStatus | Distinguish saving, saved and failed states and offer safe recovery. |
| CC07 | ScopeIndicator | Identify the textbook and permitted printed pages. |

#### Key component designs

**CP05** — In Matematiikka 4, switch between Pages and Sections. Selecting 42–49 checks eight individual pages. Provide keyboard selection and accessible page descriptions. Show unavailable or unverified pages by number and block publication until resolved. Preview the strict scope before continuing.

**CS03** — Within the workspace, show Matematiikka · Murtoluvut, Sivu 42 and exercise 3 / 6 above “Kumpi on suurempi, ⅓ vai ¼? Perustele.” Offer English and Näytä kirja, fraction choices, an editable writing or drawing area, Vihje and one primary Tarkista action. Preserve drafts across translation, source inspection, help and interruptions.

**CC04 pilot feedback.** Show “+10 XP” once for the first qualifying independent improvement per objective. For the first validated explained puzzle correction on that objective, show “Perustelin korjaukseni” (“I explained my correction”) with the objective and reason. Announce the badge in text without adding XP. Reopening the summary shows existing awards without replaying celebrations.

**CC01** — Label current evidence separately from the target, for example Level 3 — Apply. Show untested knowledge explicitly. Neither XP nor task completion alone establishes academic mastery.

### Component Implementation Strategy

| ID | Standard |
|---|---|
| CB01 | Inherit workspace design tokens. |
| CB02 | Support light and dark themes. |
| CB03 | Provide default, hover, focus, active and disabled states where applicable. |
| CB04 | Include loading, empty, error and recovery states. |
| CB05 | Keep student targets at least 44 × 44px. |
| CB06 | Support keyboard and assistive technologies. |
| CB07 | Preserve work during interruptions. |
| CB08 | Support Finnish and optional English translation. |
| CB09 | Enforce role permissions and textbook boundaries. |
| CB10 | Respect reduced-motion preferences. |
| CB11 | Adapt to available workspace width. |
| CB12 | Isolate educational components from unrelated upstream functionality. |

### Implementation Roadmap

All five sequences belong to the Grade 4 mathematics MVP. Deferred capabilities stay outside this roadmap.

1. Establish profiles, parental controls and textbook ingestion.
2. Enable scope selection, preview and assignment publication.
3. Support independent exercises, translation and answer input.
4. Add progressive help, feedback and mastery evidence.
5. Connect delayed review, achievements and parent reporting.

## UX Consistency Patterns

### Button Hierarchy

Use the shared Button variants and loading state. Give students one primary action per screen and use the large size with a 48px minimum height.

| ID | Treatment | Student example | Parent example |
|---|---|---|---|
| BH01 | Primary | Check answer | Publish assignment |
| BH02 | Secondary | Show hint | Preview assignment |
| BH03 | Ghost | English translation | Edit preferences |
| BH04 | Danger | — | Delete assignment |
| BH05 | Loading | Checking answer… | Importing pages… |

### Feedback Patterns

Avoid shame, competitive pressure and excessive celebrations.

| ID | Situation | Response |
|---|---|---|
| FP01 | Correct answer | Recognise what the student understood. |
| FP02 | Incorrect answer | Encourage another attempt. |
| FP03 | Repeated difficulty | Offer progressive assistance. |
| FP04 | Independent success | Recognise achievement and record evidence. |
| FP05 | Mastery improvement | Explain what the student can now do. |
| FP06 | Technical failure | Preserve work and offer retry. |
| FP07 | Time approaching limit | Give a gentle reminder. |
| FP08 | Session completed | Summarise accomplishments and next steps. |
| FP09 | Parent observation | Present evidence and one practical recommendation. |

| Finnish | English |
|---|---|
| Hienoa! Ratkaisit tehtävän itse. | Great! You solved it independently. |
| Kokeillaan vielä kerran. | Let's try once more. |
| Haluatko pienen vihjeen? | Would you like a small hint? |
| Olet edistynyt murtoluvuissa! | You've made progress with fractions! |
| Edistymisesi on tallennettu. | Your progress has been saved. |

### Form Patterns

| ID | Behaviour |
|---|---|
| FM01 | Prepopulate settings from the student profile. |
| FM02 | Group related settings into logical sections. |
| FM03 | Reveal advanced options progressively. |
| FM04 | Validate individual fields inline. |
| FM05 | Preserve entered information after errors. |
| FM06 | Explain invalid textbook selections by page number. |
| FM07 | Preview assignments before publishing. |
| FM08 | Confirm destructive changes. |
| FM09 | Clearly identify required and optional fields. |

### Navigation Patterns

Within School Learning, students see Today, My Assignments, My Textbooks, Practice and Achievements. Parents see Overview, My Children, Textbooks, Assignments, Learning Recommendations and Parental Controls. The S12 prefix distinguishes these IDs from the earlier NP design patterns.

| ID | Behaviour |
|---|---|
| S12-NP01 | Preserve the existing workspace sidebar. |
| S12-NP02 | Display only authorised destinations. |
| S12-NP03 | Default students to Today. |
| S12-NP04 | Default parents to Overview. |
| S12-NP05 | Resume the last saved exercise. |
| S12-NP06 | Return from textbook inspection without losing answers. |
| S12-NP07 | Preserve browser back-navigation behaviour within the authorised session. |
| S12-NP08 | Collapse navigation on narrow screens. |

### Additional Patterns

#### Modals and overlays

| ID | Interaction | Presentation |
|---|---|---|
| MO01 | English translation | Inline expandable content |
| MO02 | Hint | Inline progressive disclosure |
| MO03 | Visual explanation | Within the exercise |
| MO04 | Textbook source | Side panel or returnable full-width view |
| MO05 | Assignment preview | Dedicated preview view |
| MO06 | Destructive action | Existing ConfirmDialog |
| MO07 | Time limit reached | Clear stopping or continuation prompt matching the time policy |
| MO08 | Achievement | Brief, non-blocking acknowledgement |

#### Empty, loading and recovery states

| ID | Situation | Behaviour |
|---|---|---|
| ES01 | No assignments | Explain that no work is assigned. |
| ES02 | All work complete | Recognise completion. |
| ES03 | No textbook imported | Guide the parent to import one. |
| ES04 | Textbook processing | Show page-level progress. |
| ES05 | Unreadable page | Request replacement of that page. |
| ES06 | Exercise loading | Preserve the workspace and show progress. |
| ES07 | Connection interrupted | Retain the draft and reconnect safely. |
| ES08 | Provider unavailable | Offer retry without duplicate attempts. |
| ES09 | Insufficient mastery evidence | Display “Not assessed yet.” |

#### Search and filtering

| ID | Behaviour |
|---|---|
| SF01 | Reuse existing dashboard search conventions. |
| SF02 | Filter parent assignments by child, subject and status. |
| SF03 | Find textbook content by page and section. |
| SF04 | Provide simple student assignment filters. |
| SF05 | Preserve filters when returning from details. |
| SF06 | Prevent search from exposing unauthorised material. |

#### Shared interaction rules

Support keyboard and touch, visible focus, accessible labels and status announcements. Preserve Finnish originals when translating. Respect both themes and reduced motion. Keep student targets at least 44 × 44px and retain drafts across layout changes. Distinguish educational mistakes from technical failures. Prevent duplicate submissions, attempts and rewards.

## Responsive Design & Accessibility

### Responsive Strategy

School Learning runs in the existing browser workspace. Desktops retain the sidebar and multi-column dashboard for family management and learning. Laptops keep one exercise in focus. Tablets prioritise touch, handwriting and drawing with collapsible navigation. On phones, prioritise a single-column camera preview, page capture, thumbnail ordering and verification before upload.

### Breakpoint Strategy

Measure usable content after the workspace sidebar and gutters. Retain the shell’s existing breakpoints.

| ID | Context | Behaviour |
|---|---|---|
| RD01 | Below 520px | Stack content in one column. |
| RD02 | 520–799px | Use two columns where appropriate. |
| RD03 | 800px and above | Use existing multi-column grids. |
| RD04 | All widths | Show one active exercise. |
| RD05 | All widths | Preserve answers during resizing. |
| RD06 | All widths | Support portrait and landscape. |
| RD07 | Narrow screens | Open a full-width textbook view with a return action. |
| RD08 | Wider screens | Allow side-by-side textbook and exercise views. |
| RD09 | Touch devices | Support finger and stylus input. |
| RD10 | All widths | Preserve workspace navigation conventions. |

### Accessibility Strategy

Target WCAG 2.2 Level AA under NFR25. Use short, familiar instructions, one main decision at a time, generous spacing and predictable button positions. Avoid unnecessary time pressure and distracting animations. Clearly distinguish learning mistakes from technical failures.

| ID | Requirement |
|---|---|
| AC01 | Normal text contrast of at least 4.5:1 |
| AC02 | Large text contrast of at least 3:1 |
| AC03 | Student touch targets at least 44 × 44px |
| AC04 | Complete keyboard navigation |
| AC05 | Visible, unobscured focus indicators |
| AC06 | Screen-reader-compatible controls and status messages |
| AC07 | Support 200% text enlargement |
| AC08 | Pair colour with another cue for meaning |
| AC09 | Respect reduced-motion preferences |
| AC10 | Accessible mathematical expressions |
| AC11 | Text alternatives for educational diagrams |
| AC12 | Alternatives to handwriting and drawing where educationally equivalent |
| AC13 | Correct Finnish and English language markup |
| AC14 | Accessible validation and recovery messages |
| AC15 | Support light, dark and high-contrast environments |
| AC16 | Preserve focus when opening and closing supporting content |

### Testing Strategy

Follow [PRD](prd.md) WA01–WA06 and NFR26. P0 covers Chrome on Windows and macOS, Safari on iPad and macOS, and phone browsers for textbook capture. P1 covers Edge on Windows and Chrome on Android tablets. P2 covers desktop Firefox.

Combine automated accessibility checks with keyboard-only testing, VoiceOver, NVDA, real devices and representative family sessions including users with disabilities. These are acceptance criteria pending implementation and verification.

| ID | Test | Success criterion |
|---|---|---|
| AT01 | Tablet learning | Complete a lesson using touch alone. |
| AT02 | Handwriting | Write, edit and submit an answer. |
| AT03 | Drawing | Draw and review a fraction model. |
| AT04 | Screen rotation | Preserve answers and exercise state. |
| AT05 | Text enlargement | Complete applicable journeys at 200%. |
| AT06 | Keyboard navigation | Complete applicable journeys without a mouse. |
| AT07 | Screen reader | Understand questions, controls and feedback. |
| AT08 | Smartphone capture | Capture, order and submit two textbook pages. |
| AT09 | Theme switching | Maintain required contrast in both themes. |
| AT10 | Network interruption | Recover confirmed progress without duplicate rewards. |
| AT11 | Parent dashboard | Identify a difficulty and recommended action within one minute. |
| AT12 | Shared device | Switching accounts exposes no previous user’s protected information. |

### Implementation Guidelines

Reuse Tailwind utilities and container queries in Classic and Modern layouts. Use semantic HTML, accessible native controls, relative typography and scalable mathematical visuals. Optimise textbook images for the available display size. Preserve drafts across orientation and layout changes. Keep these adaptations inside the existing browser application and design system.
